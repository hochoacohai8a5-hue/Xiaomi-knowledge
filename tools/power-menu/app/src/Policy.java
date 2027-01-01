package dev.xk.miuimenu;

import android.app.KeyguardManager;
import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import java.lang.reflect.Method;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import static dev.xk.miuimenu.Entry.*;

final class Policy {
    private static final String P="com.android.server.policy.";
    private static Object directController;
    private static Object field(Object obj,String name) throws Exception {
        Class<?> type=obj.getClass();
        while (type!=null) {
            try {
                Field f=type.getDeclaredField(name);
                f.setAccessible(true); return f.get(obj);
            } catch(NoSuchFieldException e) { type=type.getSuperclass(); }
        }
        throw new NoSuchFieldException(name);
    }

    static void install(final ClassLoader cl, final boolean trial, final boolean direct) throws Exception {
        final Class<?> pwm=Class.forName(P+"PhoneWindowManager",false,cl);
        final Class<?> ga=Class.forName(P+"GlobalActions",false,cl);
        final Class<?> old=Class.forName(P+"MiuiGlobalActions",false,cl);
        final Class<?> provider=Class.forName(P+"GlobalActionsProvider",false,cl);
        final Class<?> find=Class.forName(P+"FindDevicePowerOffLocateManager",false,cl);
        final Method dispatch=method(pwm,"showGlobalActionsInternal");
        final Method legacy=method(old,"showDialog",boolean.class,boolean.class);
        final Method dialog=method(ga,"showDialog",boolean.class,boolean.class);
        final Method disabled=method(provider,"isGlobalActionsDisabled");
        final Method show=method(provider,"showGlobalActions");
        final Method notify=method(find,"sendFindDeviceLocateBroadcast",Context.class,String.class);
        final ThreadLocal<XC_MethodHook.MethodHookParam> request=new ThreadLocal<>();
        deopt(dispatch);
        if (!direct) deopt(dialog);
        // Only intercept a synchronous call originating at PhoneWindowManager.
        // A later timeout, death callback or other legacy call stays stock.
        XposedBridge.hookMethod(dispatch,new XC_MethodHook() {
            @Override protected void beforeHookedMethod(MethodHookParam p) {
                if (request.get()==null) request.set(p);
            }
            @Override protected void afterHookedMethod(MethodHookParam p) {
                if(request.get()==p) request.remove();
            }
        });
        XposedBridge.hookMethod(legacy,new XC_MethodHook() {
            @Override protected void beforeHookedMethod(MethodHookParam p) {
                MethodHookParam req=request.get();
                if(req==null) { info("LEGACY outside initial request"); return; }
                request.remove();
                try {
                    Object win=req.thisObject, menu=p.thisObject;
                    Object current=field(win,"mGlobalActions");
                    if (direct ? current!=menu :
                        (!ga.isInstance(current) || field(current,"mLegacyGlobalActions")!=menu)) return;
                    Context ctx=(Context)field(menu,"mContext");
                    Object pr=field(menu,"mGlobalActionsProvider");
                    KeyguardManager km=ctx.getSystemService(KeyguardManager.class);
                    if (!Boolean.FALSE.equals(p.args[0]) || !Boolean.TRUE.equals(p.args[1]) ||
                        km==null || km.isKeyguardLocked() || km.isDeviceLocked() ||
                        Settings.Global.getInt(ctx.getContentResolver(),Settings.Global.DEVICE_PROVISIONED,0)!=1 ||
                        Settings.Global.getInt(ctx.getContentResolver(),"com.xiaomi.system.devicelock.locked",0)!=0 ||
                        field(menu,"mRoot")!=null || pr==null ||
                        !Boolean.FALSE.equals(disabled.invoke(pr))) {
                        info("STOCK locked, unavailable, policy or already shown"); return;
                    }
                    if(!direct && (!Boolean.TRUE.equals(field(current,"mGlobalActionsAvailable")) ||
                        field(current,"mGlobalActionsProvider")!=pr || !Boolean.TRUE.equals(field(current,"mShowing")))) {
                        info("STOCK provider not ready"); return;
                    }
                    if(direct) {
                        Object service=field(pr,"this$0");
                        Object listener=field(service,"mGlobalActionListener");
                        if(listener!=directController || field(service,"mBar")==null) {
                            info("STOCK listener occupied or status bar absent"); return;
                        }
                    }
                    info("ELIGIBLE "+(direct?"direct11":"policy11"));
                    if(!trial) return;
                    if(direct) {
                        if(Looper.myLooper()==null) return;
                        if(directController==null) {
                            Class<?> funcs=Class.forName(P+"WindowManagerPolicy$WindowManagerFuncs",false,cl);
                            Constructor<?> ctor=ga.getDeclaredConstructor(Context.class,funcs);
                            ctor.setAccessible(true);
                            directController=ctor.newInstance(ctx,field(win,"mWindowManagerFuncs"));
                        }
                        if(!Boolean.TRUE.equals(field(directController,"mGlobalActionsAvailable")) ||
                           field(directController,"mGlobalActionsProvider")!=pr) return;
                        notify.invoke(null,ctx,"global_actions");
                        dialog.invoke(directController,p.args[0],p.args[1]);
                    } else {
                        // Fields mShowing, mKeyguardShowing and mDeviceProvisioned have
                        // already been assigned by GlobalActions.showDialog.
                        Handler handler=(Handler)field(current,"mHandler");
                        Runnable timeout=(Runnable)field(current,"mShowTimeout");
                        if (handler==null || timeout==null || handler.hasCallbacks(timeout)) return;
                        notify.invoke(null,ctx,"global_actions");
                        if (!handler.postDelayed(timeout,5000L)) return;
                        try { show.invoke(pr); }
                        catch(Throwable t) { handler.removeCallbacks(timeout); throw t; }
                    }
                    p.setResult(null);
                    info("FORWARDED to GlobalActions provider");
                } catch(Throwable t) { error("keep legacy path",t); }
            }
        });
        XposedBridge.hookMethod(method(ga,"onGlobalActionsShown"),new XC_MethodHook(){
            @Override protected void afterHookedMethod(MethodHookParam p) {
                info("ACK onGlobalActionsShown (not a slider proof)");
            }
        });
        info("READY policy "+(direct?"direct11":"policy11"));
    }
}
