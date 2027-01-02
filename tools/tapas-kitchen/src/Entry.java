package dev.xk.tapaskitchen;

import android.app.ActivityManager;
import android.app.Application;
import android.content.pm.PackageInfo;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.callbacks.XC_LoadPackage;
import java.io.FileInputStream;
import java.security.MessageDigest;
import java.util.concurrent.atomic.AtomicBoolean;
import static dev.xk.tapaskitchen.Policy.*;

public final class Entry implements IXposedHookLoadPackage {
    static final String TAG="TapasKitchen";
    static final String L="com.miui.home.launcher.", R="com.miui.home.recents.", A=R+"anim.";
    private static final AtomicBoolean registered = new AtomicBoolean();
    private static final AtomicBoolean started = new AtomicBoolean();
    static void log(String message) { Log.i(TAG, message); }
    static void failure(String where, Throwable e) {
        Log.w(TAG,where+" "+e.getClass().getSimpleName());
    }
    @Override public void handleLoadPackage(XC_LoadPackage.LoadPackageParam p) {
        try {
            if (!android.os.Process.myUserHandle().equals(android.os.UserHandle.getUserHandleForUid(0)) || !matches(p.packageName,p.processName,Build.DEVICE,Build.VERSION.SDK_INT,
                    Build.VERSION.INCREMENTAL) || !registered.compareAndSet(false,true)) return;
            Class<?> app=Class.forName(L+"Application",false,p.classLoader);
            XposedBridge.hookMethod(app.getDeclaredMethod("onCreate"),new XC_MethodHook() {
                @Override protected void afterHookedMethod(MethodHookParam h) {
                    if(h.hasThrowable() || !started.compareAndSet(false,true)) return;
                    try {
                        final Application ctx=(Application)h.thisObject;
                        Thread check=new Thread(new Runnable(){ @Override public void run(){ verify(ctx); } },"Kitchen-check");
                        check.start();
                    } catch(Throwable x){failure("SKIP start",x);}
                }
            });
        } catch(Throwable e) {failure("SKIP entry",e);}
    }
    private static void verify(Application ctx) {
        try {
            if (!HOME.equals(ctx.getPackageName())) return;
            PackageInfo p=ctx.getPackageManager().getPackageInfo(HOME,0);
            ActivityManager.MemoryInfo mem=new ActivityManager.MemoryInfo();
            ctx.getSystemService(ActivityManager.class).getMemoryInfo(mem);
            String sha=digest(ctx.getApplicationInfo().sourceDir);
            if(!target(p.getLongVersionCode(),p.versionName,mem.totalMem,sha)){
                log("SKIP target code="+p.getLongVersionCode()+" memMiB="+(mem.totalMem>>20)
                        +" apkMatch="+APK_HASH.equals(sha));
                return;
            }
            new Handler(Looper.getMainLooper()).post(new Runnable() { @Override public void run(){
                try{ new Motion(ctx.getClassLoader()).install(Profile.NAME); }catch(Throwable e){failure("SKIP init",e);}
            }});
        } catch(Throwable e){failure("SKIP verify",e);}
    }
    static String digest(String path) throws Exception {
        MessageDigest md=MessageDigest.getInstance("SHA-256");
        try(FileInputStream in=new FileInputStream(path)) {
            byte[] buf=new byte[65536]; int n;
            while((n=in.read(buf))!=-1) md.update(buf,0,n);
        }
        StringBuilder s=new StringBuilder();
        for(byte b:md.digest()) s.append(Integer.toHexString(256+(b&255)).substring(1));
        return s.toString();
    }
}
