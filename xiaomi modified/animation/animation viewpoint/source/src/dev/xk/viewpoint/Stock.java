package dev.xk.viewpoint;

import java.io.DataInputStream;
import java.io.IOException;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/** Reader for the SHA-256 pinned tapas Global 208 SystemUI. Called once outside the UI thread. */
public final class Stock {
    private Stock() {}
    private static final int CODE_ITEM = 0x16dd94;
    private static final int SCALE = CODE_ITEM + 16 + 2 * 0x27;
    private static final int CALL = CODE_ITEM + 16 + 2 * 0x43;

    public static final class Range {
        public final float start, delta;
        Range(float start, float delta) { this.start=start; this.delta=delta; }
    }
    private static volatile Range range;
    public static Range current() { return range; }
    static void install(String verifiedApk) throws IOException {
        range = read(verifiedApk);
    }
    // Guarded by the outer APK digest in Tapas208, then by opcode/register checks here.
    public static Range read(String path) throws IOException {
        try (ZipFile zip = new ZipFile(path)) {
            ZipEntry entry=zip.getEntry("classes2.dex");
            if (entry==null || entry.getSize()<CALL+6) throw new IOException("Missing DEX");
            try (DataInputStream in=new DataInputStream(zip.getInputStream(entry))) {
                if (in.readInt()!=0x6465780a || in.skipBytes(SCALE-4)!=SCALE-4)
                    throw new IOException("DEX header/length");
                byte[] b=new byte[CALL-SCALE+6];
                in.readFully(b);
                return decode(b);
            }
        }
    }
    private static int u16(byte[] b,int i) { return (b[i]&255)|((b[i+1]&255)<<8); }
    private static float f32(byte[] b,int i) {
        return Float.intBitsToFloat(u16(b,i) | (u16(b,i+2)<<16));
    }
    static Range decode(byte[] b) throws IOException {
        int c=CALL-SCALE;
        // const v0,delta; mul-float/2addr v5,v0; const v0,start; add-float/2addr v5,v0
        // invoke-virtual {v0,v5,v5,v1,v3}, Matrix.setScale(FFFF)V
        if (b.length!=c+6 || u16(b,0)!=0x14 || u16(b,6)!=0x05c8 || u16(b,8)!=0x14
                || u16(b,14)!=0x05c6 || u16(b,c)!=0x536e || u16(b,c+2)!=0x04bb
                || u16(b,c+4)!=0x1550) throw new IOException("Unexpected code");
        float start=f32(b,10), delta=f32(b,2);
        if (!(start>0f && start<1f && delta>0f && start+delta==1f && 1f-start==delta))
            throw new IOException("Invalid range");
        return new Range(start,delta);
    }
}
