"""Usage: python inspect_service_roms.py <directory containing extracted mi_ext and product> [...]
Each directory is named after its build or lives under <build>/files.
Provide one directory for each ROM. No network or phone access.
"""

import csv
import hashlib
import io
import re
import sys
import zipfile
from pathlib import Path

from elftools.elf.elffile import ELFFile

if __package__:
    from .check_apks import verify_dex
    from .verify_services import rows
else:
    from check_apks import verify_dex
    from verify_services import rows


def digest(b):
    return hashlib.sha256(b).hexdigest()


def snapshot(b):
    # Limited to the stock Dart snapshot layout in the three hashes in firmware.tsv.
    e = ELFFile(io.BytesIO(b))
    x = e.get_section_by_name(".dynsym").get_symbol_by_name("_kDartIsolateSnapshotData")[0][
        "st_value"
    ]
    end = x + int.from_bytes(b[x + 4 : x + 12], "little") + 4

    def number(p, ref=False):
        a = i = 0
        while True:
            c = b[p]
            p += 1
            a = (a * 128 + (c & 127)) if ref else (a + ((c & 127) << i))
            if c & 128:
                return a, p
            i += 7
            assert i < 63

    def encode(n):
        a = [128 + (n & 127)]
        while n >= 128:
            n >>= 7
            a.append(n & 127)
        return bytes(a[::-1])

    q = b.index(0, x + 48) + 1
    base, q = number(q)
    for _ in range(6):
        count, q = number(q)
    assert 120000 < count < 130000
    start = q
    signature = b""
    for _ in range(7):
        n, t = number(q)
        signature += re.escape(b[q:t]) + b".{" + str(n // 2 * (1 + (n & 1))).encode() + b"}"
        q = t
    p = re.search(signature, b[x:end], re.DOTALL).start() + x
    byid = {}
    q = start
    for i in range(base + 1, base + count + 1):
        n, t = number(p)
        expect, q = number(q)
        assert n == expect
        p = t + n // 2 * (1 + (n & 1))
        if not n & 1:
            byid[i] = b[t:p].decode("latin1")
    ids = {s: i for i, s in byid.items()}
    props = ["ro.com.miui.rsa", "ro.com.miui.rsa.search", "ro.miui.customized.region"]
    key = b"".join(b"\x11" + encode(ids[s]) for s in props)
    loc = b.index(key, p, end)
    assert b.find(key, loc + 1, end) < 0
    ptr = loc + len(key)
    refs = []
    for _ in range(6):
        assert b[ptr] == 0x11
        r, ptr = number(ptr + 1, True)
        refs.append(r)
    assert refs == list(range(refs[0], refs[0] - 6, -1))
    for s in [
        'initialize: rsa="',
        '", rsa40="',
        '", region="',
        '", device="',
        '", switch_personal_assistant_value="',
        '", isL12OTA=',
        ", canSwitch=",
        ", onlyGoogle=",
    ]:
        assert b[ptr] == 0x11
        r, ptr = number(ptr + 1, True)
        assert byid[r] == s
    # Six adjacent constant arrays. The serialized array order is reversed relative
    # to the six pool entries. Record each block separately for inspection.
    arrays = [
        ("tier1",),
        ("mx_telcel", "lm_cr"),
        ("tier3",),
        ("tier1_5", "tier2"),
        ("tier1", "tier2"),
        ("diting", "plato"),
    ]
    seq = b"".join(encode(len(g)) + encode(1) + b"".join(encode(ids[k]) for k in g) for g in arrays)
    loc2 = b.index(seq, p, end)
    assert b.find(seq, loc2 + 1, end) < 0
    label = "Swipe right on the Home screen to open Google Discover"
    assert label in ids and "Google Discover" in ids and "App vault" in ids
    return [hex(loc), hex(loc2), hex(b.index(label.encode(), x, end))]


def inspect(root):
    ext = root / "mi_ext"
    prop = (ext / "etc/build.prop").read_bytes()
    lines = prop.decode().splitlines()
    index = lines.index("ro.miui.customized_clientid=2") + 1
    (rc,) = (ext / "etc/init").glob("init.miui.google_revenue_share_v4_tier*.rc")
    directives = [
        s.strip()
        for s in rc.read_text().splitlines()
        if s.strip() and not s.strip().startswith("#")
    ]
    assert directives[0] == "on property:ro.miui.customized_clientid=2"
    settings = dict(s.split()[1:] for s in directives[1:] if s.startswith("setprop "))
    vault = (
        ext / "product/priv-app/MIUIGlobalMinusScreenWidget/MIUIGlobalMinusScreenWidget.apk"
    ).read_bytes()
    calls = rows("app-vault-calls")
    with zipfile.ZipFile(io.BytesIO(vault)) as apk:
        for dex in sorted({row["dex"] for row in calls}):
            verify_dex(apk.read(dex), [row for row in calls if row["dex"] == dex])
    home = (root / "product/priv-app/MiuiHome/MiuiHome.apk").read_bytes()
    with zipfile.ZipFile(io.BytesIO(home)) as apk:
        rust = apk.read("lib/arm64-v8a/libapp_launcher.so")
        dart = apk.read("lib/arm64-v8a/libapp.so")
    return [
        root.parent.name if root.name == "files" else root.name,
        index,
        digest(prop),
        rc.name,
        digest(rc.read_bytes()),
        settings["ro.com.miui.rsa.search"],
        settings["ro.com.miui.rsa.feature"],
        settings["ro.com.google.clientidbase.ms"],
        settings["ro.com.google.clientidbase.pg"],
        digest(vault),
        digest(home),
        digest(rust),
        digest(dart),
    ] + snapshot(dart)


if __name__ == "__main__":
    if len(sys.argv) < 2 or not __debug__:
        raise SystemExit(__doc__ + "Run without -O to enable checks.")
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(
        [
            "build",
            "clientid_line",
            "mi_ext_build_prop_sha256",
            "init_file",
            "init_sha256",
            "search",
            "feature",
            "ms",
            "pg",
            "vault_sha256",
            "home_sha256",
            "rust_sha256",
            "dart_sha256",
            "dart_property_pool_file_offset",
            "dart_arrays_file_offset",
            "dart_english_label_file_offset",
        ]
    )
    for root in map(Path, sys.argv[1:]):
        writer.writerow(inspect(root))
