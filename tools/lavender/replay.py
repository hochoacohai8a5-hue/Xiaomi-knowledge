"""Limited Dalvik branch replay for the specific Redmi Note 7 sample.
The real DeviceLevelUtils methods run with Python stand-ins for framework calls.
This does not emulate Android, the renderer, class loaders, or failure paths.
Run on the matching extracted files only. Tested with androguard 4.1.3.
"""

import hashlib
import operator
import re
import struct
import sys
import zipfile
from pathlib import Path

from loguru import logger

logger.remove()
from androguard.core.axml import ARSCParser
from androguard.core.dex import DEX

D = "Lcom/miui/performance/DeviceLevelUtils;"


def file(root, name, digest):
    found = list(root.glob(name))
    assert len(found) == 1, found
    b = found[0].read_bytes()
    assert hashlib.sha256(b).hexdigest() == digest, name
    return found[0]


def load(rom):
    jar = file(
        rom,
        "*_MiuiBooster.jar",
        "707b1e8ba851285aa4041644cd317eb28aec216647ba93054f57a0ee49831caf",
    )
    res = file(
        rom,
        "*_framework-ext-res.apk",
        "e1f4f35c3cbb40f27f3267318d67d99619482ba7ab0233f5ede97f45e33ffbb5",
    )
    vendor = file(
        rom,
        "vendor-build.prop",
        "d3da812d2feb5e39a63067460842edfa7607b17b20c9b1cdce7db6bcdd59561f",
    )
    system = file(
        rom,
        "*_build.prop",
        "3c017953832f9ed667d460dcb8f22fd3b6628b120b13e9ffd319f9bbe4323b14",
    )
    props = dict(
        line.split("=", 1)
        for p in [system, vendor]
        for line in p.read_text().splitlines()
        if "=" in line and not line.startswith("#")
    )
    arsc = ARSCParser(zipfile.ZipFile(res).read("resources.arsc"))
    arsc._analyse()
    code = {}
    addcode(
        code,
        DEX(zipfile.ZipFile(jar).read("classes.dex")),
        lambda c: c.startswith(D[:-1]),
    )
    return props, arsc, code


def addcode(code, dex, test):
    for c in dex.get_classes():
        if not test(c.get_name()):
            continue
        for m in c.get_methods():
            b = m.get_code()
            if not b:
                continue
            key = c.get_name() + "->" + m.get_name() + m.get_descriptor()
            ins = {
                idx // 2: (
                    op.get_name(),
                    [a[-1] for a in op.get_operands()],
                    op.get_length() // 2,
                )
                for idx, op in m.get_instructions_idx()
            }
            code[key] = (b.get_registers_size(), b.get_ins_size(), ins)


class Replay:
    def __init__(self, data, setting, ram):
        self.props, self.arsc, self.code = data
        self.ram, self.setting = ram, setting
        self.stat = {}
        self.writes = []
        self.trace = []
        self.call(D + "-><clinit>()V")
        self.util = {}
        self.call(D + "-><init>(Landroid/content/Context;)V", self.util, "context")

    def query(self, ver=1, kind=None):
        if kind is None:
            return self.call(D + "->getDeviceLevel(I)I", self.util, ver)
        return self.call(D + "->getDeviceLevel(I I)I", self.util, ver, kind)

    def call(self, key, *args):
        owner, method = key.split("->")
        fn = method.split("(")[0]
        if owner == D and fn == "obtainRam":
            return self.ram
        if key in self.code:
            return self.run(key, args)
        if owner == "Landroid/util/Log;":
            return 0
        if owner == "Landroid/os/SystemProperties;":
            value = self.props.get(args[0], args[1])
            return int(value) if fn == "getInt" else value
        if fn == "getContentResolver":
            return "resolver"
        if fn == "getResources":
            return "res"
        if fn == "getIdentifier":
            _, name, typ, pkg = args
            return self.arsc.get_res_id_by_key(pkg, typ, name) or 0
        if fn == "getStringArray":
            [(_cfg, entry)] = self.arsc.get_res_configs(args[1])
            return [
                self.arsc.stringpool_main.getString(v.data) for _, v in entry.item.items
            ]
        if owner == "Landroid/provider/Settings$System;":
            assert args[1] == "deviceLevelList"
            if fn == "getString":
                return self.setting
            if fn == "putString":
                self.setting = args[2]
                self.writes.append(args[2])
                return 1
        if fn == "<init>" and owner in (
            "Ljava/lang/StringBuilder;",
            "Ljava/lang/Object;",
            "Ljava/util/HashMap;",
        ):
            return
        if fn == "append":
            args[0].append(str(args[1]))
            return args[0]
        if fn == "toString":
            return "".join(args[0])
        if fn == "matches":
            return int(bool(re.fullmatch(args[0], args[1])))
        if fn == "split":
            return args[0].split(args[1])
        if fn == "asList":
            return args[0]
        if fn == "contains" or fn == "containsKey":
            return int(args[1] in args[0])
        if fn == "get":
            return args[0][args[1]]
        if fn == "size":
            return len(args[0])
        if fn == "isEmpty":
            return int(not args[0])
        if fn == "put":
            args[0][args[1]] = args[2]
            return
        if fn in ("valueOf", "parseInt"):
            return int(args[0])
        raise NotImplementedError((key, args))

    def run(self, key, args):
        regs, count, ins = self.code[key]
        assert len(args) == count, (key, args)
        r = [None] * (regs - count) + list(args)
        pc = 0
        result = None
        cond = {
            "eq": operator.eq,
            "ne": operator.ne,
            "gt": operator.gt,
            "lt": operator.lt,
            "le": operator.le,
            "ge": operator.ge,
        }
        for step in range(5000):
            op, p, length = ins[pc]
            nxt = pc + length
            if op.startswith("return"):
                return None if op == "return-void" else r[p[0]]
            elif op.startswith("if-"):
                cmp = op[3:].rstrip("z")
                a, b = r[p[0]], 0 if op.endswith("z") else r[p[1]]
                if a is None:
                    a = 0
                if cond[cmp](a, b):
                    nxt = pc + p[-1]
            elif op.startswith("goto"):
                nxt = pc + p[0]
            elif op.startswith("move-result"):
                r[p[0]] = result
            elif op.startswith("move"):
                r[p[0]] = r[p[1]]
            elif op == "const-wide/high16":
                r[p[0]] = struct.unpack("<d", struct.pack("<q", p[1]))[0]
            elif op == "const/high16":
                r[p[0]] = struct.unpack("<f", struct.pack("<i", p[1]))[0]
            elif op == "new-array":
                r[p[0]] = [None] * r[p[1]]
            elif op == "aput-object":
                r[p[1]][r[p[2]]] = r[p[0]]
            elif op == "float-to-double":
                r[p[0]] = r[p[1]]
            elif op in ("cmpl-float", "cmpl-double"):
                r[p[0]] = (r[p[1]] > r[p[2]]) - (r[p[1]] < r[p[2]])
            elif op == "mul-float/2addr":
                r[p[0]] *= r[p[1]]
            elif op == "float-to-int":
                r[p[0]] = int(r[p[1]])
            elif op == "shl-int/lit8":
                r[p[0]] = (r[p[1]] << p[2]) & 0xFFFFFFFF
            elif op == "add-int/2addr":
                r[p[0]] = (r[p[0]] + r[p[1]]) & 0xFFFFFFFF
            elif op == "or-int/lit8":
                r[p[0]] = r[p[1]] | p[2]
            elif op == "and-int/lit8":
                r[p[0]] = r[p[1]] & p[2]
            elif op.startswith("const"):
                r[p[0]] = p[1]
            elif op.startswith("invoke-"):
                result = self.call(p[-1], *(r[i] for i in p[:-1]))
            elif op.startswith("sget"):
                r[p[0]] = self.stat[p[1]]
            elif op.startswith("sput"):
                self.stat[p[1]] = r[p[0]]
            elif op.startswith("iput"):
                r[p[1]][p[2]] = r[p[0]]
            elif op.startswith("iget"):
                r[p[0]] = r[p[1]][p[2]]
            elif op == "new-instance":
                r[p[0]] = [] if p[1] == "Ljava/lang/StringBuilder;" else {}
            elif op == "add-int/lit8":
                r[p[0]] = r[p[1]] + p[2]
            elif op in ("check-cast", "nop"):
                pass
            else:
                raise NotImplementedError((key, pc, op, p))
            pc = nxt
        raise RuntimeError("Branch limit")


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    print(
        "ram_GiB_prior_to_tiering",
        "input",
        "stored",
        "writes",
        "ram",
        "cpu",
        "gpu",
        "overall",
        sep="\t",
    )
    for ram in [3, 4, 6]:
        for raw in [None, "v1;c3;g3"] + [
            f"v:1,c:{c},g:{g}" for c in range(1, 4) for g in range(1, 4)
        ]:
            t = Replay(data, raw, ram)
            a, c, g = [t.query(kind=k) for k in (1, 2, 3)]
            overall = t.query()
            assert overall == min(a, c, g)
            if raw in (None, "v1;c3;g3"):
                assert t.writes == ["v:1,c:2,g:1"]
            else:
                assert t.setting == raw and not t.writes
            print(ram, raw, t.setting, len(t.writes), a, c, g, overall, sep="\t")
