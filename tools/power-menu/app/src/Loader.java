package dev.xk.miuimenu;

import android.content.ComponentName;
import java.lang.reflect.Method;
import java.lang.reflect.Field;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import static dev.xk.miuimenu.Entry.*;

final class Loader {
    private static final String PKG="miui.systemui.plugin";
    private static final String NAME="miui.systemui.globalactions.GlobalActionsPlugin";
    private static final String PREFIX="com.android.systemui.shared.plugins.";
    // Never write a field on Build or ComponentName. The getter hook lives only
    // between a successful isEnabled and the end of this exact loader call.
    static void install(ClassLoader cl, final boolean trial, boolean twelve) throws Exception {
        final Class<?> host=Class.forName(PREFIX+(twelve?"PluginInstanceManager$PluginHandler":"PluginActionManager"),false,cl);
        final Method load=method(host,twelve?"handleLoadPlugin":"loadPluginComponent", ComponentName.class);
        final Method enable=method(Class.forName("com.android.systemui.plugins.PluginEnablerImpl",false,cl),
            "isEnabled",ComponentName.class);
        final Method getter=method(ComponentName.class,"getClassName");
        final Field international=Class.forName("miuix.os.Build",false,cl).getDeclaredField("IS_INTERNATIONAL_BUILD");
        international.setAccessible(true);
        final ThreadLocal<Frame> active=new ThreadLocal<>();
        deopt(load);
        XposedBridge.hookMethod(enable,new XC_MethodHook() {
            @Override protected void afterHookedMethod(MethodHookParam p) {
                final Frame f=active.get();
                if (f==null || f.name!=p.args[0] || f.checked) return;
                f.checked=true;
                try {
                    if (p.hasThrowable() || !Boolean.TRUE.equals(p.getResult()) || !international.getBoolean(null)) {
                        info("SKIP disabled, failed or not international"); return;
                    }
                    info("ELIGIBLE enabled=true international=true");
                    if (!trial) return;
                    f.hook=XposedBridge.hookMethod(getter,new XC_MethodHook() {
                        @Override protected void afterHookedMethod(MethodHookParam g) {
                            if (g.thisObject!=f.name || active.get()!=f || f.used || g.hasThrowable()
                                || !NAME.equals(g.getResult())) return;
                            // This is the first read in the audited region test. Android 12
                            // needs the original class name again when loading the class.
                            f.used=true;
                            g.setResult("miui.systemui.globalactions.MenuPlugin");
                            info("TRIAL single class-name read");
                        }
                    });
                } catch(Throwable t) { error("no substitution",t); }
            }
        });
        XposedBridge.hookMethod(load,new XC_MethodHook() {
            @Override protected void beforeHookedMethod(MethodHookParam p) {
                ComponentName n=(ComponentName)p.args[0];
                if (n==null || active.get()!=null || !PKG.equals(n.getPackageName()) ||
                     !NAME.equals(n.getClassName())) return;
                active.set(new Frame(n,p));
                info("LOADER "+load.getName());
            }
            @Override protected void afterHookedMethod(MethodHookParam p) {
                Frame f=active.get();
                if (f==null || f.owner!=p) return;
                active.remove();
                try { if (f.hook!=null) f.hook.unhook(); }
                catch (Throwable t) { error("getter cleanup",t); }
                info("LOADER end checked="+f.checked+" read="+f.used+" result="+
                    (p.hasThrowable()?"error":p.getResult()==null?"null":p.getResult().getClass().getName()));
            }
        });
        // Log the actual selected extension on demand, independently of a non-null loader result.
        Method show=method(Class.forName("com.android.systemui.globalactions.GlobalActionsComponent",false,cl),
            "handleShowGlobalActionsMenu");
        XposedBridge.hookMethod(show,new XC_MethodHook(){
            @Override protected void beforeHookedMethod(MethodHookParam p) {
                try {
                    Field x=show.getDeclaringClass().getDeclaredField("mExtension"); x.setAccessible(true);
                    Object ext=x.get(p.thisObject);
                    Method get=ext.getClass().getMethod("get"); get.setAccessible(true);
                    Object selected=get.invoke(ext);
                    info("SELECTED "+(selected==null?"null":selected.getClass().getName()));
                } catch(Throwable t) { info("SELECTED unavailable: "+t.getClass().getSimpleName()); }
            }
        });
        info("READY "+load.getName());
    }
    private static final class Frame {
        final ComponentName name;
        final XC_MethodHook.MethodHookParam owner;
        XC_MethodHook.Unhook hook;
        boolean checked,used;
        Frame(ComponentName name, XC_MethodHook.MethodHookParam owner) {this.name=name; this.owner=owner;}
    }
}
