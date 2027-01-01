package dev.xk.miuimenu;

import android.os.Build;
import android.util.Log;
import java.io.BufferedReader;
import java.io.FileReader;
import java.lang.reflect.Method;
import java.lang.reflect.Member;
import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.callbacks.XC_LoadPackage.LoadPackageParam;

public final class Entry implements IXposedHookLoadPackage {
    private static final String CFG = "/system/etc/xk_miui_menu_v1";
    private static boolean started;
    static void info(String line) { Log.i("XKMenu", line); }
    static void error(String where, Throwable t) { Log.w("XKMenu", where, t); }
    static Method method(Class<?> c, String name, Class<?>... args) throws Exception {
        Method m=c.getDeclaredMethod(name,args); m.setAccessible(true); return m;
    }
    static void deopt(Method m) {
        try {
            XposedBridge.class.getMethod("deoptimizeMethod", Member.class).invoke(null, m);
        } catch (Throwable t) { info("deopt unavailable: "+m.getName()+"; inlining may hide calls"); }
    }
    @Override public void handleLoadPackage(LoadPackageParam p) {
        int sdk=Build.VERSION.SDK_INT;
        boolean sys=sdk==30 && "android".equals(p.packageName) &&
            ("android".equals(p.processName) || "system_server".equals(p.processName));
        boolean ui=(sdk==31 || sdk==33) && "com.android.systemui".equals(p.packageName)
            && "com.android.systemui".equals(p.processName);
        if (!sys && !ui) return;
        try {
            String line;
            try (BufferedReader rd=new BufferedReader(new FileReader(CFG))) { line=rd.readLine(); }
            if (line==null || "off".equals(line)) { info("OFF"); return; }
            String[] x=line.split(" ");
            if (x.length!=5 || !Build.VERSION.INCREMENTAL.equals(x[1]) ||
                !Integer.toString(sdk).equals(x[2]) || !Profiles.matches(x[1],sdk,x[4])) return;
            boolean trial="trial".equals(x[0]);
            if (!trial && !"observe".equals(x[0])) return;
            synchronized (Entry.class) { if (started) return; started=true; }
            info("INIT "+x[0]+" "+x[4]+" "+x[1]+" "+p.processName);
            if (sys) Policy.install(p.classLoader,trial,"direct11".equals(x[4]));
            else Loader.install(p.classLoader,trial,sdk==31);
        } catch (Throwable t) { error("inactive or setup error",t); }
    }
}
