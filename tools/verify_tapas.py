"""Check the tapas traces and the published 208 comparison without a phone."""
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data/software-tier-gates/tapas"


def require(ok, detail):
    if not ok:
        raise ValueError(f"tapas: {detail}")


def rows(name):
    with (DATA / (name + ".tsv")).open(encoding="utf-8", newline="") as f:
        result = list(csv.DictReader(f, delimiter="\t"))
    require(result and all(None not in r and None not in r.values() for r in result), name)
    return result


def ms(value):
    t = datetime.strptime(value, "%H:%M:%S.%f")
    return ((3600 * t.hour + 60 * t.minute + t.second) * 1000 + t.microsecond // 1000)


def target_y(first, height=2400, magic=1.0):
    # Inverse for the observed full spring branch. Endpoint clipping is not invertible.
    value = float(first)
    require(magic > 0 and 0.45 * magic < value < 0.50 * magic, "outside the interior of the interpolation")
    ratio = (value / magic - 0.45) / 0.05
    return round(height * ratio)


def verify_event(r):
    elapsed = ms(r["icon_close_nav"]) - ms(r["open_from_home"])
    require(elapsed == int(r["log_delta_ms"]) > 0, "marker times")
    require(ms(r["close_to_home"]) >= ms(r["icon_close_nav"]), "close before lookup")
    same = r["spring_id_open"] == r["spring_id_close"]
    require(str(same).lower() == r["same_id"], "object identity")
    value = float(r["firstInput_close"])
    y = target_y(value)
    require(y == int(r["estimated_target_y_at_magic_1"]), "response inverse")
    require(abs(float(r["original_close"]) - 0.8 * value) < 1e-6, "device ratio")
    require(abs(float(r["effective_close"]) - value) < 1e-6, "pace correction")
    require(r["target"] in ("true", "false"), "target flag")
    if r["target"] == "false":
        require(y == 800, "fallback center")
    else:
        require(abs(y - int(r["icon_y_from_first_open_in_group"])) <= 3, "icon center")


def verify_tapas():
    builds = json.loads((DATA / "roms.json").read_text())
    by_rom = {b["ota"]: b for b in builds}
    require(len(builds) == len(by_rom) == 6, "six ROMs")
    t, d = "OS2.0.208.0.VMTMIXM", "OS2.0.208.0.VNEMIXM"
    require(by_rom[t]["apk_sha256"] == by_rom["OS2.0.210.0.VMTMIXM"]["apk_sha256"], "208/210")
    for b in builds:
        require(b["sdk"] == "35" and b["product_props"]["persist.sys.hyper_transition_v"] == "2", b["ota"])
        for marker in ("anim/StateManager->ENABLE_MUTI_WINDOWELEMENT",
                       "anim/StateManager->windowElementOldList",
                       "anim/WindowElement->cancelSurfaceAnimOnly"):
            require((marker in b["declarations"]) == (b["device"] != "tapas"), marker)
    calls = rows("handoff")
    require(len(calls) == 116 and set(c["rom"] for c in calls) == set(by_rom), "handoff references")
    for op in rows("ota-ranges"):
        require(op["ota"] in by_rom and int(op["length"]) > 0 and
                re.fullmatch("[a-f0-9]{64}", op["sha256_payload_op"]), op["ota"])
    for r in rows("comparison"):
        require(set(r) == set(by_rom) | {"method"}, r["method"])
        require(r[t] == r["OS2.0.210.0.VMTMIXM"], "208/210 comparison")
        if r["method"] == "Launcher->shouldShowUserPresentAnimation":
            require(len({r[k] for k in by_rom}) == 1 and r[t] != "-", "Fly")
    geometry = rows("geometry")
    require(Counter(g["rom"] for g in geometry) == {t: 10, d: 10}, "geometry sites")
    for g in geometry:
        name = "isUseSimpleOpenCloseAnim" if g["rom"] == t else "isLowLevelOrLiteDevice"
        if g["rom"] == d and "NavStubView;" in g["caller"]:
            name += "OrSpecialDevice"
        require(g["target"].endswith("->" + name + "()Z"), g["caller"])
    files = rows("files")
    require(Counter(f["build"] for f in files) == {t: 11, d: 11}, "22 file digests")
    for f in files:
        name = f["extracted_filename"]
        b = by_rom[f["build"]]
        if "MiuiHome.apk" in name:
            require(f["sha256"] == b["apk_sha256"], name)
        if name in b["files_sha256"]:
            require(f["sha256"] == b["files_sha256"][name], name)
    methods = rows("methods")
    require(len({m["descriptor"] for m in methods}) == len(methods) == 100, "method index")
    for m in methods:
        a, b = m["tapas_decoded_sha256"], m["degas_decoded_sha256"]
        flag = "only_11770_side" if not a else "only_11727_side" if not b else "same" if a == b else "different"
        require((a or b) and m["decoded_instructions"] == flag, m["method"])
    inputs = {r["key"]: r["value"] for r in rows("inputs")}
    require(inputs["ro.build.version.incremental"] == t and inputs["versionName"] == by_rom[t]["version"], "inputs")
    trace = rows("trace")
    require(len(trace) == 112 and all(ms(r["time"]) >= 0 for r in trace), "trace")
    lab = rows("parallel")
    require([int(r["trial"]) for r in lab] == list(range(1, 10)), "lab trial IDs")
    for r in lab:
        times = [ms(r[k]) for k in ("probe", "B_created", "BOTH_RUNNING", "A_inactive")]
        require(times == sorted(times) and r["overlapSeen"] == "true", "LAB order")
        for i, k in ((2, "both_ms"), (3, "inactive_ms")):
            # logcat timestamps and the module's elapsed clock can differ slightly.
            require(abs(times[i] - times[0] - int(r[k])) <= 2, k)
    ev = rows("events")
    for r in ev:
        verify_event(r)
    require(Counter((r["profile"], r["target"]) for r in ev) ==
            {("pace", "false"): 4, ("pace", "true"): 12, ("pair", "true"): 2}, "profile counts")
    require(Counter(int(r["opening_group"]) for r in ev) ==
            {1: 1, 2: 1, 3: 6, 4: 1, 5: 6, 6: 1, 7: 1, 8: 1}, "opening series")
    require(any(r["log_delta_ms"] == "1653" and r["same_id"] == "false" and
                r["target"] == "true" for r in ev), "dock counterexample")
    print("tapas: 6 ROMs, 100 method signatures, 9 lab trials, 18 closes across 8 opening series")


if __name__ == "__main__":
    verify_tapas()
