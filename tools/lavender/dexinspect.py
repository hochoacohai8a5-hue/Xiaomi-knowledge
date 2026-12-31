"""Narrow DEX disassembly and call-site search for a ROM file (androguard 4.1.3)."""

import argparse
import gc
import hashlib
import os
import re
import zipfile

from loguru import logger

logger.remove()
from androguard.core.apk import APK
from androguard.core.dex import DEX

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("--methods", default=".")
ap.add_argument("--classes", default=".")
ap.add_argument("--lines", default="")
ap.add_argument("--strings", default="")
ap.add_argument("--summary", action="store_true")
ap.add_argument("--manifest", action="store_true")
args = ap.parse_args()


def scan(filename, raw):
    print("DEX", filename, hashlib.sha256(raw).hexdigest())
    dex = DEX(raw)
    if args.strings:
        for s in dex.get_strings():
            if re.search(args.strings, s, re.IGNORECASE):
                print(s)
        return
    rx = re.compile(args.classes, re.IGNORECASE)
    mx = re.compile(args.methods, re.IGNORECASE)
    lx = re.compile(args.lines, re.IGNORECASE)
    for cl in dex.get_classes():
        if not rx.search(cl.get_name()):
            continue
        for m in cl.get_methods():
            if not mx.search(m.get_name()):
                continue
            code = m.get_code()
            if not code:
                continue
            header = f"{cl.get_name()}->{m.get_name()}{m.get_descriptor()} [code=0x{m.get_code_off():x}, regs={code.get_registers_size()}, args={code.get_ins_size()}]"
            if args.summary and not args.lines:
                print(header)
                continue
            body = []
            match = False
            for idx, inst in m.get_instructions_idx():
                line = f"{idx // 2:04x}  {inst.get_name()} {inst.get_output()}"
                if lx.search(line):
                    match = True
                elif args.summary:
                    continue
                body.append(line)
            if match:
                print("\n" + header + "\n" + "\n".join(body))


p = args.file
with open(p, "rb") as stream:
    print(
        "FILE", os.path.basename(p), hashlib.file_digest(stream, "sha256").hexdigest()
    )
if args.manifest:
    a = APK(p)
    print(
        a.get_package(),
        a.get_androidversion_name(),
        a.get_androidversion_code(),
        a.get_target_sdk_version(),
    )
elif zipfile.is_zipfile(p):
    with zipfile.ZipFile(p) as z:
        for n in z.namelist():
            if re.fullmatch(r"classes\d*\.dex", n):
                scan(n, z.read(n))
                gc.collect()
else:
    with open(p, "rb") as stream:
        scan(p, stream.read())
