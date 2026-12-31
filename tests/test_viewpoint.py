"""Offline regression cases for the Keyguard resource comparison."""

import hashlib
import io
import unittest
import zipfile

from tools import viewpoint as vp


class ViewpointTests(unittest.TestCase):
    def test_fraction_units(self):
        self.assertEqual(vp.percentage(0x008CCC20), "109.99755859375%")
        self.assertEqual(vp.percentage(0x008CCC21), "109.99755859375%p")
        self.assertEqual(vp.percentage(0x00999920), "119.9981689453125%")
        self.assertEqual(vp.percentage(0x79999A30), "95.00000476837158203125%")
        self.assertEqual(vp.percentage(0x40000030), "50%")
        self.assertEqual(vp.percentage(0x00000100), "100%")

    def test_signed_mantissa_and_invalid_unit(self):
        self.assertEqual(vp.percentage(0xFFFFC010), "-50%")
        with self.assertRaises(ValueError):
            vp.percentage(0x008CCC22)

    def test_member_hash_and_scope(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"res/anim/{vp.SUBTLE}.xml", b"fixture")
            z.writestr("res/anim/other.xml", b"other")
            z.writestr("res/anim-land/lock_screen_exit.xml", b"landscape")
        hashes, attrs = vp.scan(data)
        self.assertEqual(hashes, {vp.SUBTLE: hashlib.sha256(b"fixture").hexdigest()})
        self.assertEqual(attrs, {})

    def test_reject_spes_xml_in_fleur_set(self):
        matrix = {r["build"]: r for r in vp.read("resources")}
        lookup = {r["id"]: r["sha256"] for r in vp.read("members")}
        hashes = {k: lookup[v] for k, v in matrix[vp.FLEUR].items() if k != "build" and v}
        vp.compare(vp.FLEUR, hashes, {})
        hashes[vp.SUBTLE] = lookup[matrix[vp.SPES][vp.SUBTLE]]
        with self.assertRaisesRegex(ValueError, vp.SUBTLE):
            vp.compare(vp.FLEUR, hashes, {})

    def test_snapshot(self):
        vp.verify_viewpoint()
