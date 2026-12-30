"""Boundary cases and cross-release comparisons for the Software Tier Gates study."""

import json
import re
import unittest

from tools.verify_tiers import (
    DATA,
    OUTPUTS,
    filter_materials,
    product_inputs,
    read_cases,
    rows,
    surface_writes,
)


class SurfacePolicyTests(unittest.TestCase):
    def test_no_write_keeps_old_state(self):
        old = {"advanced_visual_release": "6", "background_blur_supported": "true"}
        writes = surface_writes(4, 4, 4, 2, False)
        self.assertEqual(writes, {})
        self.assertEqual(old | writes, old)

    def test_minimum_and_equality(self):
        for cpu, gpu in [(6, 5), (5, 6), (6, -1), (7, 7)]:
            self.assertEqual(surface_writes(4, cpu, gpu, 2, False), {})
        for cpu, gpu in [(6, 7), (7, 6)]:
            self.assertEqual(set(surface_writes(4, cpu, gpu, 2, False)), set(OUTPUTS))
        self.assertEqual(
            [len(surface_writes(4, 4, 4, d, False)) for d in (2, 3, 4, 5)], [0, 3, 4, 0]
        )

    def test_v1_wins_when_d_is_three(self):
        self.assertNotIn(OUTPUTS[3], surface_writes(4, 5, 5, 3, False))
        self.assertEqual(surface_writes(4, 6, 6, 3, False)[OUTPUTS[3]], "true")

    def test_overlay_changes_across_versions(self):
        self.assertEqual(
            surface_writes(3, 5, 5, 4, True),
            {"background_blur_supported": "false", "advanced_visual_release": "0"},
        )
        self.assertEqual(
            surface_writes(3, 6, 6, 4, True),
            {
                "background_blur_supported": "true",
                "advanced_visual_release": "4",
                "background_blur_status_default": "false",
            },
        )
        self.assertEqual(surface_writes(4, 6, 6, 4, True), {})
        with self.assertRaises(ValueError):
            surface_writes(2, 6, 6, 4, False)

    def test_17_android_17(self):
        data = read_cases()
        key = (4, 4, 3, 0)
        self.assertEqual(data["OS3.0.337.0.XPCMIXM"][key], {})
        self.assertEqual(data["OS4.0.6.0.XPCMIXM"][key][OUTPUTS[1]], "6")

    def test_material_masks(self):
        pkg = {r["package"]: int(r["fallback_mask"], 16) for r in rows("packages.tsv")}
        self.assertEqual(pkg["com.android.systemui"] ^ pkg["miui.systemui.plugin"], 0x08)
        self.assertEqual(pkg["com.miui.gallery"], 0x17)
        self.assertEqual(filter_materials(0x1F, supported=True, bionic=False, gradient=False), 0x13)
        records = json.loads((DATA / "native.json").read_text())
        expected = {"OS4.0.2.0.XNEMIXM": 0, "OS4.0.2.0.XNNEUXM": 0x1B, "OS4.0.6.0.XPCMIXM": 0x1F}
        for r in records:
            if r["build"] not in expected:
                continue
            state = r["initial"] | r["writes"]
            result = filter_materials(
                pkg["com.miui.home"],
                supported=state.get(OUTPUTS[0]) == "true",
                bionic=state.get(OUTPUTS[2]) == "true",
                gradient=state.get(OUTPUTS[3]) == "true",
            )
            self.assertEqual(result, expected[r["build"]])

    def test_explorer_snapshot(self):
        page = (DATA.parents[1] / "reports/en/Software-Tier-Gates.html").read_text(encoding="utf-8")
        data = json.loads(
            re.search(r'<script type="application/json" id="traces">(.*?)</script>', page)[1]
        )
        cases = read_cases()
        native = json.loads((DATA / "native.json").read_text())
        self.assertEqual(set(data["builds"]), set(cases))
        self.assertEqual(data["outputs"], list(OUTPUTS))
        for row in native:
            v = row["build"]
            info = data["builds"][v]
            self.assertEqual(info["inputs"], list(product_inputs(row["initial"])))
            self.assertEqual(info["initial"], [row["initial"].get(k) for k in OUTPUTS])
            self.assertEqual(len(info["cells"]), len(cases[v]))
            for k, exp in cases[v].items():
                idx = info["cells"][",".join(map(str, k))]
                self.assertEqual(data["states"][idx], [exp.get(name) for name in OUTPUTS])


if __name__ == "__main__":
    unittest.main()
