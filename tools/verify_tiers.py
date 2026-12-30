"""Offline consistency checks and reduced models of the sampled Xiaomi graphics decisions."""

import csv
import json
from collections import Counter
from itertools import product
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "software-tier-gates"
CPU_GPU = (-1, 4, 5, 6, 7)
V2 = (-1, 2, 3, 4, 5)
GRID = tuple(product(CPU_GPU, CPU_GPU, V2, (0, 1)))
OUTPUTS = (
    "background_blur_supported",
    "advanced_visual_release",
    "bionic_material_supported",
    "background_blur_status_default",
)
BITS = ("pass_blur", "blur_blend", "gradient_blur", "glass", "glass_bloom")
PRODUCT = "product/etc/build.prop"
SF = "system_ext/lib64/libsurfaceflinger.so"


def surface_writes(os_version, cpu, gpu, device, overlay):
    """Return property_set requests only. A missing key leaves its previous value alone."""
    support, release, bionic, default = OUTPUTS
    level = min(cpu, gpu)
    writes = {}
    if os_version == 4:
        high = level == 6 or device == 4
        if not overlay and (high or device == 3):
            writes.update({support: "true", release: "6", bionic: "true"})
            if high:
                writes[default] = "true"
    elif os_version == 3:
        if level in (5, 6):
            enabled = level == 6 or not overlay
            writes[support] = str(enabled).lower()
            writes[release] = "4" if enabled else "0"
            if level == 6:
                writes[default] = str(not overlay).lower()
    else:
        raise ValueError("Only the sampled HyperOS 3 and 4 policies are modeled")
    return writes


def filter_materials(mask, *, supported, bionic, gradient):
    """Apply the View capability checks to a resolved package mask."""
    if not supported:
        return 0
    if not bionic:
        mask &= ~0x08
    if not gradient:
        mask &= ~0x04
    return mask


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp, delimiter="\t"))


def require(ok, context):
    if not ok:
        raise ValueError(context)


def read_cases():
    result = {}
    for r in rows("cases.tsv"):
        key = tuple(int(r[n]) for n in ("cpu", "gpu", "v2_device", "overlay"))
        cases = result.setdefault(r["build"], {})
        require(key not in cases, ("duplicate case", r))
        cases[key] = {k: r[k] for k in OUTPUTS if r[k] != "-"}
    return result


def product_inputs(initial):
    levels = [
        int(initial.get(k, -1))
        for k in ("computility.cpulevel", "computility.gpulevel", "computilityV2.devicelevel")
    ]
    overlay = initial.get("background_blur_supported_overlay", "0")
    return (*levels, int(overlay in ("true", "1")))


def verify_tiers():
    builds = rows("roms.tsv")
    ids = {r["build"] for r in builds}
    require(len(ids) == len(builds) == 13, "ROM identities")
    files = rows("files.tsv")
    digests = {(r["build"], r["path"]): r["sha256"] for r in files}
    require(len(digests) == len(files) == 92, "file identities")
    props = rows("properties.tsv")
    for r in props:
        require((r["build"], r["path"]) in digests and int(r["line"]) > 0, r)
    for v in ids:
        require(
            any(
                r["build"] == v
                and r["property"] == "ro.surface_flinger.supports_background_blur"
                and r["value"] == "1"
                for r in props
            ),
            v,
        )
    for r in rows("../textures/pairs.tsv"):
        if r["build"] in ids:
            require(digests[r["build"], PRODUCT] == r["product_build_prop_sha256"], r)
    markers = rows("markers.tsv")
    require(len(markers) == 13 and {r["build"] for r in markers} == ids, "marker builds")
    for r in markers:
        v = r["build"]
        present = "1" if v.startswith("OS") else "0"
        require(r["sf_support_literal"] == present, r)
        require(r["sf_init_symbol_name"] == str(int(v.startswith(("OS3.", "OS4.")))), r)
        wm = present if (v, "system_ext/framework/miui-services.jar") in digests else "-"
        require(all(r[key] == wm for key in ("wm_enable", "wm_compute", "wm_default")), r)
    calls = rows("skia.tsv")
    require(len({(r["build"], r["call_va"]) for r in calls}) == len(calls) == 21, "Skia sites")
    for v in sorted(x for x in ids if x.startswith(("OS1.", "OS2."))):
        api = "property_get_int32" if v.startswith("OS1.") else "property_get_bool"
        require(
            any(
                r["build"] == v
                and r["api"] == api
                and r["property"] == "persist.sys.background_blur_setting"
                for r in calls
            ),
            v,
        )
    for r in rows("methods.tsv"):
        require(any(v == r["build"] and Path(p).name == r["file"] for v, p in digests), r)

    traces = read_cases()
    native = json.loads((DATA / "native.json").read_text(encoding="utf-8"))
    subset = {v for v in ids if v.startswith(("OS3.", "OS4."))}
    require(
        len(native) == len(subset) == 7 and {r["build"] for r in native} == set(traces) == subset,
        "native subset",
    )
    for r in native:
        v = r["build"]
        require(digests[v, SF] == r["lib_sha"], v)
        require(
            all(
                any(
                    f"::SurfaceFlinger::{method}(" in sym
                    for _, names in r["callers"]
                    for sym in names
                )
                for method in ("init", "binderDied")
            ),
            ("callers", v),
        )
        expected = {
            p["property"].removeprefix("persist.sys."): p["value"]
            for p in props
            if p["build"] == v
            and p["path"] == PRODUCT
            and p["property"].startswith(
                (
                    "persist.sys.computility",
                    "persist.sys.background_blur",
                    "persist.sys.advanced_visual",
                    "persist.sys.bionic_material",
                )
            )
        }
        require(r["initial"] == expected, ("product", v))
        require(("computilityV2.devicelevel" in r["reads"]) == v.startswith("OS4."), r)
        require(set(traces[v]) == set(GRID), ("grid", v))
        for key, writes in traces[v].items():
            require(writes == surface_writes(int(v[2]), *key), (v, key, writes))
        require(traces[v][product_inputs(expected)] == r["writes"], ("product run", v))

    pkgs = rows("packages.tsv")
    require(len({r["package"] for r in pkgs}) == len(pkgs) == 29, "package count")
    for r in pkgs:
        require(all(r[k] in ("0", "1") for k in BITS), r)
        require(sum(int(r[k]) << i for i, k in enumerate(BITS)) == int(r["fallback_mask"], 16), r)
    require(Counter(r["fallback_mask"] for r in pkgs) == {"0x1f": 14, "0x17": 15}, "package masks")
    print(
        f"Software Tier Gates: {len(ids)} ROMs, {len(calls)} Skia sites, "
        f"{len(traces)} libraries, {sum(map(len, traces.values()))} traces, {len(pkgs)} packages"
    )


if __name__ == "__main__":
    verify_tiers()
