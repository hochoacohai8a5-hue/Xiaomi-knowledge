"""Replay initAdvancedTextureProps on matching local ARM64 libraries. No phone I/O."""

import argparse
import hashlib
import io
import json
import re
import struct
import subprocess
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN, Cs
from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import (
    UC_ARM64_REG_LR,
    UC_ARM64_REG_PC,
    UC_ARM64_REG_SP,
    UC_ARM64_REG_W0,
    UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,
)
from verify_tiers import DATA, GRID, PRODUCT, SF, read_cases, require, rows


def compact(d):
    return {k.removeprefix("persist.sys."): v for k, v in d.items()}


def baseprops(prop):
    return dict(
        line.split("=", 1)
        for line in prop.decode("utf-8").splitlines()
        if line.startswith("persist.sys.")
        and re.match(
            r"persist\.sys\.(computility|background_blur|advanced_visual|bionic_material)",
            line,
        )
    )


def simulate(v, b, prop):
    el = ELFFile(io.BytesIO(b))
    ds = el.get_section_by_name(".dynsym")
    syms = list(ds.iter_symbols())
    initial = baseprops(prop)
    out = {
        "build": v,
        "lib_sha": hashlib.sha256(b).hexdigest(),
        "initial": compact(initial),
    }
    func = next((a for a in syms if "initAdvancedTextureProps" in a.name and a["st_size"]), None)
    require(func is not None, ("missing dynamic function", v))
    addr = func["st_value"]
    sz = func["st_size"]
    out.update(addr=hex(addr), size=sz)
    plt = el.get_section_by_name(".plt")
    rell = el.get_section_by_name(".rela.plt")
    step = (plt["sh_size"] - 32) // rell.num_relocations()
    require(step in (16, 24), ("unexpected PLT stride", step))
    # Check every emulated API address against its import relocation.
    ps = {}
    tgts = {addr}
    for i, x in enumerate(rell.iter_relocations()):
        sym = syms[x["r_info_sym"]].name
        pc = plt["sh_addr"] + 32 + i * step
        if sym == func.name:
            tgts.add(pc)
        if sym in ("property_get_int32", "property_get_bool", "property_set"):
            c = plt.data()[32 + i * step : 32 + (i + 1) * step]
            ins = list(Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN).disasm(c, pc))
            a = next(z for z in ins if z.mnemonic == "adrp")
            l = next(z for z in ins if z.mnemonic == "ldr")
            got = (
                int(a.op_str.split("#")[-1], 0) + int(l.op_str.split("#")[-1].strip("]"), 0)
                if "#" in l.op_str
                else int(a.op_str.split("#")[-1], 0)
            )
            require(got == x["r_offset"], (got, x["r_offset"]))
            ps[pc] = sym
    sec = el.get_section_by_name(".text")
    buf = sec.data()
    off = sec["sh_addr"]
    out["callers"] = []
    for i, (u,) in enumerate(struct.iter_unpack("<I", buf)):
        if u >> 26 not in (37, 5):
            continue
        ip = off + 4 * i
        target = ip + 4 * ((u & 0x1FFFFFF) - (u & 0x2000000))
        if target not in tgts:
            continue
        parents = [s for s in syms if s["st_value"] <= ip < s["st_value"] + s["st_size"]]
        out["callers"].append(
            [
                hex(ip),
                [subprocess.check_output(["c++filt", p.name], text=True).strip() for p in parents],
            ]
        )
    em = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    end = 0x4000000
    em.mem_map(0, 0x2000000)
    em.mem_map(end - 0x10000, 0x11000)
    for seg in el.iter_segments():
        if seg["p_type"] == "PT_LOAD":
            em.mem_write(seg["p_vaddr"], seg.data())
    em.reg_write(UC_ARM64_REG_SP, end - 0x1000)
    cache = {}

    def st(p):
        if p not in cache:
            cache[p] = bytes(em.mem_read(p, 94)).split(b"\0")[0].decode()
        return cache[p]

    def hook(e, pc, size, _):
        require(pc in ps, ("unexpected import", hex(pc)))
        fn = ps[pc]
        key = st(e.reg_read(UC_ARM64_REG_X0))
        val = e.reg_read(UC_ARM64_REG_X1)
        if fn == "property_set":
            require(key not in writes, ("duplicate write", key))
            writes[key] = props[key] = st(val)
            r = 0
        else:
            default = val & 0xFFFFFFFF
            if default >= 0x80000000:
                default -= 1 << 32
            reads[key] = default
            r = props.get(key, default)
            if fn == "property_get_bool":
                r = int(str(r).lower() in ["1", "true"])
        e.reg_write(UC_ARM64_REG_W0, int(r) & 0xFFFFFFFF)
        e.reg_write(UC_ARM64_REG_PC, e.reg_read(UC_ARM64_REG_LR))

    # Do not let the emulated routine call any actual Android services.
    em.hook_add(
        UC_HOOK_CODE,
        hook,
        begin=plt["sh_addr"],
        end=plt["sh_addr"] + plt["sh_size"] - 1,
    )

    snapshot = em.context_save()

    def run(d):
        em.context_restore(snapshot)
        # Start with a fresh property store for each independent case.
        props.clear()
        props.update(d)
        writes.clear()
        reads.clear()
        em.reg_write(UC_ARM64_REG_LR, end)
        em.emu_start(addr, end, count=160)
        require(em.reg_read(UC_ARM64_REG_PC) == end, ("unexpected exit", v))
        return compact(writes)

    props = {}
    writes = {}
    reads = {}
    out["writes"] = run(initial)
    out["reads"] = compact(reads)
    results = {}
    for cpu, gpu, lvl, overlay in GRID:
        results[cpu, gpu, lvl, overlay] = run(
            {
                "persist.sys.computility.cpulevel": cpu,
                "persist.sys.computility.gpulevel": gpu,
                "persist.sys.computilityV2.devicelevel": lvl,
                "persist.sys.background_blur_supported_overlay": overlay,
            }
        )
    return out, results


def main():
    records = {
        r["build"]: r for r in json.loads((DATA / "native.json").read_text(encoding="utf-8"))
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of <build>/files/ directories")
    parser.add_argument(
        "--build",
        choices=sorted(records),
        action="append",
        help="Select one or more builds. Defaults to all seven.",
    )
    args = parser.parse_args()
    hashes = {(r["build"], r["path"]): r["sha256"] for r in rows("files.tsv")}
    traces = read_cases()
    for build in args.build or sorted(records):
        inputs = {}
        for path in (PRODUCT, SF):
            raw = (args.root / build / "files" / path).read_bytes()
            require(
                hashlib.sha256(raw).hexdigest() == hashes[build, path],
                ("SHA-256 mismatch", build, path),
            )
            inputs[path] = raw
        info, results = simulate(build, inputs[SF], inputs[PRODUCT])
        require(info == records[build], ("metadata or product run differs", build, info))
        require(results.keys() == traces[build].keys(), ("case coverage", build))
        for key, writes in results.items():
            require(writes == traces[build][key], ("trace differs", build, key, writes))
        print(f"{build} matched {len(results)} cases and product run {info['writes']}")


if __name__ == "__main__":
    main()
