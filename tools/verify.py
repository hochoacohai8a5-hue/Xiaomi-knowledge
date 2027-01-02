"""Recompute the published comparisons offline with the Python standard library."""

import ast
import csv
import hashlib
import json
import lzma
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

if __package__:
    from .verify_tapas import verify_tapas
    from .viewpoint import verify_viewpoint
    from .verify_ads import verify_ads
    from .lavender.verify_blur import verify_tables as verify_lavender
    from .verify_services import verify_services
    from .verify_tiers import verify_tiers
else:
    from verify_tapas import verify_tapas
    from viewpoint import verify_viewpoint
    from verify_ads import verify_ads
    from lavender.verify_blur import verify_tables as verify_lavender
    from verify_services import verify_services
    from verify_tiers import verify_tiers

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ROM = DATA / "roms"
LAUNCHER = DATA / "launcher"
TEXTURES = DATA / "textures"


def check(value, context):
    if not value:
        raise ValueError(context)


def read(folder, name):
    file = folder / name
    opener = lzma.open if file.suffix == ".xz" else open
    with opener(file, "rt", encoding="utf-8", newline="") as fp:
        reader = csv.DictReader(fp, delimiter="\t")
        data = list(reader)
    check(data and all(None not in row and None not in row.values() for row in data), name)
    return data


def check_launcher():
    samples = read(LAUNCHER, "builds.tsv")
    ids = {x["version"].split(".")[-1] for x in samples}
    check(len(ids) == len(samples) == 6 and len({x["sha256"] for x in samples}) == 6, "samples")
    check(len({x["signer_sha256"] for x in samples}) == 1, "signer")
    catalog = read(LAUNCHER, "gates.tsv")
    vi = read(LAUNCHER, "gates.vi.tsv")
    typ = Counter(x["kind"] for x in catalog)
    check(typ == {"rule": 106, "trace": 17, "input": 11, "list": 10, "SDK limit": 2}, typ)
    page = (ROOT / "docs/launcher/catalog.md").read_text(encoding="utf-8")
    report = (ROOT / "reports/vi/Xiaomi-Launcher-Gates.html").read_text(encoding="utf-8")
    for n, (x, y) in enumerate(zip(catalog, vi, strict=True), 1):
        key = f"G{n:03}"
        check(key == x["id"] == y["ID"] and x["builds"] == y["builds"], key)
        check(set(x["builds"].split(",")) <= ids and x["finding"] and x["evidence"], key)
        check(f"### {key}\n" in page and f'id="{key}"' in report, key)
    pool = {x["offset_x27"]: x["value"] for x in read(LAUNCHER, "Dart-pool.tsv")}
    for idx, offset in [(137, "0x8e18"), (143, "0xdf50")]:
        check(ast.literal_eval(pool[offset]) == catalog[idx - 1]["finding"].split(", "), offset)

    dex = read(LAUNCHER, "DEX-calls.tsv")
    arm = read(LAUNCHER, "ARM64-calls.tsv")
    check(Counter(x["build"] for x in dex) == {
        "8367": 402, "10841": 544, "11718": 624, "2408": 788, "2372": 785}, "DEX sites")
    check(Counter(x["lib"] for x in arm) == {"D": 1285, "R": 163}, "ARM64 sites")
    check(len({(x["build"], x["dex"], x["caller"], x["line"]) for x in dex}) == len(dex),
          "duplicate DEX site")
    check(len({(x["lib"], x["site"]) for x in arm}) == len(arm), "duplicate ARM64 site")
    scans = read(LAUNCHER, "scan-counts.tsv")
    check(sum(int(x["invoke_lines"]) for x in scans) == 1716974, "DEX scan count")
    for x in scans:
        check(int(x["filtered_sites"]) == sum(r["build"] == x["build"] for r in dex), x)
    for x in read(LAUNCHER, "native-counts.tsv"):
        check(int(x["filtered_sites"]) == sum(r["lib"] == x["lib"] for r in arm), x)
    counts = Counter((x["lib"], x["destination"]) for x in arm)
    symbols = read(LAUNCHER, "ARM64-symbols.tsv")
    for x in symbols:
        check(counts[x["lib"], x["addr"]] == int(x["direct_sites"]), x)
    check(sum(int(x["direct_sites"]) for x in symbols) == len(arm), "unmatched targets")
    diffs = read(LAUNCHER, "compare-6-7.tsv.xz")
    results = Counter(x["result"] for x in diffs if x["path"].startswith("com/miui/home/"))
    check(results == {"identical": 4985, "diff": 211, "6 only": 15, "7 only": 18}, results)
    for x in diffs:
        a, b = x["sha256_smali6"], x["sha256_smali7"]
        expected = "7 only" if not a else "6 only" if not b else "identical" if a == b else "diff"
        check(expected == x["result"], x)
    check(len(read(LAUNCHER, "DEX-bool-index.tsv.xz")) == 30613, "boolean index")
    print(f"{len(catalog)} aligned catalog entries, {len(dex)} DEX and {len(arm)} ARM64 sites")
    print("Home classes in 6/7", dict(results))


def check_roms():
    arrays = json.loads((ROM / "arrays.json").read_text(encoding="utf-8"))
    locations = read(ROM, "resource-items.tsv")
    records = read(ROM, "builds.tsv")
    lookups = {r["build"]: r for r in read(ROM, "booster.tsv")}
    symbols = {(x["build"], x["line_or_va"], x["symbol_or_literal"])
               for x in read(ROM, "locations.tsv") if x["component"] == "MiuiBooster-DeviceLevelUtils"}
    ota = {r["build"]: r for r in read(ROM, "ota.tsv")}
    overlays = {r["build"]: set(r["public_arrays"].split(",")) for r in read(ROM, "overlay-arrays.tsv")}
    check(len(records) == len(arrays) == len(ota) == 10, "ROM count")
    check(len(locations) == sum(len(x) for entry in arrays.values() for x in entry.values()), "array lengths")
    for x in locations:
        key = x["array"]
        check(arrays[x["build"]][key][int(x["position_1_based"]) - 1] == x["value"], x)
    pairs = {}
    for row in records:
        build = row["build"]
        timestamp = datetime.fromtimestamp(int(ota[build]["post_timestamp"]), timezone.utc)
        check(timestamp.date().isoformat() == row["post_timestamp_UTC_date"], build)
        key = row["lookup_property"]
        check((build, lookups[build]["lookup_line"], key) in symbols, build)
        model = {"ro.product.device": "degas", "ro.product.name": "degas_global"}[key]
        a = arrays[build]
        check(not set(a).intersection(overlays[build]), build)
        platform = []
        for part in ("cpu", "gpu"):
            levels = [i for i, level in enumerate(("low", "middle", "high"), 1)
                      if "mt6897" in a[f"{level}_device_{part}_list"]]
            check(levels == [2], (build, part, levels))
            platform.extend(levels)
        names = a["white_list_device"]
        values = a["white_list_device_level"]
        check(len(names) == len(values) == len(set(names)) == int(row["device_count"]), build)
        pairs[build] = list(zip(names, values))
        index = str(names.index("degas") + 1) if "degas" in names else "-"
        check(index == row["degas_position_1_based"], build)
        fallback = f"v:1,c:{platform[0]},g:{platform[1]}"
        override = dict(pairs[build]).get(model)
        check((override or "-") == row["override"], build)
        result = override or fallback
        check(result == row["default_for_missing_key"], build)
        print(build, key, model, fallback, "->", result)
    before, after = pairs["OS1.0.8.0.UNEMIXM"], pairs["OS2.0.2.0.VNEMIXM"]
    check(before[:20] == after[:20] and before[-1] == ("degas", "v:1,c:3,g:3")
          and after[-1] == ("peridot", "v:1,c:2,g:2"), "pair 21")
    ops = read(ROM, "payload-ops.tsv")
    check(len(ops) == 345 and all(x["status"] == "match" for x in ops), "operation records")
    files = read(ROM, "files.tsv")
    for home in read(ROM, "bundled-launchers.tsv"):
        check(any(x["build"] == home["build"] and x["path"].endswith("/MiuiHome.apk")
                  and x["sha256"] == home["sha256"] for x in files), home)
    print(f"{len(files)} file records, {len(ops)} recorded operation checks")


def check_textures():
    faq = read(TEXTURES, "faq.tsv")
    check(len(faq) == 4 and len({x["image_sha256"] for x in faq}) == 1, "FAQ image")
    for locale in ("vn", "global"):
        pair = [x for x in faq if x["locale"] == locale]
        check(len(pair) == 2 and pair[0]["normalized_text_sha256"] == pair[1]["normalized_text_sha256"], locale)
    props = read(TEXTURES, "properties.tsv")
    pairs = read(TEXTURES, "pairs.tsv")
    check(len(pairs) == 6 and len({x["build"] for x in pairs}) == 6, "texture sample count")
    for row in pairs:
        build = row["build"]
        values = {x["property"].removeprefix("persist.sys."): x["value"] for x in props if x["build"] == build}
        pro = row["model"] == "14T Pro"
        check(values.get("background_blur_supported") == ("true" if pro else None), build)
        if pro:
            check(values["background_blur_status_default"] == "false", build)
        if build.startswith(("OS3.", "OS4.")):
            for key in ("cpulevel", "gpulevel"):
                check(values["computility." + key] == ("5" if pro else "4"), build)
        if build.startswith("OS4."):
            for key in ("cpulevel", "gpulevel", "devicelevel"):
                check(values["computilityV2." + key] == ("3" if pro else "2"), build)
    base = next(x for x in pairs if x["build"] == "OS1.0.8.0.UNEMIXM")
    check(any(x["build"] == base["build"] and x["path"] == "/product/etc/build.prop"
              and x["sha256"] == base["product_build_prop_sha256"] for x in read(ROM, "files.tsv")), base)
    print("Three 14T vs Pro pairs and four FAQ records agree")


def check_super_wallpaper():
    folder = DATA / "software-tier-gates" / "super-wallpaper"

    def samples(name, count):
        rows = read(folder, name)
        by_id = {r["sample"]: r for r in rows}
        check(len(by_id) == len(rows) == count, name)
        return by_id

    roms = samples("roms.tsv", 20)
    apps = samples("wallpaper.tsv", 20)
    themes = samples("themes.tsv", 12)
    check(themes.keys() < apps.keys() == roms.keys(), "Super Wallpaper sample IDs")
    check(sum(bool(r["full_zip_sha256"]) for r in roms.values()) == 9, "full ROMs")
    check(len({a["sha256"] for a in apps.values()}) == 16, "distinct MiWallpaper APKs")
    arrays = {}
    for row in read(folder, "arrays.tsv"):
        names = row["devices"].split(",")
        check(len(set(names)) == len(names) == int(row["count"]), row["array_id"])
        arrays[row["array_id"]] = set(names)
    counts = Counter(a["array_id"] for a in apps.values())
    check(arrays.keys() == counts.keys() and counts ==
          {"helper23": 1, "helper39": 17, "enable57": 2}, "device arrays")
    devices = {roms[k]["codename"] for k in "GRD"}
    check(devices == {"begonia", "rosemary", "spes"}, "Geometry comparison")
    check(all(devices.isdisjoint(names) for names in arrays.values()), "Geometry whitelist")
    methods = read(folder, "methods.tsv")
    check(len(methods) == 46 and {r["sample"] for r in methods} == apps.keys(), "DEX records")
    providers = {r["sample"] for r in methods if "WallpaperProvider;->call(" in r["signature"]}
    check(providers == {k for k, a in apps.items() if a["support_provider"]} ==
          set("PKIVNOFT"), "provider declarations and methods")
    check({k for k, a in apps.items() if a["list_activity"] == "1"} == set("PKIVNO"),
          "MiWallpaper list activities")
    check({k for k, t in themes.items() if t["queries_services"] == "1"} == {"D", "X"},
          "Themes service queries")
    check(all(group["C"]["sha256"] == group["E"]["sha256"] for group in (apps, themes)),
          "mojito MIUI 13 and 14")
    check(apps["F"]["sha256"] == apps["T"]["sha256"], "shared WallpaperT")
    for old, new in (("D", "F"), ("R", "T")):
        check(roms[old]["codename"] == roms[new]["codename"], new)
        check(int(apps[old]["version_code"]) < int(apps["H"]["version_code"]) <
              int(apps[new]["version_code"]), "552 version order")
        a = apps[new]
        check(a["array_id"] == "enable57" and a["base_enable"] == "false" and
              a["geometry_in_catalog"] == "1", "WallpaperT defaults")
    print("Super Wallpaper: 20 ROMs, 16 distinct APKs, 12 Themes pairs and 3 device arrays")


def check_power_menu():
    """Verify the derived ROM pairs and the subset accepted by the trial."""
    folder = DATA / "power-menu"
    roms = {row["rom"]: row for row in read(folder, "roms.tsv")}
    routes = {row["rom"]: row for row in read(folder, "routes.tsv")}
    check(len(roms) == 26 and roms.keys() == routes.keys(), "Power menu ROMs")
    check(len({r["codename"] for r in roms.values()}) == 6, "Power menu devices")
    check(Counter(r["route"] for r in routes.values()) ==
          {"direct11": 1, "policy11": 2, "loader12": 4, "loader13": 4, "plugin": 15},
          "Power menu routes")
    check(sum(bool(r["services_sha256"]) for r in roms.values()) == 12, "services.jar coverage")
    lab = ROOT / "tools" / "power-menu"
    profiles = (lab / "module/profiles.txt").read_text(encoding="utf-8").splitlines()
    compiled = (lab / "app/src/Profiles.java").read_text(encoding="utf-8")
    cases = re.findall(r'case "([^"]+)": return sdk == (\d+) && route\.equals\("([^"]+)"\)', compiled)
    expected = []
    for version, rom in roms.items():
        # The four OS1 recovery packages use V816 in the build fingerprint.
        fingerprint_version = version.replace("OS1.", "V816.", 1)
        check(version.endswith("MIXM") and version in rom["ota"] and
              f"/{fingerprint_version}:user/" in rom["fingerprint"], version)
        for name in ("host_sha256", "plugin_sha256", "powermenu_sha256", "manifest_xml_sha256"):
            check(re.fullmatch("[a-f0-9]{64}", rom[name]), (version, name))
        route = routes[version]["route"]
        check(routes[version]["predicted_ui"] == ("slider" if route == "plugin" else "grid"),
              (version, route))
        if route == "plugin":
            check(not routes[version]["legacy_call_or_reject"], version)
            continue
        sdk = rom["sdk"]
        check(sdk == {"direct11": "30", "policy11": "30",
                      "loader12": "31", "loader13": "33"}[route], version)
        service = rom["services_sha256"] if sdk == "30" else "-"
        check(service and rom["mod_device"].endswith("_global"), version)
        expected.append(" ".join([version, sdk, rom["mod_device"], route,
                                  rom["host_sha256"], rom["plugin_sha256"], service]))
    check(sorted(profiles) == sorted(expected), "Power menu controller profiles")
    check(sorted(cases) == sorted((v[0], v[1], v[3]) for v in map(str.split, expected)),
          "Power menu APK profiles")
    for before, after in (("V14.0.3.0.TKEMIXM", "V14.0.4.0.TKEMIXM"),
                          ("V14.0.2.0.TGCMIXM", "V14.0.3.0.TGCMIXM")):
        check(roms[before]["codename"] == roms[after]["codename"] and
              roms[before]["powermenu_sha256"] == roms[after]["powermenu_sha256"] and
              routes[before]["route"] == "loader13" and routes[after]["route"] == "plugin" and
              routes[before]["international_flag"] == routes[after]["package_read"] == "0x002b",
              (before, after))
    a, b = "V14.0.4.0.TGCMIXM", "V14.0.14.0.TMTMIXM"
    check(all(roms[a][k] == roms[b][k] for k in ("plugin_sha256", "powermenu_sha256")) and
          roms[a]["host_sha256"] != roms[b]["host_sha256"] and
          (routes[a]["route"], routes[b]["route"]) == ("plugin", "loader13"),
          "spes and tapas paired APKs")
    hyper = [r for v, r in routes.items() if v.startswith("OS1.")]
    check(len(hyper) == 4 and all(r["route"] == "plugin" for r in hyper) and
          Counter(r["default_or_legacy"] for r in hyper) ==
          {"MiuiGlobalActions (SystemUI)": 3, "GlobalActionsDialogLite": 1},
          "HyperOS 1 defaults")
    print("Power menu: 26 ROMs, 11 grid profiles, 15 predicted sliders, 4 trial routes")


def main():
    check_launcher()
    check_roms()
    check_textures()
    verify_tiers()
    verify_services()
    verify_lavender()
    verify_ads()
    check_super_wallpaper()
    check_power_menu()
    verify_viewpoint()
    verify_tapas()
    manifest = DATA / "SHA256SUMS"
    paths = set()
    for line in manifest.read_text().splitlines():
        digest, name = line.split("  ", 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
        paths.add(name)
    expected = {p.relative_to(ROOT).as_posix() for folder in (DATA, ROOT / "reports")
                for p in folder.rglob("*") if p.is_file() and p != manifest}
    check(paths == expected, "Unexpected or missing files in manifest")
    print(f"Verified {len(paths)} published data and report hashes")


if __name__ == "__main__":
    main()
