"""Check local firmware extracts against the Software Tier Gates snapshot."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from verify_tiers import BITS, require, rows


def check_skia(path, calls):
    # These 21 sites have an ADRP/ADD pair followed by a direct call through the PLT.
    from capstone import CS_ARCH_ARM64, Cs
    from elftools.elf.elffile import ELFFile

    with path.open("rb") as fp:
        elf = ELFFile(fp)
        text = elf.get_section_by_name(".text")
        code = text.data()
        ro = elf.get_section_by_name(".rodata")
        strings = ro.data()
        plt = elf.get_section_by_name(".plt")
        rels = elf.get_section_by_name(".rela.plt")
        syms = elf.get_section_by_name(".dynsym")
        stride = (plt["sh_size"] - 32) // rels.num_relocations()
        require(stride in (16, 24), stride)
        dis = Cs(CS_ARCH_ARM64, 0)
        dis.detail = True
        for row in calls:
            first, last = int(row["arg_va"], 16) - 4, int(row["call_va"], 16)
            i = first - text["sh_addr"]
            ins = list(dis.disasm(code[i : i + last - first + 4], first))
            a, b, call = ins[0], ins[1], ins[-1]
            require(
                (a.mnemonic, b.mnemonic, call.mnemonic) == ("adrp", "add", "bl")
                and call.address == last,
                row,
            )
            pos = a.operands[1].imm + b.operands[2].imm - ro["sh_addr"]
            require(pos >= 0 and strings.startswith(row["property"].encode() + b"\0", pos), row)
            idx, rem = divmod(call.operands[0].imm - plt["sh_addr"] - 32, stride)
            require(rem == 0 and 0 <= idx < rels.num_relocations(), row)
            target = syms.get_symbol(rels.get_relocation(idx)["r_info_sym"]).name
            require(target == row["api"], row)


def check_services(path, markers, os4):
    with ZipFile(path) as z:
        dex = b"".join(z.read(n) for n in z.namelist() if n.endswith(".dex"))
    for field, key in [
        ("wm_enable", b"background_blur_enable"),
        ("wm_compute", b"computeBlurConfiguration"),
        ("wm_default", b"setDefaultBlurConfigIfNeeded"),
    ]:
        require((key + b"\0" in dex) == (markers[field] == "1"), (path, field))
    if os4:
        maps = re.findall(rb'\{\s*"passwindow_blur_filter"[^\0]+', dex)
        require(len(maps) == 1, ("embedded map", path))
        entries = json.loads(maps[0])["passwindow_blur_filter"]["package_name"]
        expected = {r["package"]: {k for k in BITS if r[k] == "1"} for r in rows("packages.tsv")}
        require(
            {k: set(v) for k, v in entries.items()} == expected, ("package material types", path)
        )


def main():
    markers = {r["build"]: r for r in rows("markers.tsv")}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of <build>/files/ directories")
    parser.add_argument(
        "--build", choices=sorted(markers), action="append", help="Restrict to these builds"
    )
    args = parser.parse_args()
    props = rows("properties.tsv")
    sites = rows("skia.tsv")
    count = 0
    for r in rows("files.tsv"):
        build, name = r["build"], r["path"]
        if args.build and build not in args.build:
            continue
        path = args.root / build / "files" / name
        with path.open("rb") as fp:
            require(
                hashlib.file_digest(fp, "sha256").hexdigest() == r["sha256"]
                and path.stat().st_size == int(r["bytes"]),
                ("file identity", path),
            )
        m = markers[build]
        if name.endswith(".prop"):
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            for p in props:
                if p["build"] == build and p["path"] == name:
                    require(lines[int(p["line"]) - 1] == p["property"] + "=" + p["value"], p)
        if path.name == "libsurfaceflinger.so":
            data = path.read_bytes()
            require(
                (b"persist.sys.background_blur_supported\0" in data)
                == (m["sf_support_literal"] == "1"),
                m,
            )
            require((b"initAdvancedTextureProps" in data) == (m["sf_init_symbol_name"] == "1"), m)
            locations = [s for s in sites if s["build"] == build]
            if locations:
                check_skia(path, locations)
        if path.name == "miui-services.jar":
            check_services(path, m, build.startswith("OS4."))
        count += 1
    print(
        f"Checked {count} local files including recorded property lines, markers, Skia sites and embedded maps where sampled"
    )


if __name__ == "__main__":
    main()
