"""Inspect symbols and direct branches in the four reference ARM64 libraries. See docs/methods.md."""

import struct, re, sys, bisect, os
from elftools.elf.elffile import ELFFile
from capstone import *
libs = {'D': 'libapp', 'R': 'libapp_launcher', 'W': 'libnative_widget_sdk', 'B': 'libresources_frb'}

def load(key):
    global nm, fn, base, dat, addr, sz, sec, nb, subs
    fn = libs[key]
    e = ELFFile(open('nat/' + fn + '.so', 'rb'))
    sec = e.get_section_by_name('.text')
    base = sec['sh_addr']
    dat = sec.data()
    nm = {}
    sz = {}
    subs = {}
    for ext in ['.dyn', '.nm']:
        for ln in open(fn + ext):
            m = re.match('^([0-9a-f]+) ([0-9a-f]+) [tTwW] (.+)', ln)
            if m:
                va = int(m[1], 16)
                nm[va] = m[3]
                sz[va] = int(m[2], 16)
    addr = sorted(nm)

def caller(a):
    i = bisect.bisect_right(addr, a) - 1
    if i < 0:
        return '-'
    st = addr[i]
    if a >= st + sz[st]:
        return 'gap_' + hex(st + sz[st])
    return hex(st)

def scan(k):
    load(k)
    print(k, len(addr), hex(base), len(dat), flush=True)
    with open(k + '.tsv', 'w') as out:
        for i, (x,) in enumerate(struct.iter_unpack('<I', dat)):
            if x & 2080374784 != 335544320:
                continue
            a = base + 4 * i
            t = a + ((x & 67108863 ^ 33554432) - 33554432) * 4
            if t not in nm:
                continue
            p = caller(a)
            if p == hex(t):
                continue
            print(k, p, nm.get(int(p, 16), '') if p.startswith('0x') else '', hex(a), 'BL' if x >> 31 else 'B', hex(t), nm[t], sep='\t', file=out)

def show(a, maxlen=0, brief=False):
    st = a
    if type(a) == str:
        if a[0] == '+':
            st = int(a[1:], 16)
        else:
            for ad in addr:
                if re.search(a, nm[ad], re.I):
                    show(ad, maxlen, brief)
            return
    print(hex(st), nm.get(st, ''), sz.get(st, 0))
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    pos = st - base
    for x in md.disasm(dat[pos:pos + (maxlen or sz.get(st, 256))], st):
        m = x.mnemonic
        o = x.op_str
        if m in ('b', 'bl') and o.startswith('#0x'):
            dst = int(o[1:], 16)
            o += ' ' + nm.get(dst, '')
        if brief and (m not in ('b', 'bl', 'cmp', 'cmn', 'fcmp', 'tbz', 'tbnz', 'cbz', 'cbnz', 'cset', 'csel', 'mov', 'fmov', 'and', 'orr', 'eor', 'tst', 'lsr', 'lsl', 'asr', 'ret', 'str', 'stur') and (not m.startswith('b.')) or (m == 'bl' and ('Allocate' in o or 'StackOverflow' in o)) or (m == 'mov' and '#' not in o)):
            continue
        print(f'{x.address:x} {m} {o}'[:167])
if __name__ == '__main__':
    if len(sys.argv) == 1:
        for k in libs:
            scan(k)
    else:
        load(sys.argv[1])
        show(sys.argv[2], int(sys.argv[3], 0) if len(sys.argv) > 3 else 0, len(sys.argv) > 4)
