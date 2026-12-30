"""Exercise the original ARM64 can_switch_minus_screen or is_use_google_minus_screen function from stock MiuiHome.
Usage: python replay_discover.py [MiuiHome.apk or libapp_launcher.so ...] > switch.tsv
Add --routing before the paths for the provider selection run.
Requires pyelftools and unicorn. Inputs are restricted to the two library hashes below.
"""

import csv
import hashlib
import io
import itertools
import struct
import sys
import zipfile
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import UC_ARM64_REG_LR as LR
from unicorn.arm64_const import UC_ARM64_REG_PC as PC
from unicorn.arm64_const import UC_ARM64_REG_SP as SP
from unicorn.arm64_const import UC_ARM64_REG_X0 as X0
from unicorn.arm64_const import UC_ARM64_REG_X1 as X1
from unicorn.arm64_const import UC_ARM64_REG_X2 as X2
from unicorn.arm64_const import UC_ARM64_REG_X3 as X3

# Function start, system property read, system setting read, lowercasing, deallocation
BUILDS = {
    "b8a877d7d0b96cc3f52cb6dce2e2c08b809cf6544f8d25e866c8e0e8c0d27f73": (
        0x709E0C,
        0xC1BD90,
        0xC1C124,
        0xA45584,
        0xB146D4,
    ),
    "d4dd03033422e97272fd7b28bbba87911cb6ad23a2af8172ce9f5d8460aed2ea": (
        0x709E74,
        0xC1BB90,
        0xC1BF24,
        0xA44D68,
        0xB13C8C,
    ),
}
END = 0x1300000


def run(blob, digest, writer):
    start, prop, setting, lower, drop = BUILDS[digest]
    elf = ELFFile(io.BytesIO(blob))
    m = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    m.mem_map(0, 0x1400000)
    for seg in elf.iter_segments():
        if seg["p_type"] == "PT_LOAD":
            assert seg["p_vaddr"] + seg["p_memsz"] < 0x1100000
            m.mem_write(seg["p_vaddr"], seg.data())
    for r in elf.get_section_by_name(".rela.dyn").iter_relocations():
        if r["r_info_type"] == 1027:  # R_AARCH64_RELATIVE, image base zero
            m.mem_write(r["r_offset"], struct.pack("<Q", r["r_addend"]))
    # Stand in for initialization of the global Android runtime used by the settings reader.
    ready = 0xFA0FB8 if start == 0x709E0C else 0xFA2338
    m.mem_write(ready, bytes(4))
    dyn = elf.get_section_by_name(".dynsym")
    base = elf.get_section_by_name(".plt")["sh_addr"] + 32
    plt = {
        dyn.get_symbol(r["r_info_sym"]).name: base + 16 * i
        for i, r in enumerate(elf.get_section_by_name(".rela.plt").iter_relocations())
    }

    def read(p, n):
        assert 0 <= n < 256
        return bytes(m.mem_read(p, n))

    def alloc(n):
        nonlocal heap
        p = heap
        heap += 16 + (n + 15) // 16 * 16
        assert heap < 0x1180000
        return p

    def result(addr, data):
        p = alloc(len(data))
        m.mem_write(p, data)
        m.mem_write(addr, struct.pack("<QQQ", len(data), p, len(data)))

    if start == 0x709E0C:
        select, fmt, get_build = 0x70A0F8, 0xA46D4C, 0xB624B0
    else:
        select, fmt, get_build = 0x70A438, 0xA46530, 0xB61D5C

    def ptr(p):
        return struct.unpack("<Q", read(p, 8))[0]

    def stub(mu, addr, size, _):
        a, b, c, d = map(mu.reg_read, (X0, X1, X2, X3))
        if addr == prop or addr == setting:
            key = (read(b, c) if addr == prop else read(c, d)).decode()
            assert (key == "switch_personal_assistant") == (addr == setting)
            trace.append(key)
            result(a, inputs[key].encode())
        elif addr == fmt:
            # The only formatting call here makes a product prefix with a trailing underscore.
            assert read(b, 4) == bytes.fromhex("c0015f00")
            slot = ptr(ptr(c))
            result(a, read(ptr(slot), ptr(slot + 8)) + b"_")
        elif addr == get_build:
            key = read(ptr(b + 8), ptr(b + 16)).decode()
            assert key == "ro.miui.build.region"
            trace.append(key)
            result(a, inputs[key].encode())
        elif addr in (plt["settings_system_put_string"], plt["miui_settings_system_put_bool"]):
            key = read(b, c).decode()
            value = (
                str(d)
                if addr == plt["miui_settings_system_put_bool"]
                else read(ptr(d), ptr(d + 8)).decode()
            )
            writes.append(key + "=" + value)
            mu.reg_write(X0, 1)  # Record only. There is no Android device attached.
        elif addr == lower:
            result(a, read(b, c).lower())  # ASCII codenames
        elif addr == plt["malloc"]:
            mu.reg_write(X0, alloc(a))
        elif addr == plt["memcmp"]:
            left, right = read(a, c), read(b, c)
            mu.reg_write(X0, (left > right) - (left < right))
        elif addr == plt["content_resolver_new"]:
            mu.reg_write(X0, 0x1150000)
        else:
            assert addr in (drop, plt["content_resolver_delete"])
        mu.reg_write(PC, mu.reg_read(LR))

    for pc in (
        fmt,
        get_build,
        plt["settings_system_put_string"],
        plt["miui_settings_system_put_bool"],
        prop,
        setting,
        lower,
        drop,
        plt["malloc"],
        plt["memcmp"],
        plt["content_resolver_new"],
        plt["content_resolver_delete"],
    ):
        m.hook_add(UC_HOOK_CODE, stub, begin=pc, end=pc)
    values = ("", "tier0", "tier1", "tier1_5", "tier2", "tier3")
    devices = ("tanzanite", "pudding", "degas", "diting", "plato")
    saved = ("", "personal_assistant_app_vault", "personal_assistant_google")
    if routing:
        grid = itertools.product(
            ("tier2", "tier3"),
            ("", "tier1", "tier2"),
            devices[:3],
            saved,
            ("", "mx_telcel", "lm_cr"),
        )
    else:
        grid = itertools.product(values, values, devices, saved, ("",))
    for search, legacy, device, choice, region in grid:
        inputs = {
            "ro.com.miui.rsa.search": search,
            "ro.com.miui.rsa": legacy,
            "ro.product.device": device,
            "switch_personal_assistant": choice,
        }
        inputs.update(
            {
                "ro.miui.customized.region": region,
                "ro.product.name": (
                    "miodm_tanzanite" if device == "tanzanite" else device + "_global"
                ),
                "ro.miui.build.region": "global",
            }
        )
        trace, writes, heap = [], [], 0x1100000
        m.reg_write(SP, 0x1200000)
        m.reg_write(LR, END)
        m.emu_start(select if routing else start, END, count=1800)
        assert m.reg_read(PC) == END and m.reg_read(SP) == 0x1200000
        actual = m.reg_read(X0) & 0xFFFFFFFF
        if routing:
            expected = (
                search == "tier3"
                or legacy == "tier1"
                or bool(region)
                or choice != "personal_assistant_app_vault"
            )
            assert actual == int(expected), (inputs, trace, actual, expected)
            assert "ro.com.miui.rsa.search" in trace
            writer.writerow(
                [
                    digest,
                    search,
                    legacy,
                    device,
                    choice,
                    region,
                    actual,
                    "|".join(writes),
                    "|".join(trace),
                ]
            )
            continue
        expected = (
            search in ("tier1", "tier2")
            or legacy in ("tier1_5", "tier2")
            or (device in ("diting", "plato") and bool(choice))
        )
        assert actual == int(expected), (inputs, trace, actual, expected)
        assert trace[:2] == ["ro.com.miui.rsa.search", "ro.com.miui.rsa"]
        writer.writerow([digest, search, legacy, device, choice, actual, "|".join(trace)])


if __name__ == "__main__":
    routing = "--routing" in sys.argv
    if routing:
        sys.argv.remove("--routing")
    if len(sys.argv) < 2 or not __debug__:
        raise SystemExit(__doc__ + "Run without -O to enable checks.")
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    extra = ["customized_region", "use_google", "intercepted_writes"] if routing else ["can_switch"]
    w.writerow(
        ["library_sha256", "search", "legacy_rsa", "device", "saved_choice"] + extra + ["keys_read"]
    )
    seen = set()
    for path in map(Path, sys.argv[1:]):
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as z:
                blob = z.read("lib/arm64-v8a/libapp_launcher.so")
        else:
            blob = path.read_bytes()
        digest = hashlib.sha256(blob).hexdigest()
        if digest not in BUILDS:
            raise SystemExit("Unsupported library " + digest)
        if digest not in seen:
            run(blob, digest, w)
            seen.add(digest)
