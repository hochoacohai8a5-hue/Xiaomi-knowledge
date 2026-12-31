"""Regression checks for the Redmi Note 7 Global MIUI 12.5 study."""

import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.lavender import verify_blur

ROOT = Path(__file__).resolve().parents[1]


class LavenderTests(unittest.TestCase):
    def test_cpu_alone_cannot_select_blur(self):
        traces = verify_blur.rows("branches.tsv")
        for panel in verify_blur.PANELS:
            results = {
                r["raw"]: r["observed_calls"]
                for r in traces
                if r["surface"] == panel
                and r["ratio"] == "1.0"
                and r["ram_input"] == "4"
                and r["animation_stub"] == "1"
            }
            for key in ("None", "v1;c3;g3", "v:1,c:2,g:1", "v:1,c:3,g:1"):
                self.assertEqual(results[key], "#FF6E6E6E")
            minimal = results["v:1,c:2,g:2"]
            self.assertIn("WM(1.0,flags=4)", minimal)
            self.assertEqual(minimal, results["v:1,c:1,g:2"])
            self.assertEqual(minimal, results["v:1,c:3,g:3"])

    def test_reject_duplicate_or_wrong_trace(self):
        read = verify_blur.rows
        cases = read("branches.tsv")
        for bad in (cases[1], dict(cases[0], observed_calls="skip")):

            def altered(name, first=bad):
                return [first, *cases[1:]] if name == "branches.tsv" else read(name)

            with (
                patch.object(verify_blur, "rows", altered),
                self.assertRaises(ValueError),
            ):
                verify_blur.verify_tables()

    def test_explorer_matches_saved_traces(self):
        html = (ROOT / "reports/vi/Redmi-Note-7-Global-Control-Center.html").read_text(
            encoding="utf-8"
        )
        data, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
        levels = {
            (r["ram_GiB_prior_to_tiering"], r["input"]): r["overall"]
            for r in verify_blur.rows("levels.tsv")
        }
        expected = {}
        for row in verify_blur.rows("branches.tsv"):
            if row["raw"].startswith("v:1,"):
                key = "|".join(row[k] for k in ("raw", "ram_input", "surface", "ratio"))
                pair = [row["observed_calls"], levels[row["ram_input"], row["raw"]]]
                self.assertEqual(expected.setdefault(key, pair), pair)
        self.assertEqual(len(expected), 216)
        self.assertEqual(data, expected)

    def test_bilingual_adb_edits_and_rollback(self):
        def commands(suffix):
            page = ROOT / "docs/guides" / f"redmi-note-7-blur{suffix}.md"
            return re.findall(
                r"^adb .+$", page.read_text(encoding="utf-8"), re.MULTILINE
            )

        lines = commands("")
        self.assertEqual(lines, commands(".vi"))
        writes = [line for line in lines if " put " in line]
        prefix = 'adb shell "settings --user 0 put system deviceLevelList '
        self.assertEqual(
            writes, [prefix + value + '"' for value in ("v:1,c:2,g:2", "v:1,c:2,g:1")]
        )
        read = 'adb shell "settings --user 0 get system deviceLevelList"'
        self.assertLess(lines.index(read), lines.index(writes[0]))
        for line in writes:
            self.assertEqual(lines[lines.index(line) + 1], read)
        self.assertNotRegex("\n".join(lines), r"\b(delete|reset|reboot|su|setprop)\b")


if __name__ == "__main__":
    unittest.main()
