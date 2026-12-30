"""Read or reversibly change the Xiaomi 14T's single legacy CPU/GPU entry."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

OLD = "v:1,c:2,g:2"
NEW = "v:1,c:3,g:3"
KEY = "deviceLevelList"
DEFAULT_BACKUP = Path(__file__).resolve().parents[1] / "work" / "degas-before.json"


def adb(*args):
    result = subprocess.run(
        ["adb", *args], capture_output=True, text=True, timeout=20, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "ADB failed")
    if result.stderr.strip() and args[0] == "-s":
        raise RuntimeError(result.stderr.strip())
    return result.stdout.rstrip("\r\n")


def save_or_check(path, expected, create):
    if create:
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with path.open("x", encoding="utf-8") as out:
                json.dump(expected, out, indent=2)
                out.write("\n")
                out.flush()
                os.fsync(out.fileno())
        except FileExistsError:
            pass
    if not path.is_file() or json.loads(path.read_text(encoding="utf-8")) != expected:
        raise ValueError("Missing or mismatched backup. Check the phone, user, build and backup path.")


def run(action, path):
    # Pin all subsequent requests to the same transport and numeric Android user.
    serial = adb("get-serialno")
    if not serial or serial == "unknown" or any(ch.isspace() for ch in serial):
        raise ValueError("Connect one authorized device or select it with ANDROID_SERIAL.")

    def shell(*args):
        return adb("-s", serial, "shell", *args)

    if shell("getprop", "ro.product.device") != "degas":
        raise ValueError("This procedure is for Xiaomi 14T (degas) only.")
    user = shell("am", "get-current-user")
    build = shell("getprop", "ro.build.version.incremental")
    if not re.fullmatch(r"[0-9]+", user) or not re.fullmatch(r"[A-Za-z0-9._+-]+", build):
        raise ValueError("Could not identify the Android user or firmware build.")

    def get():
        return shell("settings", "--user", user, "get", "system", KEY)

    value = get()
    print(f"degas  {build}  user {user}  System.{KEY} = {value!r}")
    if action == "status":
        return
    if action not in {"apply", "restore", "verify"}:
        raise ValueError("Unknown action.")
    if value not in {OLD, NEW}:
        raise ValueError("Unexpected, absent or multi-entry value. No write attempted.")
    if action == "apply" and value == NEW:
        print("Already at 3/3. No backup or write needed.")
        return

    record = {
        "device": "degas",
        "transport_sha256": hashlib.sha256(serial.encode()).hexdigest(),
        "build": build,
        "user": user,
        "namespace": "system",
        "key": KEY,
        "original": OLD,
    }
    save_or_check(path, record, create=action == "apply")
    if action == "verify":
        if value != NEW:
            raise ValueError("3/3 is not stored for this user. No change made.")
        print("3/3 is stored. Check the UI separately.")
        return

    target = NEW if action == "apply" else OLD
    if value == target:
        print("Original value already present. No change made.")
        return
    print(f"Backup verified at {path}")
    if shell("am", "get-current-user") != user or get() != value:
        raise ValueError("User or setting changed during the check. No write attempted.")
    # Never interpolate a user-supplied string or file contents into a device command.
    response = shell("settings", "--user", user, "put", "system", KEY, target)
    actual = get()
    if response or actual != target:
        raise RuntimeError(f"Unexpected write result {response!r}, read back {actual!r}. Check status.")
    print(f"Read back {actual}. Save your work, restart manually and check again.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["status", "apply", "verify", "restore"],
                        nargs="?", default="status")
    parser.add_argument("--backup", type=Path, default=DEFAULT_BACKUP)
    args = parser.parse_args()
    try:
        run(args.action, args.backup)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"Stopped. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
