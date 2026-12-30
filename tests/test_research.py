"""Offline checks. No Xiaomi binaries or Android hardware required."""

import base64
import hashlib
import os
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from urllib.parse import unquote

from tools import check_apks, check_ota

ROOT = Path(__file__).resolve().parents[1]


class OtaTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / "test.zip"
        meta = b"metadata"
        body = b"selected-operation"
        sha = base64.b64encode(hashlib.sha256(meta).digest()).decode()
        self.ota = {"metadata_bytes": len(meta), "metadata_hash_base64": sha,
                    "payload_bytes": len(meta + body)}
        with zipfile.ZipFile(self.file, "w") as archive:
            archive.writestr("payload_properties.txt", f"METADATA_HASH={sha}\nMETADATA_SIZE={len(meta)}\n")
            archive.writestr("payload.bin", meta + body)
        self.op = {"partition": "product", "op": "0", "compressed_size": len(body),
                   "absolute_ota_start": self.file.read_bytes().index(body),
                   "expected_data_sha256": hashlib.sha256(body).hexdigest()}

    def test_original_zip_offsets(self):
        check_ota.verify(self.file, self.ota, [self.op])

    def test_reject_changed_bytes(self):
        data = self.file.read_bytes().replace(b"selected-operation", b"modified-operation")
        self.file.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "Mismatch in product"):
            check_ota.verify(self.file, self.ota, [self.op])

    def test_reject_metadata_change(self):
        self.file.write_bytes(self.file.read_bytes().replace(b"metadata", b"metadatz"))
        with self.assertRaisesRegex(ValueError, "Metadata hash mismatch"):
            check_ota.verify(self.file, self.ota, [self.op])

    def test_reject_offset_outside_payload(self):
        with self.assertRaisesRegex(ValueError, "outside payload"):
            check_ota.verify(self.file, self.ota, [dict(self.op, absolute_ota_start=0)])


class PackageTests(unittest.TestCase):
    def test_branch_target_and_opcode(self):
        buf = bytearray(140)
        buf[:6] = b"\x7fELF\x02\x01"
        buf[18:20] = b"\xb7\x00"
        struct.pack_into("<Q", buf, 32, 64)
        struct.pack_into("<HH", buf, 54, 56, 1)
        struct.pack_into("<IIQQQQ", buf, 64, 1, 5, 128, 0x2000, 0, 12)
        struct.pack_into("<II", buf, 128, 0x94000002, 0x17ffffff)
        forward = dict(site="0x2000", destination="0x2008", instruction="BL")
        backward = dict(site="0x2004", destination="0x2000", instruction="B")
        check_apks.verify_arm(buf, [forward, backward])
        for change in (dict(destination="0x2004"), dict(instruction="B")):
            with self.assertRaises(ValueError):
                check_apks.verify_arm(buf, [dict(forward, **change)])

    def test_skip_dalvik_data(self):
        # Fill-array payload contains a word resembling an invoke. Only count real calls.
        words = [0x71, 13, 0, 0, 0x300, 2, 2, 0, 0x71, 99, 0x77, 14, 0, 0xe]
        buf = bytes(12) + struct.pack("<I", len(words)) + struct.pack("<14H", *words)
        self.assertEqual(list(check_apks.invokes(buf, 0)), [13, 14])


@unittest.skipUnless(shutil.which("bash"), "Bash required for collector test")
class CollectorTests(unittest.TestCase):
    def test_read_only_with_stub_adb(self):
        with tempfile.TemporaryDirectory() as temp:
            stub = Path(temp) / "adb"
            stub.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$TRACE"\n')
            stub.chmod(0o700)
            trace = Path(temp) / "calls"
            env = dict(os.environ, PATH=temp + os.pathsep + os.environ["PATH"], TRACE=str(trace))
            for args in ([], ["--logs"]):
                trace.write_text("")
                subprocess.run(["bash", ROOT / "tools/collect-14t.sh", *args], check=True, env=env)
                commands = trace.read_text()
                self.assertEqual("logcat -d" in commands, bool(args))
                self.assertIn("system/deviceLevelList", commands)
                for key in ("persist.sys.background_blur_supported_overlay",
                            "persist.sys.background_blur_setting",
                            "persist.sys.enabled_passwindow_blur_filter",
                            "secure/material_style_selected"):
                    self.assertIn(key, commands)
                self.assertNotRegex(commands, r"\b(?:su|setprop|reboot|force-stop|put|delete|reset)\b")


class LinkTests(unittest.TestCase):
    def test_local_document_links(self):
        for page in ROOT.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if target.startswith("https://"):
                    continue
                name, _, fragment = target.partition("#")
                linked = (page.parent / unquote(name)).resolve() if name else page
                self.assertTrue(linked.is_relative_to(ROOT) and linked.exists(), (page, target))
                if fragment:
                    headings = re.findall(r"^#+ (.*)$", linked.read_text(encoding="utf-8"), re.M)
                    anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                    self.assertIn(fragment, anchors, (page, target))


if __name__ == "__main__":
    unittest.main()
