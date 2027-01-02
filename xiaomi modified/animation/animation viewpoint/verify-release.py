"""Check the distributed APK/ZIP pair, the kit contents and an optional local rebuild."""
import argparse
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
NAME = "XKViewpoint-tapas208-v0.2.0"
APK = NAME + ".apk"


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def verify(folder, local):
    files = {}
    for line in (ROOT / "RELEASE.sha256").read_text().splitlines():
        digest, filename = line.split()
        data = (folder / filename).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, "Digest mismatch: " + filename)
        print("SHA-256 OK", filename)
        files[filename] = data
    with zipfile.ZipFile(folder / (NAME + ".zip")) as kit:
        require(kit.testzip() is None, "Kit CRC failure")
        entries = kit.namelist()
        require(len(set(entries)) == len(entries), "Duplicate kit entries")
        require(kit.read(NAME + "/" + APK) == files[APK], "APK in kit differs")
        for name in entries:
            require(name.startswith(NAME + "/"), "Unexpected path")
            path = name[len(NAME) + 1:]
            if path in (APK, "README.vi.md", "SHA256SUMS"):
                continue
            require(path.startswith("source/") or path in ("vp.sh", "read-stock.py"), name)
            require(".." not in Path(path).parts and not Path(path).is_absolute(), name)
            require(kit.read(name) == (ROOT / path).read_bytes(), "Source mismatch: " + path)
        print("Kit contents match the released APK and repository source.")
    if local:
        with zipfile.ZipFile(local) as rebuilt, zipfile.ZipFile(folder / APK) as public:
            names = public.namelist()
            require(names == rebuilt.namelist() and len(set(names)) == len(names), "APK entries differ")
            for name in names:
                require(public.read(name) == rebuilt.read(name), "Different payload: " + name)
                print("Payload OK", name)
        print("Uncompressed entries match. The local signing identity is independent.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("downloads", type=Path, help="Directory holding both release files")
    parser.add_argument("--local-apk", type=Path, help="Optional locally signed APK")
    options = parser.parse_args()
    verify(options.downloads, options.local_apk)
