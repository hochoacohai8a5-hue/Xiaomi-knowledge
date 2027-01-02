"""Regression tests for the 4 GB tapas observations. No Android device required."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools import check_tapas_apks, verify_tapas as audit


class EvidenceTests(unittest.TestCase):
    def test_all_tables(self):
        audit.verify_tapas()

    def test_inverse_and_bounds(self):
        for value, px in [(0.46666667, 800), (0.48418748, 1641),
                          (0.47889584, 1387), (0.49420834, 2122)]:
            self.assertEqual(audit.target_y(value), px)
        for bad in (0.405, 0.45, 0.50, 0.52):
            with self.assertRaises(ValueError):
                audit.target_y(bad)

        with self.assertRaises(ValueError):
            audit.target_y(0.4, magic=0)

    def test_dock_counterexample_and_corruption(self):
        event = audit.rows("events")[-1]
        self.assertEqual((event["target"], event["same_id"]), ("true", "false"))
        audit.verify_event(event)
        for change in (dict(target="false"), dict(log_delta_ms="1652"),
                       dict(original_close="0.4"), dict(same_id="true")):
            with self.assertRaises(ValueError):
                audit.verify_event(dict(event, **change))

    def test_unknown_digest_rejected_before_zip_parse(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "other.apk"
            file.write_bytes(b"unrecognized")
            with self.assertRaisesRegex(ValueError, "unknown SHA"):
                check_tapas_apks.check(file)


@unittest.skipUnless(shutil.which("bash") and shutil.which("awk"), "Bash and awk required")
class TraceTests(unittest.TestCase):
    script = audit.DATA.parents[2] / "tools/tapas-target-read.sh"

    def test_offline_marker_intervals(self):
        lines = []
        for r in audit.rows("trace"):
            if r["pid"] != "-":
                lines.append(f"01-02 {r['time']} {r['pid']} 1 I {r['source']}: {r['message']}")
        result = subprocess.run(["bash", self.script, "offline"], input="\n".join(lines) + "\n",
                                text=True, capture_output=True, check=True)
        self.assertIn("delta_ms=1295 target=false same_spring_id=no", result.stdout)
        self.assertIn("delta_ms=1653 target=true same_spring_id=no", result.stdout)
        self.assertIn("delta_ms=553 target=true same_spring_id=yes", result.stdout)

    def test_kitchen_offline(self):
        lines = ["01-02 10:00:00.000 555 555 I TapasKitchen: PACE OPEN_FROM_HOME id=12 bypass=1",
                 "01-02 10:00:01.123 555 555 I TapasKitchen: ICON_CLOSE_NAV bypass=1 target=false",
                 "01-02 10:00:01.127 555 555 I TapasKitchen: PACE CLOSE_TO_HOME id=18 bypass=1"]
        result = subprocess.run(["bash", self.script, "offline"], input="\n".join(lines) + "\n",
                                text=True, capture_output=True, check=True)
        self.assertIn("delta_ms=1123 target=false same_spring_id=no", result.stdout)

    def test_stub_adb_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            stub = Path(folder) / "adb"
            calls = Path(folder) / "calls"
            stub.write_text('#!/bin/sh\necho "$*" >> "$CALLS"\n'
                            'case "$*" in "shell pidof com.miui.home") echo 234;; esac\n')
            stub.chmod(0o700)
            env = dict(os.environ, PATH=folder + os.pathsep + os.environ["PATH"], CALLS=str(calls))
            for arg in ("history", "live"):
                subprocess.run(["bash", self.script, arg], env=env, check=True, capture_output=True)
            self.assertEqual(calls.read_text().splitlines(), [
                "shell pidof com.miui.home",
                "logcat -b main -v threadtime --pid=234 -d *:V",
                "shell pidof com.miui.home",
                "shell dumpsys package com.miui.home",
                "logcat -b main -d -v threadtime --pid=234 Tapas14T:I TapasKitchen:I *:S",
                "logcat -b main -v threadtime --pid=234 -T 1 *:V",
            ])
