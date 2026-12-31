"""Build-specific read-only extraction from Xiaomi's full recovery ZIP.
No mounting or ROM flashing. Only the two matching block-OTA entries are decoded.
Requires Python 3.11+ and Brotli. A pinned ZIP digest prevents cross-build use.
"""

import hashlib
import struct
import sys
import zipfile
from pathlib import Path

import brotli

ROM_SHA256 = "2a1d250f77274e8e8ded366a209a9b2b13676c60dcc08a056de33cfe8e53d83b"
BLOCK = 4096
PARTS = {
    "system": (
        224,
        {
            536: "app/MiuiSystemUIPlugin/MiuiSystemUIPlugin.apk",
            1051: "build.prop",
            1531: "etc/device_features/lavender.xml",
            2277: "framework/MiuiBooster.jar",
            2447: "framework/framework-ext-res/framework-ext-res.apk",
            2449: "framework/framework.jar",
            4780: "priv-app/MiuiHome/MiuiHome.apk",
            4784: "priv-app/MiuiSystemUI/MiuiSystemUI.apk",
        },
    ),
    "vendor": (129, {416: "build.prop"}),
}


def blocks(z, part):
    instructions = z.read(part + ".transfer.list").decode().splitlines()
    if instructions[0] != "4":
        raise ValueError("Unexpected transfer-list format")
    decoder = brotli.Decompressor()
    buf = bytearray()
    with z.open(part + ".new.dat.br") as stream:
        for line in instructions[4:]:
            kind, ranges = line.split()
            if kind in ("erase", "zero"):
                continue
            if kind != "new":
                raise ValueError(kind)
            r = list(map(int, ranges.split(",")))
            assert r[0] == len(r) - 1 and r[0] % 2 == 0
            for a, b in zip(r[1::2], r[2::2]):
                n = (b - a) * BLOCK
                while len(buf) < n:
                    chunk = stream.read(524288)
                    if not chunk and decoder.is_finished():
                        raise ValueError("Too few blocks")
                    buf.extend(decoder.process(chunk))
                yield a, b, memoryview(bytes(buf[:n]))
                del buf[:n]


def read_layout(data, part):
    table, names = PARTS[part]
    # In this OTA the inodes of interest are in the first ext4 block group.
    assert data[1080:1082] == b"\x53\xef"
    assert struct.unpack_from("<I", data, 4104)[0] == table
    assert struct.unpack_from("<H", data, 1112)[0] == 256
    layout = {}
    for ino, path in names.items():
        base = table * BLOCK + (ino - 1) * 256
        size = struct.unpack_from("<I", data, base + 4)[0]
        magic, n, _, depth = struct.unpack_from("<HHHH", data, base + 40)
        assert magic == 0xF30A and depth == 0 and 0 < n <= 4
        extents = []
        for j in range(n):
            logical, length, high, physical = struct.unpack_from(
                "<IHHI", data, base + 52 + j * 12
            )
            assert high == 0 and 0 < length < 32768
            extents.append((logical, physical, physical + length))
        name = "vendor-build.prop" if part == "vendor" else f"{ino}_{Path(path).name}"
        layout[name] = (size, extents)
    return layout


def collect(z, part, out):
    for a, b, data in blocks(z, part):
        if a == 0:
            layout = read_layout(data, part)
            # Preserve logical holes in the APK by pre-sizing the regular file.
            for name, (size, _) in layout.items():
                with (out / name).open("xb") as f:
                    f.truncate(size)
            limit = max(end for _, runs in layout.values() for _, _, end in runs)
        for name, (size, runs) in layout.items():
            for offset, start, end in runs:
                lo, hi = max(a, start), min(b, end)
                if lo >= hi:
                    continue
                dst = (offset + lo - start) * BLOCK
                with (out / name).open("r+b") as f:
                    f.seek(dst)
                    f.write(data[(lo - a) * BLOCK : (hi - a) * BLOCK][: size - dst])
        if b >= limit:
            break
    else:
        raise ValueError("Missing extents")
    for name in layout:
        with (out / name).open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()
        if actual != EXPECTED[name]:
            raise ValueError("Extracted file mismatch: " + name)
        print("OK", name, actual)


DATA = Path(__file__).resolve().parents[2] / "data/software-tier-gates/lavender"
EXPECTED = {
    line.split("\t")[-1]: line.split("\t")[2]
    for line in (DATA / "files.tsv").read_text(encoding="utf-8").splitlines()[1:]
}
if __name__ == "__main__":
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    with src.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != ROM_SHA256:
            raise SystemExit(
                "The ZIP does not match the full V12.5.1.0.QFGMIXM sample."
            )
    out.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(src) as z:
        for part in PARTS:
            collect(z, part, out)
