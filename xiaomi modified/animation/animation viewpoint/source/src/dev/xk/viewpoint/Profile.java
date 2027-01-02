package dev.xk.viewpoint;

import java.util.concurrent.atomic.AtomicReference;
import java.util.regex.Pattern;

/** Pure protocol shared by the panel, the module and the desktop tests. */
public enum Profile {
    STOCK("stock"), RN11S4G("rn11s4g"), MI9("mi9"), CUSTOM("custom");
    public final String id;
    Profile(String id) { this.id=id; }
    static final String ACTION="dev.xk.viewpoint.tapas.PROFILE";
    static final String PERMISSION="dev.xk.viewpoint.tapas.permission.CONTROL";
    public static final float RN_START=36044f/32768f, MI_START=39321f/32768f;
    private static final Pattern NUM=Pattern.compile("[0-9]{1,3}(?:\\.[0-9]{1,4})?");
    private static final Pattern TOKEN=Pattern.compile("[0-9]{1,24}");

    public static final class Selection {
        public final Profile profile;
        public final String value;
        public final float start, pivotX, pivotY, power;
        public final Stock.Range rom;
        private Selection(Profile p,String v,Stock.Range range,float begin,float x,float y,float exp) {
            profile=p; value=v; rom=range; start=begin; pivotX=x; pivotY=y; power=exp;
        }
        boolean matches(float scale) { return scale>=rom.start-.01f && scale<=1.01f; }
        public float remap(float s) {
            if (profile==STOCK || !matches(s)) return s;
            float r=Math.max(0f,Math.min(1f,(1f-s)/rom.delta));
            if (power!=1f) r=(float)Math.pow(r,power);
            return 1f+(start-1f)*r;
        }
    }
    private static final AtomicReference<Selection> active = new AtomicReference<>();
    public static Selection snapshot() { return active.get(); }
    public static Selection publish(String value) {
        Stock.Range rom=Stock.current();
        if (rom==null) throw new IllegalStateException("No ROM scale");
        Selection s=parse(value,rom);
        if (s==null) s=new Selection(STOCK,"default",rom,rom.start,50,50,1);
        active.set(s);
        return s;
    }
    private static float number(String s, float min, float max) {
        if (!NUM.matcher(s).matches()) return Float.NaN;
        float v=Float.parseFloat(s);
        return v>=min && v<=max ? v : Float.NaN;
    }
    /** custom:startPct[:xPct:yPct:power[:nonce]], preset[:nonce]. */
    public static Selection parse(String value,Stock.Range rom) {
        if (value==null || value.length()>72 || value.isEmpty()) return null;
        String[] a=value.split(":",-1);
        if (a[0].equals("custom")) {
            if (a.length!=2 && a.length!=5 && a.length!=6) return null;
            if (a.length==6 && !TOKEN.matcher(a[5]).matches()) return null;
            float scale=number(a[1],70,150), x=50, y=50, power=1;
            if (a.length>=5) {
                x=number(a[2],0,100); y=number(a[3],0,100); power=number(a[4],.5f,3);
            }
            if (Float.isNaN(scale+x+y+power)) return null;
            return new Selection(CUSTOM,value,rom,scale/100f,x,y,power);
        }
        if (a.length>2 || (a.length==2 && !TOKEN.matcher(a[1]).matches())) return null;
        if ("stock".equals(a[0])) return new Selection(STOCK,value,rom,rom.start,50,50,1);
        if ("rn11s4g".equals(a[0]) || "fleur".equals(a[0]))
            return new Selection(RN11S4G,value,rom,RN_START,50,50,1);
        if ("mi9".equals(a[0])) return new Selection(MI9,value,rom,MI_START,50,50,1);
        return null;
    }
}
