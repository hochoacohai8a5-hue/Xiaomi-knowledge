"""Verify the Xiaomi 14T rotation and Stack evidence against one local MiuiHome APK."""

import argparse
import csv
import hashlib
from pathlib import Path
import struct
import zipfile

if __package__:
    from .check_apks import require, rows, verify_arm
else:
    from check_apks import require, rows, verify_arm

EVIDENCE = Path(__file__).resolve().parents[1] / "data/software-tier-gates/degas"
LIBRARIES = {"R": "libapp_launcher.so", "D": "libapp.so"}


def table(name):
    with (EVIDENCE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_va(buf, address, size):
    """Translate an ELF virtual address using file-backed PT_LOAD ranges."""
    require(buf[:6] == b"\x7fELF\x02\x01" and buf[18:20] == b"\xb7\0", "Expected ELF64 AArch64")
    phoff, = struct.unpack_from("<Q", buf, 32)
    width, count = struct.unpack_from("<HH", buf, 54)
    for i in range(count):
        kind, _, offset, va, _, length = struct.unpack_from("<IIQQQQ", buf, phoff + i * width)
        if kind == 1 and va <= address and address + size <= va + length:
            pos = offset + address - va
            require(pos + size <= len(buf), "Truncated segment")
            return buf[pos:pos + size]
    raise ValueError(f"No file data at {address:#x}")


def check_sites(buf, sites):
    calls = []
    for row in sites:
        pc = int(row["site"], 16)
        require(read_va(buf, pc, 4).hex() == row["bytes_le"], f"Mismatch at {pc:#x}")
        if row["instruction"] == "bl":
            calls.append(dict(site=row["site"], instruction="BL", destination=row["operands"]))
    verify_arm(buf, calls)
    return len(calls)


def verify(path):
    sample = next(r for r in rows("builds") if r["version"] == "8.01.03.1383")
    sites = table("arm64-1383.tsv")
    require({r["lib"] for r in sites} == set(LIBRARIES), "Unexpected library set")
    require(len({(r["lib"], r["site"]) for r in sites}) == len(sites), "Duplicate site")
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    require(digest == sample["sha256"], "Expected exact Launcher 1383 APK")
    calls = 0
    with zipfile.ZipFile(path) as apk:
        for lib, name in LIBRARIES.items():
            buf = apk.read("lib/arm64-v8a/" + name)
            if lib == "R":
                key = b"persist.sys.computilityV2.devicelevel"
                require(read_va(buf, 0x26964D, len(key)) == key, "V2 key mismatch")
            calls += check_sites(buf, [r for r in sites if r["lib"] == lib])
    print(f"Launcher 1383: SHA-256 OK, V2 key, {len(sites)} instructions, {calls} BL targets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    verify(parser.parse_args().apk)
