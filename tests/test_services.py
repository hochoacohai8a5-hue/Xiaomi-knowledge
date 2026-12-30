"""Service-policy edge cases, trace integrity and read-only collection."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.verify_services import (
    CHOICE,
    DEVICE,
    GOOGLE,
    VAULT,
    routing_case,
    rows,
    switch_case,
    verify_grid,
)

ROOT = Path(__file__).resolve().parents[1]


class DiscoverTests(unittest.TestCase):
    def test_tier1_depends_on_generation(self):
        self.assertEqual(switch_case("tier1", "", "degas", "")[0], "1")
        self.assertEqual(switch_case("", "tier1", "degas", "")[0], "0")

    def test_ota_requires_both_inputs(self):
        for device in ("diting", "plato"):
            self.assertEqual(switch_case("tier3", "", device, "")[0], "0")
            allowed, trace = switch_case("tier3", "", device, VAULT)
            self.assertEqual(allowed, "1")
            self.assertTrue(trace.endswith(DEVICE + "|" + CHOICE))
        self.assertEqual(switch_case("tier3", "", "degas", VAULT)[0], "0")

    def test_saved_choice_and_precedence(self):
        for latest in (True, False):
            for search, legacy, region in [
                ("tier3", "tier2", ""),
                ("tier2", "tier1", ""),
                ("tier2", "", "mx_telcel"),
                ("tier2", "", "lm_cr"),
            ]:
                self.assertEqual(switch_case(search, legacy, "degas", VAULT)[0], "1")
                result, writes, trace = routing_case(
                    search, legacy, "degas", VAULT, region, build348=latest
                )
                self.assertEqual((result, writes), ("1", ""))
                self.assertNotIn(CHOICE, trace)

    def test_google_default_and_saved_choice(self):
        for choice in ("", GOOGLE, VAULT):
            result, writes, trace = routing_case(
                "tier2", "", "tanzanite", choice, "", build348=False
            )
            self.assertEqual(result, "0" if choice == VAULT else "1")
            self.assertIn(CHOICE, trace)
            self.assertEqual(
                writes, "" if choice else f"{CHOICE}={GOOGLE}|open_personal_assistant=1"
            )

    def test_reject_damaged_trace(self):
        records = rows("routing")
        hashes = {row["build"]: row["rust_sha256"] for row in rows("firmware")}
        libs = {hashes["OS4.0.6.0.XPCMIXM"]: "339", hashes["OS4.0.2.0.XNEMIXM"]: "348"}
        for bad in (
            records[:-1],
            records + records[:1],
            [dict(records[0], keys_read="")] + records[1:],
        ):
            with self.assertRaises(ValueError):
                verify_grid(libs, True, bad)


class CollectorTests(unittest.TestCase):
    def test_only_queries_and_filtered_output(self):
        with tempfile.TemporaryDirectory() as folder:
            adb = Path(folder) / "adb"
            log = Path(folder) / "calls"
            adb.write_text("""#!/bin/sh
printf '%s\\n' "$*" >> "$CALLS"
if [ "$2" = dumpsys ]; then
    printf '%s\\n' '  User 0: private-state' '    disabledComponents:' '      com.mi.globalminusscreen.LauncherAlias' '      unrelated.app'
fi
""")
            adb.chmod(0o755)
            env = dict(os.environ, PATH=folder + os.pathsep + os.environ["PATH"], CALLS=str(log))
            res = subprocess.run(
                ["sh", ROOT / "tools/collect-app-vault.sh"],
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("disabledComponents: com.mi.globalminusscreen.LauncherAlias", res.stdout)
            self.assertNotIn("private-state", res.stdout)
            self.assertNotIn("unrelated.app", res.stdout)
            commands = log.read_text()
            self.assertIn("settings --user current get system", commands)
            self.assertEqual(commands.count("resolve-activity"), 2)
            self.assertNotRegex(
                commands, r"\b(setprop|delete|put|disable|enable|uninstall|am|su)\b"
            )
