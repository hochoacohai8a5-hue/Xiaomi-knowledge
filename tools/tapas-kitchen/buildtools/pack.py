import sys,zipfile,struct
from pathlib import Path
dst=Path(sys.argv[1])
with zipfile.ZipFile(dst/'res.apk') as zin,zipfile.ZipFile(dst/'unsigned.apk','w') as out:
    entries=[(n,zin.read(n)) for n in zin.namelist()]+[('classes.dex',(dst/'classes.dex').read_bytes())]
    assert len(set(n for n,b in entries))==len(entries)
    for n,data in entries:
        z=zipfile.ZipInfo(n,date_time=(2027,1,1,0,0,0))
        z.compress_type=zipfile.ZIP_STORED
        shift=(-(out.fp.tell()+30+len(n.encode())))%4
        if shift:z.extra=struct.pack('<HH',0xd935,shift+2)+struct.pack('<H',4)+bytes(shift)
        out.writestr(z,data)
