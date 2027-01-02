"""Check known MiuiHome APKs offline. Read only files matching the audit hashes."""
import argparse
import hashlib
import json
import re
import struct
import zipfile
from collections import defaultdict
from pathlib import Path

if __package__:
    from .check_apks import require, uleb
    from .verify_tapas import DATA, rows
else:
    from check_apks import require, uleb
    from verify_tapas import DATA, rows


OPS = {
    "invoke-static": 0x71, "invoke-virtual": 0x6e, "invoke-interface": 0x72,
    "invoke-static/range": 0x77, "iget-boolean": 0x55, "iget-object": 0x54,
    "iput-boolean": 0x5c, "sget-boolean": 0x63, "sput-boolean": 0x6a,
}
PREFIX = "Lcom/miui/home/recents/"
SAMPLE = {
    "anim/StateManager": {"ENABLE_MUTI_WINDOWELEMENT", "windowElementOldList",
                          "shouldCancelSurfaceAndView", "cancelAnim", "setToOld",
                          "changeWindowElementLayers", "hasSameElementInOldList"},
    "anim/StateManager$HomeState": {"launchIconView"},
    "anim/WindowElement": {"cancelSurfaceAnimOnly", "mSurfaceCanceled", "mRunningBitmap",
                           "changeLayers", "resetFloatingIcon", "initFloatingIcon"},
    "views/FloatingIconView2": {"setAppScreenShotBitmap", "drawWinBackForeground"},
    "NavStubView": {"screenshotForMultiWindow"},
}
CLASSES = {PREFIX + name + ";": name for name in SAMPLE}


def dex(data, expected, declarations, seen):
    def u(pos):
        return struct.unpack_from("<I", data, pos)[0]

    def h(pos):
        return struct.unpack_from("<H", data, pos)[0]

    def string(index):
        _, start = uleb(data, u(u(60) + 4 * index))
        return data[start:data.index(b"\0", start)].decode("ascii", "replace")

    def typ(index):
        return string(u(u(68) + 4 * index))

    def member(idx, method):
        off = u(92 if method else 84) + idx * 8
        name = string(u(off + 4))
        head = typ(h(off)) + "->" + name
        if not method:
            return name, head + " " + typ(h(off + 2))
        proto = u(76) + 12 * h(off + 2)
        p = u(proto + 8)
        args = "".join(typ(h(p + 4 + i * 2)) for i in range(u(p))) if p else ""
        return name, head + "(" + args + ")" + typ(u(proto + 4))

    for j in range(u(96)):
        off = u(100) + j * 32
        cls = typ(u(off))
        owner = CLASSES.get(cls)
        if not owner and cls not in expected:
            continue
        if owner:
            declarations.add(owner)
        pos = u(off + 24)
        if not pos:
            continue
        counts = []
        for _ in range(4):
            count, pos = uleb(data, pos)
            counts.append(count)
        for group, count in enumerate(counts):
            idx = 0
            for _ in range(count):
                delta, pos = uleb(data, pos)
                idx += delta
                _, pos = uleb(data, pos)
                if group >= 2:
                    code, pos = uleb(data, pos)
                    if not code:
                        continue
                name, full = member(idx, group >= 2)
                if owner and name in SAMPLE[owner]:
                    declarations.add(owner + "->" + name)
                if group < 2:
                    continue
                for key in expected.get(cls, {}).get(full, []):
                    _, offset, op, target = key
                    require(0 <= offset < u(code + 12) - 1, key)
                    loc = code + 16 + 2 * offset
                    require(data[loc] == OPS[op], key)
                    require(member(h(loc + 2), op.startswith("invoke"))[1] == target, key)
                    seen.add(key)


def check(path):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    matched = [r for r in json.loads((DATA / "roms.json").read_text()) if r["apk_sha256"] == digest]
    require(matched, f"{path.name} has an unknown SHA-256")
    sites = rows("handoff") + rows("geometry")
    for record in matched:
        expected = defaultdict(lambda: defaultdict(list))
        count = 0
        for r in sites:
            if r["rom"] == record["ota"]:
                caller = r["caller"]
                expected[caller.split("->")[0]][caller].append(
                    (caller, int(r["dex_offset_u16"], 16), r["op"], r["target"]))
                count += 1
        seen, declarations, hashes = set(), set(), {}
        with zipfile.ZipFile(path) as apk:
            for name in apk.namelist():
                if re.fullmatch(r"classes(?:[0-9]+)?\.dex", name):
                    data = apk.read(name)
                    hashes[name] = hashlib.sha256(data).hexdigest()
                    dex(data, expected, declarations, seen)
        require(hashes == record["dex_sha256"], "DEX digest mismatch")
        require(sorted(declarations) == record["declarations"], "Unexpected class members")
        require(count and len(seen) == count, f"Expected {count} sites, found {len(seen)}")
        print(record["ota"], record["version"], f"{count} references checked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path, nargs="+")
    for file in parser.parse_args().apk:
        check(file)
