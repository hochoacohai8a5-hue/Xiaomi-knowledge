"""Local ADB controller for the tapas experiment. No shell=True or automatic profile changes."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
HOME = "com.miui.home"
BASE = "/product/priv-app/MiuiHome/MiuiHome.apk"
MOD = "dev.xk.tapaskitchen"
OLD = {"dev.xk.tapasmotion", "dev.xk.tapasmotion.donor"}
CLI = "/data/adb/modules/zygisk_vector/cli"
ROM = "OS2.0.208.0.VMTMIXM"
PROFILES = {"fly": 11727, "native": 11727, "icon": 11770, "pace": 11770}
HASHES = {
    11727: "f834c5ad3970c453ad0fd29a64bc00e1ece46e751d6b93641baed271db072223",
    11770: "f588d408d7941d204114653715832d46f5f19d9d942dd49df8ecfa831a8a119b",
}
VERSIONS = {11727: "RELEASE-5.39.40.11727-12151939", 11770: "RELEASE-5.39.40.11770-11031659"}


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def validate_backup(path):
    # Validate selected members without unpacking or following archive links.
    with tarfile.open(path, "r:") as archive:
        db = prefs = 0
        for item in archive:
            require(re.fullmatch(r"user(?:_de)?/0/com\.miui\.home/(databases|shared_prefs)(/.*)?",
                                 item.name) and ".." not in Path(item.name).parts and
                    (item.isfile() or item.isdir()), "Unexpected archive entry")
            if not item.isfile():
                continue
            if re.fullmatch(r"user_de/0/com\.miui\.home/databases/launcher[^/]*\.db", item.name):
                require(archive.extractfile(item).read(16) == b"SQLite format 3\0", "Bad SQLite header")
                db += 1
            if "/shared_prefs/" in item.name and item.name.endswith(".xml") and item.size:
                prefs += 1
        require(db and prefs, "Missing DE launcher database or preferences")


def table(output, header):
    if output == "No records found.":
        return []
    lines = output.splitlines()
    require(len(lines) >= 3 and lines[0].split() == header.split() and
            re.fullmatch(r"[- ]+", lines[1]), "Unrecognized Vector output. Check CLI version.")
    rows = [line.split() for line in lines[2:]]
    require(all(len(row) == len(header.split()) for row in rows), "Malformed Vector row")
    return rows


def run(*args, timeout=40, data=None):
    r = subprocess.run(args, input=data, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout or "Command failed").strip()[-450:])
    return r.stdout.strip()


class Phone:
    def __init__(self):
        # Pin every subsequent command to the same transport.
        serial = run("adb", "get-serialno")
        require(serial and serial != "unknown" and len(serial.split()) == 1, "Select one ADB device")
        self.serial = serial
        require(self.adb("get-state") == "device", "Unauthorized or offline")
        require(self.sh("getprop ro.product.device") == "tapas" and
                self.sh("getprop ro.build.version.incremental") == ROM and
                self.sh("getprop ro.build.version.sdk") == "35" and
                self.sh("am get-current-user") == "0", "Need tapas Global 208 / API 35 / user 0")

    def adb(self, *args, **kwargs):
        return run("adb", "-s", self.serial, *args, **kwargs)

    def sh(self, command):
        return self.adb("shell", "-T", command)

    def root(self, command):
        return self.sh("su -M -c " + shlex.quote(command))

    def vec(self, command):
        return self.root(CLI + " " + command)

    def modules(self):
        rows = table(self.vec("modules ls"), "PACKAGE UID STATUS")
        require(all(uid.isdigit() and state in ("enabled", "disabled")
                    for _, uid, state in rows), "Unknown Vector module status")
        return {pkg: state for pkg, _, state in rows}

    def scope(self):
        rows = table(self.vec("scope ls " + MOD), "APP_PACKAGE USER_ID")
        require(rows in ([], [[HOME, "0"]]), "Unexpected scope. Review it in Vector first.")
        return bool(rows)

    def apk(self, package):
        path = self.sh("pm path --user 0 " + package)
        require(re.fullmatch(r"package:/[A-Za-z0-9_./~=+-]+\.apk", path), "Missing or split APK")
        path = path.removeprefix("package:")
        return path, self.sh("sha256sum " + shlex.quote(path)).split()[0]

    def active(self):
        path, sha = self.apk(HOME)
        code = next((k for k, v in HASHES.items() if v == sha), None)
        require(code is not None, "Unknown active MiuiHome hash " + sha)
        require((code == 11727 and path == BASE) or
                (code == 11770 and path.startswith("/data/app/") and path.endswith("/base.apk")),
                "Unexpected installation path")
        version = self.sh("dumpsys package " + HOME)
        names = re.findall(r"(?m)^\s*versionName=(\S+)", version)
        codes = re.findall(r"(?m)^\s*versionCode=(\d+)", version)
        require(names[:1] == [VERSIONS[code]] and codes[:1] == ["5394" + str(code)],
                "Missing version or package mismatch")
        require(self.sh("sha256sum " + BASE).split()[0] == HASHES[11727], "Unexpected factory APK")
        print("MiuiHome", code, "factory" if code == 11727 else "update", sha)
        return code

    def eligible(self):
        mem = re.search(r"(?m)^MemTotal:\s+(\d+) kB", self.sh("cat /proc/meminfo"))
        require(mem and 3 * 1024**2 < int(mem[1]) <= 4 * 1024**2, "Unexpected RAM class")
        name = self.sh("cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN "
                       "-c android.intent.category.HOME")
        require(name.splitlines()[-1].startswith(HOME + "/"), "MiuiHome must be the current HOME")
        state = self.modules()
        require(not any(state.get(pkg) == "enabled" for pkg in OLD), "Disable old TapasMotion first")
        return state

    def pid(self):
        raw = self.sh("pidof com.miui.home || true")
        require(not raw or raw.isdigit(), "Expected one Home PID")
        return raw

    def restart(self):
        old = self.pid()
        self.root("am force-stop --user 0 com.miui.home")
        self.start()
        return old

    def start(self):
        self.sh("am start --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME -p " + HOME)

    def logs(self, pid):
        require(pid.isdigit(), "No Home process")
        return self.adb("logcat", "-d", "-b", "main", "-v", "threadtime",
                        "--pid=" + pid, "TapasKitchen:I", "*:S")

    def ready(self, old, code, profile):
        marker = f"READY target={code} sha=match profile={profile} "
        for _ in range(15):
            time.sleep(1)
            pid = self.pid()
            if not pid or pid == old:
                continue
            log = self.logs(pid)
            if "SKIP " in log:
                print(log[-800:])
                break
            if any(marker in line and "multi=false" in line for line in log.splitlines()):
                time.sleep(2)
                require(self.pid() == pid, "Home PID changed after READY")
                print("Home PID", pid, log[-1200:])
                return
        raise RuntimeError("No matching READY from a new PID")

    def off(self):
        # Must also work with no Home process or after an unexpected Launcher update.
        state = self.modules().get(MOD)
        require(state is not None, "Kitchen not listed. Inspect Vector manually.")
        if state == "enabled":
            self.vec("modules disable " + MOD)
        require(self.modules().get(MOD) == "disabled", "Disable not confirmed")
        old = self.restart()
        for _ in range(10):
            time.sleep(1)
            pid = self.pid()
            if pid and old != pid:
                require("READY target=" not in self.logs(pid), "Still hooked. Check Vector cache.")
                print("Kitchen disabled. Home PID", pid, "Launcher APK unchanged.")
                return
        raise RuntimeError("Disabled in Vector but Home restart not confirmed")

    def install(self, apk):
        result = self.adb("install", "-r", str(apk.resolve()), timeout=150)
        require("Success" in result.splitlines(), "Install failed " + result[-350:])

    def apply(self, profile):
        code = self.active()
        require(PROFILES[profile] == code, "Profile does not match active MiuiHome")
        apk = HERE / "out" / f"kitchen-{code}-{profile}.apk"
        sha = digest(apk)
        require(Path(str(apk) + ".sha256").read_text().strip() == sha + "  " + apk.name,
                "Rebuild the local module")
        state = self.eligible()
        if state.get(MOD) == "enabled":
            self.scope()
            self.off()
        self.install(apk)
        require(self.apk(MOD)[1] == sha, "Installed module digest mismatch")
        for _ in range(10):
            time.sleep(1)
            if MOD in self.modules():
                break
        else:
            raise RuntimeError("Vector has not indexed the module")
        try:
            self.vec("modules enable " + MOD)
            if not self.scope():
                self.vec("scope add " + MOD + " com.miui.home/0")
            require(self.scope() and self.modules().get(MOD) == "enabled", "Vector setup failed")
            self.ready(self.restart(), code, profile)
        except (Exception, KeyboardInterrupt):
            print("Activation interrupted. Attempting off. Verify again if ADB was lost.", file=sys.stderr)
            self.off()
            raise


    def backup(self, code):
        private = Path.home() / ".local" / "share" / "tapas-kitchen" / "backups"
        private.mkdir(mode=0o700, parents=True, exist_ok=True)
        dest = Path(tempfile.mkdtemp(prefix=f"{code}-", dir=private)) / "home.tar"
        tmp = self.root("mktemp -d /data/local/tmp/xk.XXXXXXXX")
        require(re.fullmatch(r"/data/local/tmp/xk\.[A-Za-z0-9]{8}", tmp), "Unexpected temp path")
        try:
            script = """
umask 077
cd /data || exit 1
set --
for d in user_de/0/com.miui.home/databases user_de/0/com.miui.home/shared_prefs \
         user/0/com.miui.home/databases user/0/com.miui.home/shared_prefs
do
    if [ -d "$d" ]; then set -- "$@" "$d"; fi
done
[ -d user_de/0/com.miui.home/databases ] || exit 1
/system/bin/tar -cf "$T/home.tar" "$@" &&
chown 2000:2000 "$T/home.tar" "$T"
"""
            self.adb("shell", "-T", f"su -M -c 'T={tmp} /system/bin/sh'", data=script, timeout=90)
            sha = self.sh("sha256sum " + tmp + "/home.tar").split()[0]
            self.adb("pull", tmp + "/home.tar", str(dest), timeout=120)
            require(digest(dest) == sha, "Backup transfer failed")
            validate_backup(dest)
            print("Archive checked (live copy, no restore guarantee)", dest)
        finally:
            self.root(f"rm -f {tmp}/home.tar && rmdir {tmp}")

    def change_home(self, donor=None):
        expected = 11727 if donor is not None else 11770
        require(self.active() == expected, "Wrong starting Launcher")
        if donor is not None:
            require(digest(donor) == HASHES[11770], "Wrong donor APK")
        require(re.search(r"(?im)^\s*uninstall-system-updates\s+\[<?PACKAGE>?\]",
                          self.sh("pm help")), "No confirmed package-specific rollback")
        require(re.findall(r"UserInfo\{(\d+):", self.sh("pm list users")) == ["0"],
                "Package change requires a single-user test device")
        require(self.eligible().get(MOD) != "enabled", "Run off before changing Home")
        self.backup(expected)
        require(self.active() == expected, "Launcher changed during backup")
        if donor is not None:
            require(digest(donor) == HASHES[11770], "Donor changed")
            self.install(donor)
        else:
            print(self.root("pm uninstall-system-updates com.miui.home"))
        self.start()
        time.sleep(2)
        require(self.active() == (11770 if donor is not None else 11727), "Verify Launcher manually")
        require(self.pid(), "Home did not start")
        print("Check Home, gestures, Recents and layout before proceeding.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("check", "status", "off"):
        sub.add_parser(name)
    sub.add_parser("apply").add_argument("profile", choices=PROFILES)
    update = sub.add_parser("update")
    update.add_argument("apk", type=Path)
    for choice in (update, sub.add_parser("rollback")):
        choice.add_argument("--accept-layout-risk", action="store_true", required=True)
    args = parser.parse_args()
    phone = Phone()
    if args.action == "check":
        phone.active()
        print("Home PID", phone.pid() or "absent")
        print("Read only. Root, Vector and runtime eligibility have not been checked.")
    elif args.action == "status":
        state = phone.modules()
        for name in sorted(OLD | {MOD}):
            print(name, state.get(name, "not listed"))
        if MOD in state and state[MOD] == "enabled":
            print("Home user 0 only", phone.scope())
        pid = phone.pid()
        if pid:
            print("PID", pid, phone.logs(pid)[-2400:])
    elif args.action == "off":
        phone.off()
    elif args.action == "apply":
        phone.apply(args.profile)
    elif args.action == "update":
        phone.change_home(args.apk)
    elif args.action == "rollback":
        phone.change_home()


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (RuntimeError, OSError, IndexError, AttributeError, tarfile.TarError,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        sys.exit(f"STOP {error}. Inspect active APK, module status and Home before retrying.")
