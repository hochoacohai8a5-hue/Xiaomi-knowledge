package dev.xk.viewpoint;

import android.content.Context;
import android.graphics.Matrix;
import android.util.Log;
import android.os.Looper;
import java.io.FileInputStream;
import java.lang.reflect.Constructor;
import java.security.MessageDigest;
import java.util.Arrays;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;

/** Match only the audited SystemUI listener and one direct call site. */
public final class Tapas208 {
    private Tapas208() {}
    private static final String BASE = "com.android.systemui.keyguard.";
    private static final String LISTENER =
        BASE + "KeyguardUnlockAnimationController$doUnLockAppAnima$animConfig$1";
    private static final String[] PARAMS = {
        "android.graphics.Matrix", "android.graphics.Rect",
        "android.view.SurfaceControl$Transaction", "android.view.SurfaceControl",
        "float", "float", BASE + "KeyguardViewMediator$$ExternalSyntheticLambda20",
        BASE + "KeyguardUnlockAnimationController", "android.view.IRemoteAnimationFinishedCallback"
    };
    private static final String APK =
        "7c5f1c8fc3ccff61e21b2845b7950d3e7f581cc869ec73528bd3337743a44437";
    private static boolean installed;
    private static String sha256(String path) throws Exception {
        MessageDigest h = MessageDigest.getInstance("SHA-256");
        try (FileInputStream in = new FileInputStream(path)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) h.update(buf, 0, n);
        }
        StringBuilder value = new StringBuilder();
        for (byte b : h.digest()) value.append(Integer.toHexString((b & 0xff) + 256).substring(1));
        return value.toString();
    }

    /** Call once, from a worker after startup, with the SystemUI Application context.
     *  This is a compatibility guard, not proof of the code loaded in a modified process.
     */
    public static synchronized boolean installOnWorker(Context c) {
        if (installed) return true;
        if (Looper.myLooper() == Looper.getMainLooper() || c == null) return false;
        try {
            if (!"com.android.systemui".equals(c.getPackageName())
                || !"com.android.systemui".equals(android.app.Application.getProcessName())
                || !APK.equals(sha256(c.getApplicationInfo().sourceDir))) {
                Log.w(Entry.TAG, "SKIP package/process/apk-sha256");
                return false;
            }
            Stock.install(c.getApplicationInfo().sourceDir);
            Profile.publish(null);
            Log.i(Entry.TAG, "ROM source=classes2.dex start=" + Stock.current().start
                    + " delta=" + Stock.current().delta + " end=1.0");
            Class<?> listener = Class.forName(LISTENER, false, c.getClassLoader());
            for (Constructor<?> ctor : listener.getDeclaredConstructors()) {
                Class<?>[] types = ctor.getParameterTypes();
                String[] names = new String[types.length];
                for (int i = 0; i < names.length; ++i) names[i] = types[i].getName();
                if (!Arrays.equals(names, PARAMS)) continue;
                XC_MethodHook.Unhook registration = XposedBridge.hookMethod(ctor, new XC_MethodHook() {
                    @Override protected void beforeHookedMethod(MethodHookParam param) {
                        try {
                            Profile.Selection s = Profile.snapshot();
                            if (s.profile == Profile.STOCK) {
                                Log.i(Entry.TAG, "BEGIN value=" + s.value + " original start=" + s.start);
                                return;
                            }
                            if (param.args[0] == null || param.args[0].getClass() != Matrix.class
                                    || !((Matrix)param.args[0]).isIdentity()) {
                                Log.w(Entry.TAG, "SKIP matrix");
                                return;
                            }
                            Matrix replacement = new ViewpointMatrix((Matrix)param.args[0], s);
                            Log.i(Entry.TAG, "BEGIN value=" + s.value + " start=" + s.start);
                            param.args[0] = replacement;
                        } catch (RuntimeException | LinkageError e) { Entry.error("matrix", e); }
                    }
                });
                installed = registration != null;
                if (installed) deoptCaller(c.getClassLoader());
                else Log.e(Entry.TAG, "ERROR listener-hook");
                return installed;
            }
            Log.w(Entry.TAG, "SKIP ctor-signature");
        } catch (Exception | LinkageError e) { Entry.error("install", e); }
        return false;
    }

    // The constructor may be inlined in this one ROM call site. Optional Vector extension.
    private static void deoptCaller(ClassLoader loader) {
        try {
            Class<?> caller = Class.forName(BASE + "KeyguardViewMediator$$ExternalSyntheticLambda18", false, loader);
            XposedBridge.class.getMethod("deoptimizeMethod", java.lang.reflect.Member.class)
                .invoke(null, caller.getDeclaredMethod("run"));
            Log.i(Entry.TAG, "CALLER deopt-requested");
        } catch (Exception | LinkageError unavailable) {
            Log.w(Entry.TAG, "CALLER deopt-unavailable, check BEGIN");
        }
    }
}
