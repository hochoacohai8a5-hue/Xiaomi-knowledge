package dev.xk.viewpoint;

import android.app.Application;
import android.os.Build;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Process;
import android.os.UserHandle;
import android.util.Log;
import java.util.concurrent.atomic.AtomicBoolean;
import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.callbacks.XC_LoadPackage;

public final class Entry implements IXposedHookLoadPackage {
    static final String TAG = "XKViewpoint2";
    private static final String SYSTEM_UI = "com.android.systemui";
    private static final AtomicBoolean started = new AtomicBoolean();
    private static ProfileObserver observer;
    static void error(String step, Throwable e) {
        Log.e(TAG, "ERROR " + step + " " + e.getClass().getSimpleName());
    }
    @Override public void handleLoadPackage(XC_LoadPackage.LoadPackageParam lp) {
        if (!SYSTEM_UI.equals(lp.packageName) || !SYSTEM_UI.equals(lp.processName)) return;
        if (Build.VERSION.SDK_INT != 35 || !"tapas".equals(Build.DEVICE)
            || !"OS2.0.208.0.VMTMIXM".equals(Build.VERSION.INCREMENTAL)
            || !UserHandle.getUserHandleForUid(0).equals(Process.myUserHandle())) {
            Log.w(TAG, "SKIP device/build/user");
            return;
        }
        try {
            Class<?> appClass = Class.forName(SYSTEM_UI + ".SystemUIApplication", false, lp.classLoader);
            if (XposedBridge.hookMethod(appClass.getDeclaredMethod("onCreate"), new XC_MethodHook() {
                @Override protected void afterHookedMethod(MethodHookParam param) {
                    if (param.hasThrowable() || !(param.thisObject instanceof Application)
                            || !started.compareAndSet(false, true)) return;
                    try { boot((Application) param.thisObject); }
                    catch (RuntimeException | LinkageError e) { error("start", e); }
                }
            }) == null) Log.e(TAG, "ERROR bootstrap-hook");
            else Log.i(TAG, "BOOT v0.2.0 tapas208");
        } catch (Exception | LinkageError e) { error("bootstrap", e); }
    }

    private static void boot(Application app) {
        HandlerThread thread = new HandlerThread(TAG, Process.THREAD_PRIORITY_BACKGROUND);
        thread.start();
        Handler worker = new Handler(thread.getLooper());
        worker.post(new Runnable() {
            @Override public void run() {
                try {
                    if (!Tapas208.installOnWorker(app)) {
                        thread.quitSafely();
                        return;
                    }
                    observer = new ProfileObserver(app.getContentResolver(), worker);
                    observer.start();
                    observer.attachPanel(app, worker);
                    Log.i(TAG, "READY v0.2.0 tapas208 pid=" + Process.myPid());
                } catch (RuntimeException | LinkageError e) {
                    if (Stock.current()!=null) Profile.publish(null);
                    error("observer-stock", e);
                    thread.quitSafely();
                }
            }
        });
    }
}
