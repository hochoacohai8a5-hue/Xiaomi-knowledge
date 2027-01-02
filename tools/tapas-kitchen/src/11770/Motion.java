package dev.xk.tapaskitchen;

import android.view.View;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import java.lang.reflect.Field;
import java.lang.reflect.Member;
import java.lang.reflect.Method;
import static dev.xk.tapaskitchen.Entry.*;

/** Use a thread-local exception only during selected Xiaomi methods.
 * No assignments to MiuiHome fields. No replacement transitions, screenshots or callbacks.
 */
final class Motion {
    private final ClassLoader loader;
    private final ThreadLocal<Frame> frame = new ThreadLocal<>();
    private final Method deopt;
    private static final String KEY="dev.xk.tapaskitchen.frame";
    private static final class Frame {
        final Frame parent;
        int hits;
        Object spring;
        float input,original,adjusted;
        int responses;
        Frame(Frame f){parent=f;}
    }
    Motion(ClassLoader loader){
        this.loader=loader;
        Method d=null;
        try { d=XposedBridge.class.getMethod("deoptimizeMethod",Member.class); }
        catch(Throwable e){failure("optional deopt",e);}
        deopt=d;
    }
    private Class<?> type(String n) throws Exception { return Class.forName(n,false,loader); }
    private static Method method(Class<?> c,String n,Class<?>... params) throws Exception {
        Method m=c.getDeclaredMethod(n,params);m.setAccessible(true);return m;
    }
    private static Field field(Class<?> c,String n) throws Exception {
        Field f=c.getDeclaredField(n);f.setAccessible(true);return f;
    }
    private void uninline(Method m){
        if(deopt!=null)try{deopt.invoke(null,m);}catch(Throwable e){failure("deopt "+m.getName(),e);}
    }
    private static void bind(Method m, XC_MethodHook hook) {
        if(XposedBridge.hookMethod(m,hook)==null)throw new IllegalStateException(m.getName());
    }
    private void pop(Frame f){
        if(f.parent==null)frame.remove();else frame.set(f.parent);
    }
    private Method window,start,end,ignore,target;
    private void iconTrace(String tag,int hits,Object result,boolean error){
        String s=tag+" bypass="+hits;
        if(error){log(s+" error");return;}
        if(tag.startsWith("ICON_CLOSE")){log(s+" target="+(result!=null));return;}
        if(result==null||window==null){log(s+" params="+(result!=null));return;}
        try{
            Object r=window.invoke(result);
            if(r==null){log(s+" noWindowParams");return;}
            log(s+" start="+start.invoke(r)+" end="+end.invoke(r)
                    +" targetView="+(target.invoke(r)!=null)+" ignoreIcon="+ignore.invoke(r));
        }catch(Throwable e){failure(s+" readParams",e);}
    }
    private void route(Method m,final String tag){
        uninline(m);
        bind(m,new XC_MethodHook(){
            @Override protected void beforeHookedMethod(MethodHookParam p){
                if(!enabled)return;
                Frame f=new Frame(frame.get());
                p.setObjectExtra(KEY,f); frame.set(f);
            }
            @Override protected void afterHookedMethod(MethodHookParam p){
                Object x=p.getObjectExtra(KEY); if(!(x instanceof Frame))return;
                Frame f=(Frame)x;pop(f);
                if(tag!=null&&tag.startsWith("ICON_"))iconTrace(tag,f.hits,p.getResult(),p.hasThrowable());
                else if(tag!=null)log(tag+" allowed="+(p.hasThrowable()?"error":String.valueOf(p.getResult()))+" bypass="+f.hits);
            }
        });
    }
    private Method[] icons() throws Exception {
        Class<?> wp=type(A+"WindowAnimParamsProvider"), lc=type(L+"Launcher");
        Class<?> ts=type(R+"util.RemoteAnimationTargetSet"), rect=type("android.graphics.Rect");
        Class<?> tc=type("com.android.systemui.shared.recents.system.RemoteAnimationTargetCompat");
        Class<?> nv=type(R+"NavStubView");
        Method[] m={
            method(wp,"getOpeningWindowsAnimParams",lc,View.class,ts,boolean.class,int.class,rect),
            method(wp,"getQuickOpeningWindowsAnimParams",lc,View.class,boolean.class,boolean.class,rect,rect,int.class),
            method(wp,"getOpeningWindowsFromElementAnimParams",lc,ts),
            method(wp,"getClosingShortcutIcon",lc,tc),
            method(nv,"findClosingShortcutIcon",type(L+"util.ClosingAppInfo"))
        };
        try{
            Class<?> rp=type(A+"RectFParams");
            start=method(rp,"getStartRect");end=method(rp,"getTargetRect");
            ignore=method(rp,"getIgnoreIcon");target=method(rp,"getTargetView");
            window=method(type(A+"AllElementParams"),"getWindowParams");
        }catch(Throwable e){failure("optional geometry log",e);}
        caller(wp.getName(),"getOpeningAnimParams",java.lang.reflect.Array.newInstance(tc,0).getClass(),ts,View.class,int.class,rect);
        caller(wp.getName(),"getQuickOpeningAnimParams",View.class,boolean.class,boolean.class,rect,rect,int.class);
        caller(wp.getName(),"findClosingAnimTarget",lc,tc);
        caller(nv.getName(),"findClosingAnimTarget",boolean.class);
        return m;
    }
    private volatile boolean enabled;
    void install(String profile) throws Exception {
        Class<?> level=type(L+"common.DeviceLevelUtils");
        int raw=field(level,"sDeviceLevel").getInt(null);
        if(raw!=1){log("SKIP raw="+raw);return;}
        Method low=method(level,"isLowLevelOrLiteDevice");
        Method simple=method(level,"isUseSimpleAnim");
        Method fly=method(type(L+"Launcher"),"shouldShowUserPresentAnimation");
        Method[] geo=icons();
        if(low.getReturnType()!=boolean.class)throw new IllegalStateException();
        // This test runs outside all exceptions. Do not force complex animations on a simple path.
        boolean isSimple=Boolean.TRUE.equals(simple.invoke(null));
        if(isSimple){ log("SKIP simple=true");return; }
        log("BASE raw="+raw+" low="+low.invoke(null)+" simple=false rate="+field(level,"sCurrentAnimationRate").getInt(null));
        bind(low,new XC_MethodHook(){
            @Override protected void beforeHookedMethod(MethodHookParam p){
                Frame f=frame.get();
                if(enabled && f!=null){f.hits++;p.setResult(Boolean.FALSE);}
            }
        });
        uninline(method(level,"isLowLevelOrLiteDeviceOrSpecialDevice"));
        String[] tags={"ICON_OPEN","ICON_QUICK","ICON_ELEMENT","ICON_CLOSE_APP","ICON_CLOSE_NAV"};
        for(int i=0;i<geo.length;i++)route(geo[i],tags[i]);
        route(fly,"FLY");
        caller(L+"Launcher","prepairUserPersentAnimation");
        caller(L+"Launcher","showPresent");
        boolean pace="pace".equals(profile);
        if(pace)installPace(level);
        enabled=true;
        log("READY target=11770 sha=match profile="+profile+" iconHooks=5 flyHook=true fastHook=false pace="+pace+" multi=false");
    }
    private void caller(String owner,String name,Class<?>... params){
        try{uninline(method(type(owner),name,params));}
        catch(Throwable e){failure("optional caller "+name,e);}
    }
    private static String animName(Object o){
        return o instanceof Enum<?> ? ((Enum<?>)o).name() : "";
    }
    private void installPace(Class<?> level) throws Exception {
        final Class<?> r=type(R+"util.RectFSpringAnim");
        Class<?> kind=type(r.getName()+"$AnimType");
        final float factor=field(level,"sDeviceLevelTransitionAnimRatio").getFloat(null);
        Method setup=method(r,"setAnimParamByType",kind);
        Method response=method(r,"getModifyResponse",float.class);
        Method param=method(r,"setAnimParam",String.class,float.class,float.class,float.class);
        if(response.getReturnType()!=float.class||setup.getReturnType()!=void.class)throw new IllegalStateException();
        uninline(setup);uninline(param);
        caller(A+"WindowElement","animResetReady",type(A+"RectFParams"));
        caller(R+"util.RectFSpringAnim","insertSpringBundle",String.class,boolean.class);
        bind(response,new XC_MethodHook(){
            @Override protected void afterHookedMethod(MethodHookParam p){
                Frame f=frame.get();
                if(!enabled||f==null||f.spring==null||p.thisObject!=f.spring||p.hasThrowable())return;
                float input=(Float)p.args[0], original=(Float)p.getResult();
                float fixed=original;
                // Undo the known 0.8 tier multiplier only. Keep zero and any user reduction.
                if(f.hits>0 && factor==0.8f && input>0f && input<=2f && original>0f &&
                        original<=input*factor+0.000001f){
                    fixed=Math.min(input,original/factor);
                    p.setResult(Float.valueOf(fixed));
                }
                if(f.responses++==0){ f.input=input;f.original=original;f.adjusted=fixed; }
            }
        });
        bind(setup,new XC_MethodHook(){
            @Override protected void beforeHookedMethod(MethodHookParam p){
                String name=animName(p.args[0]);
                if(!"OPEN_FROM_HOME".equals(name)&&!"CLOSE_TO_HOME".equals(name))return;
                if(!enabled)return;
                Frame f=new Frame(frame.get());f.spring=p.thisObject;
                p.setObjectExtra(KEY,f);frame.set(f);
            }
            @Override protected void afterHookedMethod(MethodHookParam p){
                Object x=p.getObjectExtra(KEY);if(!(x instanceof Frame))return;
                Frame f=(Frame)x;pop(f);
                log("PACE "+animName(p.args[0])+" id="+System.identityHashCode(p.thisObject)
                    +" bypass="+f.hits+" tier="+factor+" calls="+f.responses
                    +" firstInput="+f.input+" original="+f.original+" effective="+f.adjusted
                    +" error="+p.hasThrowable());
            }
        });
        log("SPRING hooks=2 tier="+factor);
    }
}
