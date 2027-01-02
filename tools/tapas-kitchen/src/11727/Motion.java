package dev.xk.tapaskitchen;

import android.content.Intent;
import android.view.View;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import java.lang.reflect.Field;
import java.lang.reflect.Member;
import java.lang.reflect.Method;
import static dev.xk.tapaskitchen.Entry.*;

final class Motion {
    private final ClassLoader loader;
    private final ThreadLocal<Call> current = new ThreadLocal<>();
    private static final String FRAME_KEY="dev.xk.tapaskitchen.frame";
    private static final int UNLOCK=1, FAST=2, OPT=3, TRANS=4, SPRING=5;
    private volatile boolean enabled;
    private Method deopt;
    private static final class Call {
        final Call prev;
        final int route;
        int hits;
        Call(Call prev,int route){ this.prev=prev; this.route=route; }
    }
    Motion(ClassLoader loader) {
        this.loader=loader;
        try {deopt=XposedBridge.class.getMethod("deoptimizeMethod",Member.class);}
        catch(Throwable ignored) {log("WARN no caller deopt API. Check hits.");}
    }
    Class<?> type(String s) throws Exception {return Class.forName(s,false,loader);}
    static Method method(Class<?> c,String s,Class<?>... params) throws Exception {
        Method m=c.getDeclaredMethod(s,params); m.setAccessible(true); return m;
    }
    static Field field(Class<?> c,String s) throws Exception {
        Field f=c.getDeclaredField(s); f.setAccessible(true); return f;
    }
    void uninline(Method m) {
        if(deopt!=null) try{deopt.invoke(null,m);}
        catch(Throwable x){failure("WARN deopt "+m.getName(),x);}
    }
    void caller(String owner,String name){
        try{
            for (Method m:type(owner).getDeclaredMethods())
                if(m.getName().equals(name)) uninline(m);
        }catch(Throwable e){failure("optional caller "+name,e);}
    }
    static void bind(Method m, XC_MethodHook cb) {
        if(XposedBridge.hookMethod(m,cb)==null) throw new IllegalStateException("hook rejected");
    }
    void install(String profile) throws Exception {
        Class<?> level=type(L+"common.DeviceLevelUtils");
        int raw=field(level,"sDeviceLevel").getInt(null);
        if(raw!=1) {log("SKIP raw sDeviceLevel="+raw+" expected 1");return;}
        Method low=method(level,"isLowLevelOrLiteDevice");
        if(low.getReturnType()!=boolean.class) throw new IllegalStateException();
        // Only override this combined RAM check while a selected caller is on this thread.
        bind(low,new XC_MethodHook(){
            @Override protected void beforeHookedMethod(MethodHookParam p){
                Call call=current.get();
                if(enabled && call!=null && call.route!=0){
                    call.hits++;
                    p.setResult(Boolean.FALSE);
                }
            }
        });
        try{uninline(method(level,"isLowLevelOrLiteDeviceOrSpecialDevice"));}
        catch(Throwable e){failure("WARN special",e);}
        Method fly=method(type(L+"Launcher"),"shouldShowUserPresentAnimation");
        bindRoute(fly,UNLOCK);
        caller(L+"Launcher","prepairUserPersentAnimation");
        caller(L+"Launcher","showPresent");
        caller(L+"common.UnlockAnimationStateMachine","onResume");
        caller(L+"LauncherProvider","call");
        boolean nativeFast="native".equals(profile);
        if(nativeFast){
            Method fast=method(type(A+"FastLaunchUtils$Companion"),"isSupportFastLaunch",
                    Intent.class,Object.class,View.class);
            bindRoute(fast,FAST);
            caller(A+"StateManager","onLauncherStartActivity");
            extra(A+"WindowElement","getActivityOptions",OPT);
            extra(A+"FastLaunchWindowElement","getActivityOptions",OPT);
            extra(R+"FastLaunchData","getUseTranslucentState",TRANS);
            extra(R+"util.SpringParamsProvider$Companion","generateSpringBundlesByAnimType",SPRING);
            caller(A+"WindowElement","requestRemoteTransition");
            caller(A+"FastLaunchWindowElement","requestRemoteTransition");
            caller(A+"FastLaunchWindowElement","startFastLaunch");
            caller(R+"util.RectFSpringAnim","setAnimParamByType");
        }
        enabled=true;
        log("READY target=11727 sha=match profile="+profile+" flyHook=true fastHook="+nativeFast+" multi=false");
    }
    private void extra(String owner,String name,int route){
        try {
            Method found=null;
            for(Method m:type(owner).getDeclaredMethods()) if(name.equals(m.getName())){
                if(found!=null)throw new IllegalArgumentException();
                found=m;
            }
            if(found==null)throw new NoSuchMethodException();
            bindRoute(found,route);
        }catch(Throwable e){failure("optional "+name,e);}
    }
    private void bindRoute(Method m,int route) {
        uninline(m);
        bind(m,new XC_MethodHook(){
            @Override protected void beforeHookedMethod(MethodHookParam p) {
                if(!enabled)return;
                int r=route;
                if(r==SPRING){
                    String name=p.args[0] instanceof Enum?((Enum<?>)p.args[0]).name():"";
                    if(!"OPEN_FROM_HOME".equals(name) && !"CLOSE_TO_HOME".equals(name)) r=0;
                }
                Call c=new Call(current.get(),r);
                p.setObjectExtra(FRAME_KEY,c);
                current.set(c);
            }
            @Override protected void afterHookedMethod(MethodHookParam p){
                Object x=p.getObjectExtra(FRAME_KEY);
                if(!(x instanceof Call))return;
                Call c=(Call)x;
                if(c.prev==null) current.remove(); else current.set(c.prev);
                if(route==FAST || route==UNLOCK){
                    String label=route==UNLOCK?"FLY":"FAST";
                    String result=p.hasThrowable()?"error":Boolean.TRUE.equals(p.getResult())?"true":"false";
                    log(label+" allowed="+result+" bypass="+c.hits);
                }
            }
        });
    }
}
