"""Offline checks for the power menu snapshot and bilingual terminal guide."""

import re
import unittest
from pathlib import Path

from tools.verify import check_power_menu

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "ui/ui power menu/get new power ui menu on unsupported devices"


class PowerMenuTests(unittest.TestCase):
    def test_profiles(self):
        check_power_menu()

    def test_terminal_steps_match(self):
        def snippets(name):
            text = (GUIDE / name).read_text(encoding="utf-8")
            return re.findall(r"```bash\n(.*?)\n```", text, re.S)

        commands = snippets("README.md")
        self.assertEqual(commands, snippets("README.vi.md"))
        self.assertTrue(commands)
        flow = "\n".join(commands)
        self.assertLess(flow.index("control.sh check"), flow.index("adb install"))
        self.assertLess(flow.index("control.sh observe"), flow.index("control.sh trial"))
        self.assertIn("touch /data/adb/modules/xk_miui_menu/disable", flow)
        self.assertNotIn("setenforce", flow)
        self.assertNotIn("resetprop", flow)
