"""Read the ROM's onUpdate constants from a copy of the pinned APK. No phone writes."""
import hashlib, io, struct, sys, zipfile
if len(sys.argv)!=2:
    sys.exit("python3 read-stock.py MiuiSystemUI.apk   (or - for stdin)")
with (sys.stdin.buffer if sys.argv[1]=='-' else open(sys.argv[1],"rb")) as stream:
    data=stream.read(60417846)
if hashlib.sha256(data).hexdigest()!="7c5f1c8fc3ccff61e21b2845b7950d3e7f581cc869ec73528bd3337743a44437":
    sys.exit("SHA-256 SystemUI không khớp tapas Global 208.")
with zipfile.ZipFile(io.BytesIO(data)) as apk:
    with apk.open("classes2.dex") as dex:
        dex.seek(0x16dd94+16+2*0x27)
        code=dex.read(62)
op,delta,mul,op2,start,add=struct.unpack_from("<HfHHfH",code)
if (op,mul,op2,add)!=(0x14,0x05c8,0x14,0x05c6) or code[-6:]!=bytes.fromhex('6e53bb045015') or start+delta!=1:
    sys.exit("Không nhận diện được mã scale.")
print("stock  %.3f%% -> 100%%  |  s = %.12g + %.12g * p"%(start*100,start,delta))
print("MiuiSystemUI.apk / classes2.dex / onUpdate @ 0x16dd94   |   pivot 50% / 50%")
