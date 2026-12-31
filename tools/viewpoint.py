"""Check the Animation Viewpoint snapshot or inspect lock-screen resources in a local APK."""

import argparse
import csv
import hashlib
import re
import zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "animation-history" / "viewpoint"
BASE = "lock_screen_behind_enter"
SUBTLE = BASE + "_subtle"
SCALE = BASE + "_scale"
FOCUS = {BASE, SUBTLE, SCALE}
FLEUR = "OS1.0.9.0.TKEMIXM"
SPES = "OS1.0.8.0.TGCMIXM"
BEFORE = "V14.0.3.0.TKEMIXM"
AFTER = "V14.0.4.0.TKEMIXM"


def check(ok, context):
    if not ok:
        raise ValueError(context)


def read(name):
    with (DATA / (name + ".tsv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    check(rows and all(None not in r and None not in r.values() for r in rows), name)
    return rows


def percentage(word):
    """Decode a TYPE_FRACTION data word. Keep the parent-relative unit separate."""
    check(0 <= word < 2**32 and word & 15 in (0, 1), f"Invalid fraction {word:#x}")
    mantissa = word >> 8
    if mantissa >= 1 << 23:
        mantissa -= 1 << 24
    shift = (0, 7, 15, 23)[(word >> 4) & 3]
    value = Decimal(mantissa * 100) / (1 << shift)
    return format(value, "f") + ("%p" if word & 1 else "%")


def attributes(data):
    """Optional binary XML reader. Never derive the data word from formatted text."""
    from androguard.core.axml import END_DOCUMENT, START_TAG, AXMLParser
    from loguru import logger

    logger.disable("androguard")
    parser = AXMLParser(data)
    while parser.is_valid():
        event = next(parser)
        if event == END_DOCUMENT:
            return
        if event != START_TAG:
            continue
        for i in range(parser.getAttributeCount()):
            name = parser.getAttributeName(i)
            if not name.startswith(("from", "to", "pivot")) and name not in ("duration", "startOffset"):
                continue
            kind = parser.getAttributeValueType(i)
            word = parser.getAttributeValueData(i)
            yield (
                parser.name,
                name,
                f"0x{kind:02x}",
                f"0x{word:08x}",
                percentage(word) if kind == 6 else "",
            )
    raise ValueError("Incomplete binary XML")


def scan(path, decode=False):
    hashes, values = {}, {}
    with zipfile.ZipFile(path) as package:
        for info in package.infolist():
            if not re.fullmatch(r"res/anim/lock_screen_[^/]+\.xml", info.filename):
                continue
            name = Path(info.filename).stem
            check(name not in hashes, f"Duplicate {name}")
            data = package.read(info)
            hashes[name] = hashlib.sha256(data).hexdigest()
            if decode and name in FOCUS:
                values[name] = list(attributes(data))
    check(hashes, "No res/anim/lock_screen_*.xml in this archive")
    return hashes, values


def compare(build, hashes, values):
    matrix = {r["build"]: r for r in read("resources")}
    check(build in matrix, f"Unknown build {build}")
    lookup = {r["id"]: r["sha256"] for r in read("members")}
    expected = {k: lookup[v] for k, v in matrix[build].items() if k != "build" and v}
    diff = sorted(k for k in hashes.keys() | expected.keys() if hashes.get(k) != expected.get(k))
    check(not diff, f"{build} resource differences {diff}")
    for name, attrs in values.items():
        expected_attrs = [
            (r["element"], r["attribute"], r["type"], r["data"], r["exact_percent"])
            for r in read("values")
            if r["id"] == hashes[name][:12]
        ]
        check(attrs == expected_attrs, f"{build} attributes differ in {name}")


def verify_members(roms):
    builds = {r["build"] for r in roms}
    check(len(roms) == len(builds) == 95 and len({r["codename"] for r in roms}) == 10, "ROM sample")
    check(sum(bool(r["ota_sha256"]) for r in roms) == 4, "Full ZIP coverage")
    members = read("members")
    lookup = {r["id"]: r for r in members}
    check(len(lookup) == len(members), "Duplicate member prefix")
    for k, r in lookup.items():
        check(re.fullmatch("[0-9a-f]{64}", r["sha256"]) and r["sha256"][:12] == k, k)
    rows = read("resources")
    matrix = {r["build"]: {k: v for k, v in r.items() if k != "build"} for r in rows}
    check(len(rows) == len(builds) and set(matrix) == builds, "Resource matrix")
    counts = Counter()
    for build, row in matrix.items():
        for name, k in row.items():
            if k:
                check(lookup[k]["resource"] == name, (build, name))
                counts[k] += 1
    check(sum(counts.values()) == 846 and set(counts) == lookup.keys(), "AXML coverage")
    return matrix, lookup


def verify_values(lookup):
    values = {}
    for r in read("values"):
        k = r["id"]
        attrs = values.setdefault(k, {})
        attr = (r["element"], r["attribute"])
        check(attr not in attrs, (k, attr))
        attrs[attr] = int(r["data"], 16)
        value = percentage(attrs[attr]) if r["type"] == "0x06" else ""
        check(value == r["exact_percent"], (k, attr, value))
    check(set(values) == {k for k, m in lookup.items() if m["resource"] in FOCUS}, "Value coverage")
    for k, attrs in values.items():
        if ("scale", "fromXScale") in attrs:
            check(attrs["scale", "fromXScale"] == attrs["scale", "fromYScale"], k)
            for axis in "XY":
                check(percentage(attrs["scale", "to" + axis + "Scale"]) == "100%", k)
                check(percentage(attrs["scale", "pivot" + axis]) == "50%", k)
            duration = 400 if lookup[k]["resource"] == SCALE else 300
            check(attrs["scale", "duration"] == duration, k)
    return values


def verify_variants(roms, matrix, values):
    variants = Counter()
    matches = []
    for rom in roms:
        k = matrix[rom["build"]][SUBTLE]
        if not k:
            label = "absent"
        elif ("translate", "fromYDelta") in values[k]:
            check(values[k]["translate", "fromYDelta"] == 0x06666631, k)
            for tag in ("translate", "alpha"):
                check(values[k][tag, "duration"] == 233 and values[k][tag, "startOffset"] == 80, k)
            check(
                values[k]["alpha", "fromAlpha"] == 0 and values[k]["alpha", "toAlpha"] == 0x3F800000, k
            )
            label = "slide+fade"
        else:
            word = values[k]["scale", "fromXScale"]
            label = {0x008CCC20: "shrink", 0x79999A30: "grow"}[word]
            if label == "shrink":
                matches.append(rom)
        check(rom["subtle"] == label, rom["build"])
        variants[label] += 1
    check(variants == {"shrink": 22, "grow": 46, "slide+fade": 23, "absent": 4}, variants)
    check({r["codename"] for r in matches} == {"fleur"}, "Other codename found")
    check(
        Counter(r["region"] for r in matches)
        == {"MIXM": 11, "EUXM": 3, "TRXM": 2, "RUXM": 2, "INXM": 2, "IDXM": 1, "TWXM": 1},
        "Regional counts",
    )
    check(len({matrix[r["build"]][SUBTLE] for r in matches}) == 1, "Different shrink XMLs")
    check(sum(r["build"].startswith("OS1.") for r in matches) == 8, "HyperOS 1 count")
    for region, first in [(None, "V14.0.1.0.TKETRXM"), ("MIXM", AFTER)]:
        sample = (r for r in matches if not region or r["region"] == region)
        check(min(sample, key=lambda r: r["utc"])["build"] == first, first)
    check(
        Counter(r[SCALE] for r in matrix.values()) == {"e0eb8a053b05": 93, "": 2}, "Shared legacy scale"
    )
    for a, b in [(BEFORE, AFTER), (FLEUR, SPES)]:
        check([k for k in matrix[a] if matrix[a][k] != matrix[b][k]] == [SUBTLE], (a, b))


def verify_code(roms):
    builds = {r["build"] for r in roms}
    properties = read("properties")
    check({BEFORE, AFTER, FLEUR, SPES} <= {r["build"] for r in properties}, "Property coverage")
    check(
        all(
            r["build"] in builds and r["declaration"] == "persist.wm.enable_remote_keyguard_animation=0"
            for r in properties
        ),
        "Remote animation property",
    )
    methods = read("methods")
    check(all(m["build"] in builds for m in methods), "Unknown code sample")
    check(
        all(
            re.fullmatch("[0-9a-f]{64}", m[field])
            for m in methods
            for field in ("input_sha256", "listing_sha256")
        ),
        "Code digest",
    )

    def listings(build, source):
        return {
            m["method"]: m["listing_sha256"]
            for m in methods
            if m["build"] == build and m["source"] == source
        }

    ui = listings(FLEUR, "MiuiSystemUI.apk")
    check(len(ui) == 18 and ui == listings(SPES, "MiuiSystemUI.apk"), "SystemUI pair")
    fw = listings(BEFORE, "framework.jar")
    check(len(fw) == 2 and fw == listings(AFTER, "framework.jar"), "MIUI 14 selectors")
    services = listings(FLEUR, "services.jar")
    check(len(services) == 2 and services == listings(SPES, "services.jar"), "Flag conversion")
    for build in (SPES, FLEUR):
        (selector,) = [
            m for m in methods if m["build"] == build and "->createHiddenByKeyguardExit(" in m["method"]
        ]
        check("000c 0x10a006f" in selector["markers"], build)
        check(("0020 setHasRoundedCorners" in selector["markers"]) == (build == SPES), build)
    early = {r["build"] for r in roms if r["android"] == "14" and r["build"].startswith("OS1.")}
    callbacks = [
        m
        for m in methods
        if m["build"] in early and "KeyguardViewMediator$6;->onAnimationStart" in m["method"]
    ]
    check(len(early) == 6 and {m["build"] for m in callbacks} == early, "Remote coverage")
    for m in callbacks:
        check(
            "0005 onAnimationFinished" in m["markers"]
            and "0013 startKeyguardExitAnimation" in m["markers"],
            m["build"],
        )

    later = {v for v in builds if v.startswith(("OS2.", "OS3.", "OS4."))}
    updates = [m for m in methods if "doUnLockAppAnima" in m["method"] and "->onUpdate(" in m["method"]]
    check(len(later) == 6 and {m["build"] for m in updates} == later, "Surface update coverage")
    for m in updates:
        check(all(op in m["markers"] for op in ("setScale", "setMatrix", "setAlpha")), m["build"])
    for v in later:
        if v.startswith(("OS3.", "OS4.")):
            check(
                any(
                    m["build"] == v
                    and all(
                        x in m["markers"]
                        for x in (
                            "mBiometricUnlockInScreenOff",
                            "mBiometricFullAodUnlockInScreenOff",
                            "0x3f733333",
                            "0x3f7851ec",
                        )
                    )
                    for m in methods
                ),
                v,
            )


def verify_viewpoint():
    roms = read("roms")
    matrix, lookup = verify_members(roms)
    values = verify_values(lookup)
    verify_variants(roms, matrix, values)
    verify_code(roms)
    print("Animation Viewpoint · 95 builds, 846 XML entries, 22 fleur matches in 7 regions")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("apk", nargs="?", help="local framework-res.apk")
    cli.add_argument("--build", help="compare the XML set with this exact ROM")
    cli.add_argument("--decode", action="store_true", help="read typed values with Androguard 4.1.3")
    args = cli.parse_args()
    if args.apk:
        hashes, values = scan(args.apk, args.decode)
        for name, digest in sorted(hashes.items()):
            print(name, digest)
            for row in values.get(name, []):
                print(" ", *row)
        if args.build:
            compare(args.build, hashes, values)
            print(args.build, "matches the indexed lock-screen resources")
    elif args.decode or args.build:
        cli.error("--build and --decode require an APK")
    else:
        verify_viewpoint()
