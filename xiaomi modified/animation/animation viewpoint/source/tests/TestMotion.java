package dev.xk.viewpoint;
import android.graphics.Matrix;
import android.util.Log;
import java.io.IOException;
import java.nio.*;
import java.util.zip.*;
import java.nio.file.*;
public final class TestMotion {
    static int checks;
    static void yes(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
    static void near(float x,float y){yes(Math.abs(x-y)<.000003f);}
    static Matrix begin(){return new ViewpointMatrix(new Matrix(),Profile.snapshot());}
    static byte[] code(float start) {
        ByteBuffer b=ByteBuffer.allocate(62).order(ByteOrder.LITTLE_ENDIAN);
        b.putShort((short)20).putFloat(1-start).putShort((short)0x5c8).putShort((short)20)
         .putFloat(start).putShort((short)0x5c6);
        b.position(56);b.putShort((short)0x536e).putShort((short)0x4bb).putShort((short)0x1550);
        return b.array();
    }
    static void reject(byte[] b){
        try{Stock.decode(b);throw new AssertionError("Invalid code");}
        catch(IOException expected){checks++;}
    }
    public static void main(String[] args) throws Exception {
        Path f=Files.createTempFile("xk-fixture",".zip");
        try{
            for(float start:new float[]{.97f,.95f}){
                try(ZipOutputStream z=new ZipOutputStream(Files.newOutputStream(f))){
                    z.putNextEntry(new ZipEntry("classes2.dex"));
                    z.write(new byte[]{100,101,120,10}); z.write(new byte[0x16dd94+16+78-4]);
                    z.write(code(start));
                }
                Stock.install(f.toString());yes(Profile.publish("stock").start==start);
                near(Profile.publish("mi9").remap(start),Profile.MI_START);
                near(Profile.publish("custom:115").remap(start),1.15f);
            }
        }finally{Files.delete(f);}
        if(args.length>0){
            Stock.install(args[0]); yes(Stock.current().start==.95f);
            System.out.println("Read real SystemUI onUpdate: "+Stock.current().start+" + "+Stock.current().delta+"*p");
        }
        reject(code(1f));reject(code(Float.NaN));reject(new byte[12]);
        for(int pos:new int[]{0,5,6,8,13,14,56,58,61}){byte[] b=code(.95f);b[pos]^=1;reject(b);}
        yes(Profile.publish("fleur").profile==Profile.RN11S4G);
        Profile.publish("rn11s4g:123"); Matrix first=begin();
        Profile.publish("mi9:456"); Matrix next=begin();
        Profile.publish("custom:115:20:75:2:999"); Matrix custom=begin();
        Profile.publish("stock:789"); Matrix last=begin();
        first.setScale(.95f,.95f,540f,1200f);
        yes(Log.last.startsWith("SCALE value=rn11s4g:123 "));
        first.setScale(.95f,.95f,540f,1200f);yes(Log.lines==1);
        next.setScale(.95f,.95f,540f,1200f);
        yes(Log.last.startsWith("SCALE value=mi9:456 "));
        last.setScale(.95f,.95f,540f,1200f);
        yes(Log.lines==2);near(first.sx,1.0999755859375f); near(next.sx,1.199981689453125f);near(last.sx,.95f);
        custom.setScale(.975f,.975f,540,1200);near(custom.sx,1.0375f);near(custom.px,216);near(custom.py,1800);
        custom.setScale(.97f,.99f,10f,20f);near(custom.sx,.97f);near(custom.sy,.99f);near(custom.px,10);
        custom.setScale(.75f,.75f,10f,20f);near(custom.sx,.75f);near(custom.px,10);
        for(String bad:new String[]{null,"","foo","stock:","mi9x","custom:150.0001","custom:69.9",
              "custom:0","custom:100:50","custom:112:50:50:0.4999","custom:112:50:50:3.0001",
              "custom:130:101:50:1","custom:112:50:-1:1","custom:NaN","custom:Infinity","custom:1e2",
              "custom:115:0:0:1:bad","mi9:1234567890123456789012345","fleur:1\n","Mi9","fleur:1:2"}) {
            Profile.Selection s=Profile.publish(bad);
            yes(s.profile==Profile.STOCK && s.value.equals("default"));
        }
        for(String name:new String[]{"stock","rn11s4g","mi9","custom:70:0:100:0.5","custom:150:100:0:3",
                "custom:100","custom:110.1234:25:75:1.2:123456789012345678901234","custom:95:50:50:1"}) {
            Profile.Selection s=Profile.publish(name);yes(!s.value.equals("default"));
            Matrix m=begin(); float prev=s.start;
            for (int i=0;i<=1000;i++) {
                float p=i/1000f, v=s.rom.start+s.rom.delta*p;
                m.setScale(v,v,500,1000);
                float out=(float)(1+(s.start-1)*Math.pow(1-p,s.power));
                yes(Math.abs(m.sx-out)<.00002f);
                near(m.sx,m.sy);near(m.px,500*(s.pivotX/50));near(m.py,1000*(s.pivotY/50));
                yes(s.start>1?m.sx<=prev:m.sx>=prev);prev=m.sx;
            }
            yes(m.sx==1f);yes(Float.isNaN(s.remap(Float.NaN)));yes(s.remap(1.2f)==1.2f);
        }
        System.out.println("PASS "+checks+" checks. Desktop Matrix double, no ART or device.");
    }
}
