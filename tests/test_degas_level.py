"""Offline checks. Never use a real adb connection during the test suite."""

import contextlib
import csv
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import degas_level as tool

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = "v:1,c:2,g:2", "v:1,c:3,g:3"


class DeviceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.backup = Path(temp.name) / "work" / "before.json"
        self.serial = "test-usb-transport"
        self.device = "degas"
        self.build = "OS4.0.2.0.XNEMIXM"
        self.user = "10"
        self.value = OLD
        self.writes = []
        self.ignore = self.deny = False
        self.next_value = self.next_user = None
        self.enterContext(patch.object(tool, "adb", side_effect=self.fake_adb))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def fake_adb(self, *args):
        if args == ("get-serialno",):
            return self.serial
        self.assertEqual(args[:3], ("-s", self.serial, "shell"))
        cmd = args[3:]
        if cmd == ("getprop", "ro.product.device"):
            return self.device
        if cmd == ("getprop", "ro.build.version.incremental"):
            return self.build
        if cmd == ("am", "get-current-user"):
            result = self.user
            if self.next_user is not None:
                self.user = self.next_user
            return result
        self.assertEqual(cmd[:3], ("settings", "--user", self.user if not self.next_user else "10"))
        self.assertEqual(cmd[4:6], ("system", "deviceLevelList"))
        if cmd[3] == "get":
            self.assertEqual(len(cmd), 6)
            result = self.value
            if self.next_value is not None:
                self.value = self.next_value
            return result
        self.assertEqual((cmd[3], len(cmd)), ("put", 7))
        self.assertIn(cmd[-1], (OLD, NEW))
        self.assertEqual(json.loads(self.backup.read_text())["original"], OLD)
        self.writes.append(cmd[-1])
        if self.deny:
            raise RuntimeError("SecurityException")
        if not self.ignore:
            self.value = cmd[-1]
        return ""

    def act(self, action):
        tool.run(action, self.backup)

    def test_default_status_and_already_high_do_not_write(self):
        with patch("sys.argv", ["degas_level.py"]):
            self.assertEqual(tool.main(), 0)
        self.value = NEW
        self.act("apply")
        self.assertFalse(self.backup.exists())
        self.assertFalse(self.writes)

    def test_round_trip_and_duplicate_restore(self):
        self.act("apply")
        original = self.backup.read_text()
        self.assertNotIn(self.serial, original)
        self.assertEqual(json.loads(original)["user"], "10")
        self.act("verify")
        self.act("restore")
        self.act("restore")
        self.assertEqual(self.backup.read_text(), original)
        self.assertEqual(self.value, OLD)
        self.assertEqual(self.writes, [NEW, OLD])

    def test_foreign_device_and_other_values_are_left_alone(self):
        self.device = "rothko"
        with self.assertRaises(ValueError):
            self.act("apply")
        self.device = "degas"
        for value in ("", "null", "Permission denial", OLD + ";v:2,c:3,g:3",
                      "v:1,c:2,g:3", "v:1,c:2,g:2 ", "v1;c2;g2", "v:1,c:4,g:4"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.value = value
                self.act("apply")
        self.assertFalse(self.backup.exists())
        self.assertFalse(self.writes)

    def test_backup_must_match_current_device_build_and_user(self):
        self.value = NEW
        with self.assertRaises(ValueError):
            self.act("restore")
        self.value = OLD
        self.act("apply")
        for field in ("serial", "build", "user"):
            with self.subTest(field=field), patch.object(self, field, "99"):
                for action in ("restore", "verify"):
                    with self.assertRaises(ValueError):
                        self.act(action)
        self.backup.write_text("{}")
        with self.assertRaises(ValueError):
            self.act("restore")
        self.value = OLD
        with self.assertRaises(ValueError):
            self.act("apply")
        self.assertEqual(self.backup.read_text(), "{}")
        self.assertEqual(self.writes, [NEW])

    def test_changed_setting_or_user_before_write(self):
        self.next_value = "null"
        with self.assertRaises(ValueError):
            self.act("apply")
        self.value, self.next_value, self.next_user = OLD, None, "11"
        with self.assertRaises(ValueError):
            self.act("apply")
        self.assertFalse(self.writes)

    def test_silent_failure_denial_and_later_reversion(self):
        self.ignore = True
        with self.assertRaises(RuntimeError):
            self.act("apply")
        self.ignore, self.deny = False, True
        with self.assertRaises(RuntimeError):
            self.act("apply")
        self.deny = False
        self.act("apply")
        self.value = OLD
        with self.assertRaises(ValueError):
            self.act("verify")
        self.assertEqual(self.writes, [NEW, NEW, NEW])


class FormatTests(unittest.TestCase):
    def test_records_match_all_ten_extracted_validators(self):
        with (ROOT / "data/roms/locations.tsv").open(encoding="utf-8") as src:
            validators = {row["build"]: row["symbol_or_literal"]
                          for row in csv.DictReader(src, delimiter="\t")
                          if row["component"] == "MiuiBooster-DeviceLevelUtils"
                          and row["symbol_or_literal"].startswith("^(v")}
        self.assertEqual(len(validators), 10)
        for build, literal in validators.items():
            with self.subTest(build=build):
                pattern = re.compile(literal.replace("\\\\", "\\"))
                for value in (OLD, NEW, OLD + ";v:2,c:3,g:3"):
                    self.assertIsNotNone(pattern.fullmatch(value))
                for value in ("v1;c3;g3", "v:1;c:3;g:3", "v:1,c:4,g:4"):
                    self.assertIsNone(pattern.fullmatch(value))

    def test_both_guides_use_the_same_commands(self):
        pages = [ROOT / "docs/guides" / f"xiaomi-14t-animation{suffix}.md"
                 for suffix in ("", ".vi")]
        english, vietnamese = [re.findall(r"^```sh\n(.+?)\n```", p.read_text(encoding="utf-8"),
                                          re.MULTILINE | re.DOTALL) for p in pages]
        self.assertEqual(english, vietnamese)
        writes = [line for block in english for line in block.splitlines() if " put " in line]
        self.assertEqual(writes, [
            f'adb shell "settings --user current put system deviceLevelList {value}"'
            for value in (NEW, OLD)
        ])


if __name__ == "__main__":
    unittest.main()
