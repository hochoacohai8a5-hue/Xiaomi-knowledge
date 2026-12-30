"""Recompute the two Launcher trace grids and cross-check the Global service samples."""

import csv
import re
from collections import Counter
from itertools import product
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "software-tier-gates" / "services"
SAMPLES = {
    "OS4.0.1.0.XOGMIXM": ("tanzanite", "338", "tier2"),
    "OS4.0.6.0.XPCMIXM": ("pudding", "339", "tier3"),
    "OS4.0.2.0.XNEMIXM": ("degas", "348", "tier3"),
}
DEVICES = ("tanzanite", "pudding", "degas")
OTA = ("diting", "plato")
VALUES = ("", "tier0", "tier1", "tier1_5", "tier2", "tier3")
VAULT = "personal_assistant_app_vault"
GOOGLE = "personal_assistant_google"
SAVED = ("", VAULT, GOOGLE)
LEGACY = "ro.com.miui.rsa"
SEARCH = LEGACY + ".search"
DEVICE = "ro.product.device"
CHOICE = "switch_personal_assistant"


def check(ok, context):
    if not ok:
        raise ValueError(context)


def rows(name):
    with (DATA / (name + ".tsv")).open(encoding="utf-8", newline="") as f:
        result = list(csv.DictReader(f, delimiter="\t"))
    check(result and all(None not in r and None not in r.values() for r in result), name)
    return result


def switch_case(search, legacy, device, saved):
    """Model can_switch_minus_screen, including the fallback read order."""
    reads = [SEARCH, LEGACY]
    allowed = search in ("tier1", "tier2") or legacy in ("tier1_5", "tier2")
    if not allowed:
        reads.append(DEVICE)
        if device in OTA:
            reads.append(CHOICE)
            allowed = bool(saved)
    return str(int(allowed)), "|".join(reads)


def routing_case(search, legacy, device, saved, region, *, build348):
    """Reduced model for the three tested Global products and the routing grid only."""
    check(device in DEVICES and search in ("tier2", "tier3") and saved in SAVED, "routing scope")
    reads = ["ro.product.name"]
    if build348:
        reads.append(DEVICE)
    reads.extend([SEARCH, LEGACY, "ro.miui.customized.region", DEVICE])
    google = search == "tier3" or legacy == "tier1" or region in ("mx_telcel", "lm_cr")
    writes = ""
    if not google:
        reads.extend([SEARCH, LEGACY, CHOICE])
        google = saved != VAULT
        if not saved:
            reads.extend([DEVICE, "ro.miui.build.region", SEARCH])
            writes = CHOICE + "=" + GOOGLE + "|open_personal_assistant=1"
    return str(int(google)), writes, "|".join(reads)


def verify_grid(libraries, routing, records):
    prefix = ["library_sha256", "search", "legacy_rsa", "device", "saved_choice"]
    if routing:
        prefix.append("customized_region")
        grid = product(
            libraries,
            ("tier2", "tier3"),
            ("", "tier1", "tier2"),
            DEVICES,
            SAVED,
            ("", "mx_telcel", "lm_cr"),
        )
        outputs = ("use_google", "intercepted_writes", "keys_read")
    else:
        grid = product(libraries, VALUES, VALUES, DEVICES + OTA, SAVED)
        outputs = ("can_switch", "keys_read")
    pending = set(grid)
    for row in records:
        key = tuple(row[k] for k in prefix)
        check(key in pending, ("duplicate or unexpected input", key))
        pending.remove(key)
        expected = (
            routing_case(*key[1:], build348=libraries[key[0]] == "348")
            if routing
            else switch_case(*key[1:])
        )
        check(tuple(row[k] for k in outputs) == expected, ("trace mismatch", key))
    check(not pending, ("missing input", next(iter(pending), None)))


def verify_services():
    builds = rows("builds")
    firmware = rows("firmware")
    for sample in (builds, firmware):
        check(len(sample) == 3 and {r["build"] for r in sample} == SAMPLES.keys(), "build IDs")
    for r in builds:
        device, version, _ = SAMPLES[r["build"]]
        check(
            r["codename"] == device
            and r["home_code"] == "801030" + version
            and r["home_version"].startswith("RELEASE-8.01.03." + version + "-")
            and (r["vault_version"], r["vault_code"]) == ("13.33.61", "20260937")
            and (r["android"], r["api"]) == ("17", "37"),
            r["build"],
        )
        check(
            r["ota_url"].startswith(
                "https://cdnorg.d.miui.com/"
                + r["build"]
                + "/"
                + device
                + "_global-ota_full-"
                + r["build"]
            ),
            "OTA identity",
        )
    hashes = {}
    for r in firmware:
        _, version, tier = SAMPLES[r["build"]]
        check(r["search"] == r["feature"] == tier, "shipped tier pair")
        check(r["init_file"] == "init.miui.google_revenue_share_v4_" + tier + ".rc", "init")
        check(
            r["ms"] == "android-xiaomi-terr1-rso" + tier[-1]
            and r["pg"] == "android-xiaomi-deo" + tier[-1],
            "client IDs",
        )
        for name, value in r.items():
            if name.endswith("_sha256"):
                check(re.fullmatch("[0-9a-f]{64}", value), name)
            if name.endswith("_file_offset"):
                check(int(value, 16) > 0, name)
        hashes[version] = r
    for field, count in [("home", 3), ("vault", 1), ("dart", 3), ("rust", 2), ("init", 2)]:
        check(len({r[field + "_sha256"] for r in firmware}) == count, field)
    check(hashes["338"]["rust_sha256"] == hashes["339"]["rust_sha256"], "shared Rust")
    check(hashes["339"]["init_sha256"] == hashes["348"]["init_sha256"], "shared tier3 rc")
    libraries = {hashes[v]["rust_sha256"]: v for v in ("338", "348")}
    verify_grid(libraries, False, rows("switch"))
    verify_grid(libraries, True, rows("routing"))
    calls = rows("app-vault-calls")
    check(Counter(c["dex"] for c in calls) == {"classes.dex": 6, "classes2.dex": 31}, "DEX calls")
    print("Three Global ROMs, 37 indexed DEX calls, 1,080 switch and 324 routing traces")


if __name__ == "__main__":
    verify_services()
