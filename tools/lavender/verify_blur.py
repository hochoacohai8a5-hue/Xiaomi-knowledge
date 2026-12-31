"""Check the lavender replay tables offline and optionally verify a local extraction."""

import ast
import csv
import hashlib
import itertools
import sys
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data/software-tier-gates/lavender"
PANELS = ("Control Center", "Notification panel")
RATIOS = ("0.0", "0.5", "1.0", "1.25")
RATINGS = ("1", "2", "3")
RAM_TIERS = {"3": "1", "4": "1", "6": "2"}


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def check(condition, context):
    if not condition:
        raise ValueError(context)


def sdm660_default():
    lines = (DATA / "arrays.txt").read_text(encoding="utf-8").splitlines()
    arrays = {
        line.split()[0]: ast.literal_eval(lines[i + 1])
        for i, line in enumerate(lines)
        if "_device_" in line and " 0x" in line
    }
    check(
        {"white_list_device None", "white_list_device_level None"} <= set(lines),
        "overrides",
    )
    for part, tier, position in (("cpu", "middle", 7), ("gpu", "low", 2)):
        matches = [
            key for key, items in arrays.items() if part in key and "sdm660" in items
        ]
        check(matches == [f"{tier}_device_{part}_list"], (part, matches))
        check(arrays[matches[0]].index("sdm660") + 1 == position, matches[0])
    return "v:1,c:2,g:1"


def expected_trace(gpu, surface, ratio):
    """For the four tested ratios, including a clear and an early return."""
    if ratio == "1.25":
        return "skip"
    if gpu == "1":
        return f"#{int(float(ratio) * 255):02X}6E6E6E"
    apply = "/apply" if surface == PANELS[0] else ""
    if ratio == "0.0":
        return f"setBlur/setBlur(0)/tx.apply{apply}/WM(0.0,flags=0)"
    if ratio == "0.5":
        return f"setBlur/setBlur(1)/setBlurRatio(0.5)/setBlurMode(0)/tx.apply{apply}"
    if ratio == "1.0":
        return f"setBlur{apply}/WM(1.0,flags=4)"
    raise ValueError(ratio)


def verify_tables():
    default = sdm660_default()
    valid = {f"v:1,c:{c},g:{g}" for c, g in itertools.product(RATINGS, repeat=2)}
    inputs = valid | {"None", "v1;c3;g3"}
    levels = rows("levels.tsv")
    mapping = {(r["ram_GiB_prior_to_tiering"], r["input"]): r for r in levels}
    check(len(mapping) == len(levels) == 33, "duplicate or missing levels")
    check(set(mapping) == set(itertools.product(RAM_TIERS, inputs)), "level grid")
    for (ram, raw), row in mapping.items():
        stored = raw if raw in valid else default
        check(row["stored"] == stored and int(row["writes"]) == (raw != stored), row)
        check(stored == f"v:1,c:{row['cpu']},g:{row['gpu']}", row)
        check(row["ram"] == RAM_TIERS[ram], row)
        check(row["overall"] == min(row["cpu"], row["gpu"], row["ram"]), row)

    remaining = set(itertools.product(RAM_TIERS, ("1", "3"), inputs, PANELS, RATIOS))
    for row in rows("branches.tsv"):
        key = tuple(
            row[k] for k in ("ram_input", "animation_stub", "raw", "surface", "ratio")
        )
        check(key in remaining, ("unexpected or duplicate case", key))
        remaining.remove(key)
        level = mapping[row["ram_input"], row["raw"]]
        check(row["saved"] == level["stored"] and row["gpu"] == level["gpu"], row)
        check(int(row["isLowGpu"]) == (level["gpu"] == "1"), row)
        check(
            row["observed_calls"]
            == expected_trace(level["gpu"], row["surface"], row["ratio"]),
            row,
        )
    check(not remaining, ("missing panel cases", len(remaining)))

    methods = rows("methods.tsv")
    sites = rows("callsites.tsv")
    offsets = {
        m["class_and_signature"]: m["code_item_bytes"]
        for m in methods
        if m["artifact"] == "MiuiSystemUI.apk" and m["dex"] == "classes.dex"
    }
    check(len(rows("files.tsv")) == 9 and len(methods) == 68, "file or method count")
    check(
        len(sites) == 9 and len({s["systemui_caller"] for s in sites}) == 8, "callers"
    )
    check(
        len({(s["systemui_caller"], s["invoke_position_code_units"]) for s in sites})
        == 9,
        "duplicate instruction",
    )
    for site in sites:
        check(offsets[site["systemui_caller"]] == site["code_item_bytes"], site)
    print(
        "Redmi Note 7 Global · 33 classifier runs, 528 panel traces, 9 calls in 8 methods"
    )


def verify_dex(root):
    from loguru import logger

    logger.remove()
    from androguard.core.dex import DEX

    methods = rows("methods.tsv")
    paths = {}
    for f in rows("files.tsv"):
        p = root / f["extracted_name"]
        with p.open("rb") as file:
            check(
                hashlib.file_digest(file, "sha256").hexdigest() == f["sha256"], p.name
            )
        paths[Path(f["rom_path"]).name] = p
    checked = 0
    for artifact in sorted({r["artifact"] for r in methods}):
        import gc

        with zipfile.ZipFile(paths[artifact]) as z:
            d = DEX(z.read("classes.dex"))
        index = {
            m.get_class_name() + "->" + m.get_name() + m.get_descriptor(): m
            for c in d.get_classes()
            for m in c.get_methods()
        }
        for row in methods:
            if row["artifact"] != artifact:
                continue
            m = index[row["class_and_signature"]]
            check(m.get_code_off() == int(row["code_item_bytes"], 16), row)
            checked += 1
        if artifact == "MiuiSystemUI.apk":
            for r in rows("callsites.tsv"):
                m = index[r["systemui_caller"]]
                check(m.get_code_off() == int(r["code_item_bytes"], 16), r)
                ins = dict(m.get_instructions_idx())[
                    2 * int(r["invoke_position_code_units"], 16)
                ]
                check(
                    ins.get_name() == "invoke-static"
                    and ins.get_output().endswith(
                        "Lcom/android/keyguard/utils/DeviceLevelUtils;->isLowGpuDevice()Z"
                    ),
                    r,
                )
        del d, index, m
        gc.collect()
    print("OK: 9 file digests,", checked, "DEX method offsets, 9 call instructions")


if __name__ == "__main__":
    verify_tables()
    if len(sys.argv) > 1:
        verify_dex(Path(sys.argv[1]))
