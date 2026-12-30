"""Boundaries between package identity, metadata and a confirmed reader."""

import tempfile
import unittest
from pathlib import Path

from tools.verify_ads import FEATURE, match, rows, verify_ads, verify_file


class AdsTests(unittest.TestCase):
    def setUp(self):
        self.ref = dict(rom="test", partition="product", path="/a.apk", status="read",
                        file_sha256="file", dex_set_sha256="dex", central_sha256="zip",
                        dex_crc_list_sha256="crc", literal_candidates=FEATURE)

    def test_recorded_study(self):
        verify_ads()

    def test_metadata_does_not_count_as_a_read(self):
        f = dict(self.ref, status="directory", file_sha256="", dex_set_sha256="")
        self.assertEqual(match(f, self.ref), "directory")
        self.assertEqual(match(dict(f, central_sha256="other"), self.ref), "crc")
        self.assertEqual(match(dict(f, central_sha256="other", dex_crc_list_sha256=""), self.ref),
                         "metadata")
        self.assertEqual(match(dict(f, status="unread", central_sha256=""), self.ref), "unread")
        self.assertEqual(match(None, self.ref), "unmatched")

    def test_same_dex_and_empty_dex_differ(self):
        f = dict(self.ref, file_sha256="other")
        self.assertEqual(match(f, self.ref), "dex")
        self.assertEqual(match(dict(f, dex_set_sha256=""), dict(self.ref, dex_set_sha256="")), "key")

    def test_search_key_is_insufficient(self):
        with self.assertRaises(ValueError):
            match(dict(self.ref, literal_candidates="ro.com.miui.rsa.search|tier3"), self.ref)

    def test_both_sides_of_provider_call(self):
        callers = {r["package"] for r in rows("calls.tsv")
                   if "check_rec_list_feature" in r["literal_or_call"]
                   and "is_support_rec_list" in r["literal_or_call"]}
        self.assertEqual(callers, {"com.xiaomi.mipicks", "com.miui.securitycenter"})

    def test_unknown_apk_even_with_matching_name(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "AppFinder.apk"
            file.write_bytes(FEATURE.encode())
            with self.assertRaisesRegex(ValueError, "no matching reader"):
                verify_file(file)


if __name__ == "__main__":
    unittest.main()
