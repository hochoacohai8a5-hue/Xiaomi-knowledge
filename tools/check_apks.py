"""Verify the six reference APKs offline. Supply only trusted, unmodified inputs."""

import argparse
import csv
import hashlib
import re
import struct
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "launcher"


def rows(name):
    with (DATA / (name + ".tsv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def uleb(buf, pos):
    value = 0
    for shift in range(0, 35, 7):
        byte = buf[pos]
        pos += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, pos
    raise ValueError("Invalid ULEB128")


# Widths in 16-bit code units for the standard, unquickened Dalvik opcodes.
WIDTHS = {}
for width, ranges in enumerate((
    "01 04 07 0a-12 1d 1e 21 27 28 7b-8f b0-cf",
    "02 05 08 13 15 16 19 1a 1c 1f 20 22 23 29 2d-3d 44-6d 90-af d0-e2 fe ff",
    "03 06 09 14 17 1b 24-26 2a-2c 6e-72 74-78 fc fd",
    "fa fb",
    "18",
), 1):
    for segment in ranges.split():
        bounds = segment.split("-")
        for opcode in range(int(bounds[0], 16), int(bounds[-1], 16) + 1):
            WIDTHS[opcode] = width


def invokes(buf, code):
    """Walk just the code_item instruction array, skipping switch and array data."""
    size, = struct.unpack_from("<I", buf, code + 12)
    pos, end = code + 16, code + 16 + 2 * size
    while pos < end:
        op = buf[pos]
        if op == 0:
            tag, n = struct.unpack_from("<HH", buf, pos)
            if tag == 0:
                width = 1
            elif tag == 0x100:
                width = 4 + 2 * n
            elif tag == 0x200:
                width = 2 + 4 * n
            elif tag == 0x300:
                count, = struct.unpack_from("<I", buf, pos + 4)
                width = 4 + (n * count + 1) // 2
            else:
                raise ValueError(f"Unexpected payload {tag:#x}")
        else:
            width = WIDTHS[op]
            if 0x6E <= op <= 0x72 or 0x74 <= op <= 0x78:
                yield struct.unpack_from("<H", buf, pos + 2)[0]
        pos += width * 2
    require(pos == end, "Instruction boundary mismatch")


def verify_dex(buf, calls):
    """Compare multiplicity for each indexed caller/target descriptor in one DEX."""
    require(buf[:4] == b"dex\n" and buf[4:7] <= b"040", "Expected classic DEX")

    def u32(at):
        return struct.unpack_from("<I", buf, at)[0]

    strings, types, protos, methods = (u32(i) for i in (60, 68, 76, 92))

    def string(idx):
        _, start = uleb(buf, u32(strings + 4 * idx))
        return buf[start:buf.index(b"\0", start)].decode("utf-8", "replace")

    def typename(idx):
        return string(u32(types + 4 * idx))

    def method(idx):
        owner, proto, name = struct.unpack_from("<HHI", buf, methods + 8 * idx)
        ret, params = struct.unpack_from("<II", buf, protos + 12 * proto + 4)
        args = struct.unpack_from(f"<{u32(params)}H", buf, params + 4) if params else ()
        desc = "(" + "".join(map(typename, args)) + ")" + typename(ret)
        return typename(owner)[1:-1], string(name) + desc

    want = defaultdict(Counter)
    for x in calls:
        want[x["caller"], x["method"]][x["owner"], x["target"] + x["descriptor"]] += 1
    classes = {owner for owner, _ in want}
    for i in range(u32(96)):
        offset = u32(100) + 32 * i
        if typename(u32(offset))[1:-1] not in classes:
            continue
        pos = u32(offset + 24)
        counts = []
        for _ in range(4):
            count, pos = uleb(buf, pos)
            counts.append(count)
        for _ in range(2 * sum(counts[:2])):
            _, pos = uleb(buf, pos)
        for count in counts[2:]:
            idx = 0
            for _ in range(count):
                delta, pos = uleb(buf, pos)
                idx += delta
                _, pos = uleb(buf, pos)
                code, pos = uleb(buf, pos)
                caller = method(idx)
                if caller in want:
                    actual = Counter(method(dst) for dst in invokes(buf, code))
                    for dst, total in want.pop(caller).items():
                        require(actual[dst] == total, (caller, dst, total, actual[dst]))
    require(not want, f"Missing methods {list(want)[:3]}")


def verify_arm(buf, calls):
    """Map executable PT_LOAD segments to file offsets and check B/BL immediates."""
    require(buf[:6] == b"\x7fELF\x02\x01" and buf[18:20] == b"\xb7\x00", "Expected ELF64 AArch64")
    phoff, = struct.unpack_from("<Q", buf, 32)
    width, count = struct.unpack_from("<HH", buf, 54)
    segments = []
    for i in range(count):
        kind, flags, off, va, _, size = struct.unpack_from("<IIQQQQ", buf, phoff + i * width)
        if kind == 1 and flags & 1:
            segments.append((va, va + size, off))
    for x in calls:
        pc = int(x["site"], 16)
        start, _, off = next(seg for seg in segments if seg[0] <= pc <= seg[1] - 4)
        word, = struct.unpack_from("<I", buf, off + pc - start)
        expected = {"B": 0x14000000, "BL": 0x94000000}[x["instruction"]]
        require(word & 0xFC000000 == expected, x)
        rel = ((word & 0x3FFFFFF) ^ 0x2000000) - 0x2000000
        require(pc + 4 * rel == int(x["destination"], 16), x)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory containing the six APK files")
    args = parser.parse_args()
    lookup = {}
    for file in args.directory.glob("*.apk"):
        with file.open("rb") as fp:
            lookup[hashlib.file_digest(fp, "sha256").hexdigest()] = file
    dex, arm = rows("DEX-calls"), rows("ARM64-calls")
    for sample in rows("builds"):
        version = sample["version"]
        build = version.split(".")[-1]
        require(sample["sha256"] in lookup, f"Missing exact APK for {version}")
        with zipfile.ZipFile(lookup[sample["sha256"]]) as apk:
            names = apk.namelist()
            dexes = sorted(n for n in names if re.fullmatch(r"classes\d*\.dex", n))
            require(len(dexes) == int(sample["dex_count"]), version)
            require(sorted(n for n in names if n.startswith("lib/") and n.endswith(".so"))
                    == sorted(sample["native"].split(",")), version)
            checked = 0
            for name in dexes:
                label = "smali" if name == "classes.dex" else "smali_" + name[:-4]
                selected = [x for x in dex if x["build"] == build and x["dex"] == label]
                verify_dex(apk.read(name), selected)
                checked += len(selected)
            if build == "1383":
                for lib in rows("libraries"):
                    if lib["build"] != build:
                        continue
                    buf = apk.read("lib/arm64-v8a/" + lib["library"])
                    require(hashlib.sha256(buf).hexdigest() == lib["sha256"], lib)
                    key = {"libapp.so": "D", "libapp_launcher.so": "R"}.get(lib["library"])
                    selected = [x for x in arm if x["lib"] == key]
                    verify_arm(buf, selected)
                    checked += len(selected)
                require(checked == len(arm), version)
            else:
                require(checked == sum(x["build"] == build for x in dex), version)
            print(version, "SHA-256 OK,", len(dexes), "DEX,", checked, "indexed sites checked")


if __name__ == "__main__":
    main()
