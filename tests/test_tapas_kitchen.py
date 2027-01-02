"""Offline tests only. Never use a real adb process or a user's phone."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
from io import BytesIO, StringIO
from pathlib import Path
import re
import subprocess
import tarfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
K = ROOT / "tools/tapas-kitchen"
spec = importlib.util.spec_from_file_location("kitchen", K / "phone.py")
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)


class Kitchen(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.phone = object.__new__(k.Phone)
        self.phone.serial = "mock"
        self.enterContext(patch.object(k, "run", side_effect=AssertionError("No real ADB")))
        self.enterContext(patch.object(k.time, "sleep"))
        self.enterContext(redirect_stdout(StringIO()))
        self.enterContext(redirect_stderr(StringIO()))
        self.enterContext(patch.object(k, "HERE", self.work))
        (self.work / "out").mkdir()

    def test_vectors(self):
        self.assertEqual(k.table("No records found.", "APP_PACKAGE USER_ID"), [])
        self.assertEqual(k.table("PACKAGE  UID  STATUS\n--------\nxyz  123  enabled",
                                 "PACKAGE UID STATUS"), [["xyz", "123", "enabled"]])
        for bad in ("", "Error", "PACKAGE UID STATUS\n---\nx"):
            with self.assertRaises(RuntimeError):
                k.table(bad, "PACKAGE UID STATUS")
        self.phone.vec = Mock(return_value="APP_PACKAGE  USER_ID\n----\ncom.miui.home  0")
        self.assertTrue(self.phone.scope())
        for extra in ("\nandroid 0", "\ncom.miui.home 10"):
            self.phone.vec.return_value += extra
            with self.assertRaises(RuntimeError):
                self.phone.scope()

    def test_device_guard(self):
        with patch.object(k, "run", side_effect=["selected", "device", "degas"]) as run:
            with self.assertRaises(RuntimeError):
                k.Phone()
            self.assertEqual(run.call_args.args, ("adb", "-s", "selected", "shell", "-T",
                                                    "getprop ro.product.device"))

    def test_original_and_update(self):
        for code in (11727, 11770):
            path = k.BASE if code == 11727 else "/data/app/mock/home/base.apk"
            self.phone.sh = Mock(side_effect=["package:" + path, k.HASHES[code] + "  " + path,
                f"versionCode=5394{code} minSdk=35\n    versionName={k.VERSIONS[code]}",
                k.HASHES[11727] + "  " + k.BASE])
            self.assertEqual(self.phone.active(), code)
        self.phone.sh = Mock(return_value="package:/base.apk\npackage:/split.apk")
        with self.assertRaises(RuntimeError):
            self.phone.active()

    def test_profiles_and_wrong_inputs(self):
        self.assertEqual(k.PROFILES, {"fly":11727, "native":11727, "icon":11770, "pace":11770})
        for name in ("parallel", "multi", "pair", "trial"):
            self.assertNotEqual(subprocess.run(["bash", str(K/"build.sh"), name],
                                               capture_output=True).returncode, 0)
        self.phone.active = Mock(return_value=11727)
        self.phone.install = Mock()
        with self.assertRaises(RuntimeError):
            self.phone.apply("pace")
        f = self.work/"out/kitchen-11727-native.apk"
        f.write_bytes(b"damaged")
        Path(str(f)+".sha256").write_text("000")
        with self.assertRaises(RuntimeError):
            self.phone.apply("native")
        self.phone.install.assert_not_called()

    def test_legacy_conflict(self):
        self.phone.sh = Mock(side_effect=["MemTotal: 3735552 kB", "com.miui.home/.launcher.Launcher"])
        self.phone.modules = Mock(return_value={"dev.xk.tapasmotion":"enabled"})
        with self.assertRaisesRegex(RuntimeError, "old TapasMotion"):
            self.phone.eligible()

    def setup_apply(self, profile, ready):
        code = k.PROFILES[profile]
        f = self.work / "out" / f"kitchen-{code}-{profile}.apk"
        f.write_bytes(b"fixture")
        Path(str(f)+".sha256").write_text(k.digest(f)+"  "+f.name)
        p = self.phone
        p.active = Mock(return_value=code)
        p.eligible = Mock(return_value={})
        p.install = Mock()
        p.apk = Mock(return_value=("/data/app/fixture.apk", k.digest(f)))
        p.modules = Mock(return_value={k.MOD:"enabled"})
        p.vec = Mock()
        p.scope = Mock(side_effect=[False, True])
        p.restart = Mock(return_value="101")
        p.pid = Mock(return_value="102")
        p.logs = Mock(return_value=ready)
        p.off = Mock()
        return p

    def test_apply_profiles(self):
        for name, code in k.PROFILES.items():
            p = self.setup_apply(name, f"READY target={code} sha=match profile={name} multi=false")
            p.apply(name)
            p.vec.assert_any_call(f"scope add {k.MOD} com.miui.home/0")
            p.logs.assert_called_once_with("102")
            p.off.assert_not_called()

    def test_wrong_profile_skip_stale_pid(self):
        for msg, pid in (("SKIP raw=2", "102"),
                         ("READY target=11770 sha=match profile=pace multi=false", "102"),
                         ("READY target=11770 sha=match profile=icon multi=false", "101")):
            p = self.setup_apply("icon", msg)
            p.pid.return_value = pid
            with self.assertRaises(RuntimeError):
                p.apply("icon")
            p.off.assert_called_once()

    def test_scope_failed(self):
        p = self.setup_apply("icon", "")
        p.scope.side_effect = [False, False]
        with self.assertRaises(RuntimeError):
            p.apply("icon")
        p.restart.assert_not_called()
        p.off.assert_called_once()

    def test_disable_without_working_home(self):
        p = self.phone
        p.modules = Mock(side_effect=[{k.MOD:"enabled"}, {k.MOD:"disabled"}])
        p.vec = Mock()
        p.restart = Mock(return_value="")
        p.pid = Mock(return_value="103")
        p.logs = Mock(return_value="")
        p.off()
        p.vec.assert_called_once_with(f"modules disable {k.MOD}")

    def test_archive(self):
        path = self.work / "home.tar"
        for name, success in (("launcher.db", True), ("other.db", False),
                              ("../../bad", False), ("launcher2.db", False)):
            with tarfile.open(path, "w") as tf:
                for n, b in (("user_de/0/com.miui.home/databases/" + name,
                              b"SQLite format 3\0" if name != "launcher2.db" else b"broken"),
                             ("user/0/com.miui.home/shared_prefs/main.xml", b"<map/>")):
                    info = tarfile.TarInfo(n)
                    info.size = len(b)
                    tf.addfile(info, BytesIO(b))
            if success:
                k.validate_backup(path)
            else:
                with self.assertRaises(RuntimeError):
                    k.validate_backup(path)
        path.write_bytes(b"not a tar stream")
        with self.assertRaises(tarfile.TarError):
            k.validate_backup(path)

    def test_donor_blocked_before_install(self):
        p = self.phone
        p.active = Mock(return_value=11727)
        p.install = Mock()
        p.eligible = Mock(return_value={})
        p.backup = Mock(side_effect=RuntimeError("invalid archive"))
        f = self.work / "donor.apk"
        f.write_bytes(b"fixture")
        with self.assertRaisesRegex(RuntimeError, "Wrong donor"):
            p.change_home(f)
        with patch.dict(k.HASHES, {11770:k.digest(f)}):
            for help_text, users in (("uninstall-system-updates", "UserInfo{0:Owner}"),
                                     ("uninstall-system-updates [<PACKAGE>]", "UserInfo{0:x} UserInfo{10:y}"),
                                     ("uninstall-system-updates [<PACKAGE>]", "UserInfo{0:x}")):
                p.sh = Mock(side_effect=[help_text, users])
                with self.assertRaises(RuntimeError):
                    p.change_home(f)
        p.backup.assert_called_once_with(11727)
        p.install.assert_not_called()

    def test_update_rollback(self):
        for update in (True, False):
            src, dst = (11727,11770) if update else (11770,11727)
            p = self.phone
            p.active = Mock(side_effect=[src,src,dst])
            p.sh = Mock(side_effect=["uninstall-system-updates [<PACKAGE>]", "UserInfo{0:x}"])
            p.eligible = Mock(return_value={})
            p.backup, p.start, p.pid, p.root, p.install = [Mock() for _ in range(5)]
            f = self.work / "donor.apk"
            f.write_bytes(b"fixture")
            with patch.dict(k.HASHES, {11770:k.digest(f)}):
                p.change_home(f if update else None)
            p.backup.assert_called_once_with(src)
            if update:
                p.install.assert_called_once_with(f)
                p.root.assert_not_called()
            else:
                p.root.assert_called_once_with("pm uninstall-system-updates com.miui.home")
                p.install.assert_not_called()

    def test_policy_alignment(self):
        for code in (11727, 11770):
            folder = K / f"src/{code}"
            policy = (folder / "Policy.java").read_text()
            for s in (k.HASHES[code], k.VERSIONS[code], k.ROM, f"5394{code}"):
                self.assertIn(s, policy)
            for name in ("ParallelLab", "cancelSurfaceAnimOnly", "ENABLE_MUTI_WINDOWELEMENT",
                         "cancelAnim", "PairLimit", "registerReceiver"):
                self.assertNotIn(name, (folder / "Motion.java").read_text())
        self.assertEqual((K/"assets/xposed_init").read_text().strip(), k.MOD+".Entry")

    def test_bilingual_commands(self):
        blocks = [re.findall(r"```bash\n(.*?)\n```", (K / file).read_text(), re.S)
                  for file in ("README.md", "README.vi.md")]
        self.assertGreaterEqual(len(blocks[0]), 20)
        self.assertEqual(*blocks)
        for block in blocks[0]:
            self.assertNotIn("set -e", block)
            self.assertNotIn("pm clear", block)
            subprocess.run(["bash", "-n"], input=block, text=True, check=True)
