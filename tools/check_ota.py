"""Check selected byte ranges in an original Xiaomi 14T OTA ZIP, without unpacking it."""

import argparse
import base64
import csv
import hashlib
import struct
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "roms"


def rows(file, build):
    with (DATA / file).open(encoding="utf-8") as fp:
        return [x for x in csv.DictReader(fp, delimiter="\t") if x["build"] == build]


def digest(fp, start, length):
    fp.seek(start)
    h = hashlib.sha256()
    while length:
        block = fp.read(min(length, 1024 * 1024))
        if not block:
            raise ValueError("Truncated OTA range")
        h.update(block)
        length -= len(block)
    return h.digest()


def verify(path, ota, ops):
    with zipfile.ZipFile(path) as archive:
        entry = archive.getinfo("payload.bin")
        if entry.compress_type != zipfile.ZIP_STORED or entry.file_size != int(ota["payload_bytes"]):
            raise ValueError("Expected the original uncompressed payload.bin and matching size")
        metadata = dict(line.split("=", 1) for line in
                        archive.read("payload_properties.txt").decode().splitlines() if "=" in line)
    with path.open("rb") as fp:
        fp.seek(entry.header_offset)
        header = fp.read(30)
        if header[:4] != b"PK\x03\x04":
            raise ValueError("Bad ZIP local header")
        name_len, extra_len = struct.unpack_from("<HH", header, 26)
        start = entry.header_offset + 30 + name_len + extra_len
        count = int(ota["metadata_bytes"])
        expected = ota["metadata_hash_base64"]
        if metadata.get("METADATA_HASH") != expected or metadata.get("METADATA_SIZE") != str(count):
            raise ValueError("Metadata properties do not match the release")
        if not 0 < count <= entry.file_size or digest(fp, start, count) != base64.b64decode(expected, validate=True):
            raise ValueError("Metadata hash mismatch")
        for x in ops:
            offset, size = int(x["absolute_ota_start"]), int(x["compressed_size"])
            if offset < start + count or size <= 0 or offset + size > start + entry.file_size:
                raise ValueError("Operation range outside payload data")
            if digest(fp, offset, size).hex() != x["expected_data_sha256"]:
                raise ValueError(f"Mismatch in {x['partition']} operation {x['op']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", help="For example OS2.0.2.0.VNEMIXM")
    parser.add_argument("ota", type=Path, help="Unmodified local OTA ZIP")
    args = parser.parse_args()
    records = rows("ota.tsv", args.build)
    ops = rows("payload-ops.tsv", args.build)
    if len(records) != 1 or not ops:
        parser.error("Build has no unique record with operation data")
    verify(args.ota, records[0], ops)
    print(args.build, "metadata and", len(ops), "operation ranges match")
    print("Scope excludes full payload hashes and signature verification.")


if __name__ == "__main__":
    main()
