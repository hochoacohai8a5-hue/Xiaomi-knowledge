"""Check the published 14T evidence and the offline APK reader without proprietary inputs."""

import struct
import tempfile
import unittest
from pathlib import Path

from tools import check_degas_1383 as check


class Degas1383Tests(unittest.TestCase):
    def test_sample_identity(self):
        builds = {row["manifest"]: row for row in check.rows("builds")}
        sources = {row["id"]: row for row in check.table("sources.tsv")}
        for key in ("A", "P"):
            sample = sources[key]
            entry = builds[sample["source"]]
            self.assertEqual(sample["sha256"], entry["sha256"])
            self.assertEqual(sample["bytes"], entry["bytes"])

    def test_sites_and_direct_calls(self):
        rows = check.table("arm64-1383.tsv")
        sites = {(r["lib"], r["site"]): r for r in rows}
        self.assertEqual(len(sites), len(rows))
        self.assertEqual(len(sites), 64)
        self.assertEqual(sum(r["instruction"] == "bl" for r in rows), 25)
        for site in ("0xa5b160", "0xa7d81c"):
            self.assertEqual(sites["D", site]["bytes_le"], "3f0c00f1")
        self.assertEqual({r["caller"].split(".")[-1] for r in rows
                          if r["operands"] == "0x1ba0a84"},
                         {"startPush", "startPop", "reversePushToPop", "reversePopToPush"})
        for row in rows:
            self.assertEqual(len(bytes.fromhex(row["bytes_le"])), 4)
            if row["instruction"] == "bl":
                word = int.from_bytes(bytes.fromhex(row["bytes_le"]), "little")
                self.assertEqual(word >> 26, 37)
                rel = word & 0x3ffffff
                if rel >= 1 << 25:
                    rel -= 1 << 26
                self.assertEqual(int(row["site"], 16) + 4 * rel, int(row["operands"], 16))

    def test_file_backed_addresses_and_corruption(self):
        buf = bytearray(132)
        buf[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<H", buf, 18, 183)
        struct.pack_into("<Q", buf, 32, 64)
        struct.pack_into("<HH", buf, 54, 56, 1)
        struct.pack_into("<IIQQQQQ", buf, 64, 1, 5, 128, 0x4000, 0, 4, 8)
        buf[128:] = bytes.fromhex("01000094")
        row = dict(site="0x4000", bytes_le="01000094", instruction="bl", operands="0x4004")
        self.assertEqual(check.check_sites(buf, [row]), 1)
        with self.assertRaises(ValueError):
            check.read_va(buf, 0x4001, 4)
        with self.assertRaises(ValueError):
            check.check_sites(buf, [dict(row, operands="0x4008")])
        buf[128] ^= 1
        with self.assertRaisesRegex(ValueError, "Mismatch"):
            check.check_sites(buf, [row])

    def test_reject_other_apk_before_opening_zip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "other.apk"
            path.write_bytes(b"other build")
            with self.assertRaisesRegex(ValueError, "1383"):
                check.verify(path)
