"""JVM harness for the actual Java hook classes. No device, ART, scheduler or surfaces."""
from pathlib import Path
import os, subprocess, tempfile
project=Path(__file__).resolve().parents[1]
tools=Path(os.getenv('TAPAS_TOOLS',project/'tools')).resolve()
run=lambda *args:subprocess.run(args,check=True)
t=tempfile.TemporaryDirectory()
tmp=Path(t.name)
source=tmp/'stubs'
out=tmp/'classes'
import sys
target=sys.argv[1]
if target not in ('11727','11770'):
    raise SystemExit("Pass 11727 or 11770")
subprocess.run(["sha256sum", "-c", str(project/'buildtools/SHA256SUMS')], cwd=tools, check=True)
out.mkdir()
def stub(name, body):
    package,cl=name.rsplit('.',1)
    f=source/(name.replace('.','/')+'.java')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('package '+package+';\n'+body.replace('@C@',cl))
def cl(name,body='',base=''):
    stub(name, 'public class @C@ '+base+' { '+body+' }')
x='de.robv.android.xposed.'
cl(x+'XC_MethodHook','''
    public class Unhook {}
    public static class MethodHookParam {
      public Object thisObject, result; public Object[] args;
      public java.util.HashMap<String,Object> extras=new java.util.HashMap<>();
      public boolean early,error;
      public void setResult(Object o){ result=o; early=true; }
      public Object getResult(){return result;}
      public boolean hasThrowable(){return error;}
      public Object getObjectExtra(String k){return extras.get(k);}
      public void setObjectExtra(String k,Object v){extras.put(k,v);}
    }
    protected void beforeHookedMethod(MethodHookParam p) throws Throwable {}
    protected void afterHookedMethod(MethodHookParam p) throws Throwable {}
''')
cl(x+'XposedBridge','''
    static final java.util.Map<java.lang.reflect.Member,XC_MethodHook> table=new java.util.HashMap<>();
    public static void deoptimizeMethod(java.lang.reflect.Member m){}
    public static XC_MethodHook.Unhook hookMethod(java.lang.reflect.Member m,XC_MethodHook cb){
      table.put(m,cb); return cb.new Unhook();
    }
    public static Object call(Class<?> owner,Object dst,String method,Object... args) {
        try {
            java.lang.reflect.Method m=java.util.Arrays.stream(owner.getDeclaredMethods())
                    .filter(v->v.getName().equals(method)).findFirst().get();
            m.setAccessible(true);
            XC_MethodHook h=table.get(m);
            var p=new XC_MethodHook.MethodHookParam(); p.args=args; p.thisObject=dst;
            if(h!=null) h.beforeHookedMethod(p);
            if(!p.early) try {p.result=m.invoke(dst,args);} catch(Throwable t){p.error=true;throw t;}
            finally {if(h!=null) h.afterHookedMethod(p);}
            return p.result;
        }catch(Throwable t){throw new RuntimeException(t);}
    }
''')
stub(x+'IXposedHookLoadPackage','public interface @C@ {void handleLoadPackage(de.robv.android.xposed.callbacks.XC_LoadPackage.LoadPackageParam p);}')
cl(x+'callbacks.XC_LoadPackage','public static class LoadPackageParam{public String packageName, processName; public ClassLoader classLoader;}')
cl('android.util.Log','public static int i(String t,String s){System.out.println(s);return 0;} public static int w(String t,String s){throw new AssertionError(s);}')

cl('android.app.Application')
cl('android.app.ActivityManager','public static class MemoryInfo {public long totalMem;}')
for c in ['PackageManager','ApplicationInfo','PackageInfo']:cl('android.content.pm.'+c)
cl('android.view.View')
cl('android.content.Intent')
cl('android.window.RemoteTransition')
l='com.miui.home.launcher.'
a='com.miui.home.recents.anim.'
cb='com.android.systemui.shared.recents.utilities.ShellTransitionCallback'
stub(cb,'public interface @C@ {}')
cl(l+'common.DeviceLevelUtils',"""
    public static float sDeviceLevelTransitionAnimRatio=0.8f; public static int sCurrentAnimationRate=0,sDeviceLevel=1;
    public static boolean simple;
    public static boolean isUseSimpleAnim(){return simple;}
    public static boolean isLowLevelOrLiteDevice(){return true;}
    public static boolean isLowLevelOrLiteDeviceOrSpecialDevice(){return low();}
    public static boolean low(){return (boolean)de.robv.android.xposed.XposedBridge.call(DeviceLevelUtils.class,null,"isLowLevelOrLiteDevice");}
""")
cl(l+'Launcher',"""
    public boolean editing;
    public boolean prepairUserPersentAnimation(){return false;}
    public void showPresent(){}
    public boolean shouldShowUserPresentAnimation(){
        return !com.miui.home.launcher.common.DeviceLevelUtils.isLowLevelOrLiteDeviceOrSpecialDevice() && !editing;
    }
""")
cl(a+'FastLaunchUtils$Companion',"""
    public boolean isSupportFastLaunch(android.content.Intent i, Object o, android.view.View v){
        if (o!=null)throw new IllegalArgumentException();
        return !com.miui.home.launcher.common.DeviceLevelUtils.low();}
""")
cl('com.miui.home.recents.FastLaunchData','public void getUseTranslucentState(boolean b,android.view.View v){}')
cl(a+'FastLaunchWindowElement','public void getActivityOptions(android.view.View v,com.miui.home.recents.FastLaunchData d){}')
cl('com.miui.home.recents.util.RectFSpringAnim',"""
    public enum AnimType { OPEN_FROM_HOME,CLOSE_TO_HOME,OPEN_FROM_RECENTS,CLOSE_TO_ELEMENT }
    public AnimType last=AnimType.CLOSE_TO_HOME;
    public boolean active=true;
    public boolean fail;
    public float effect,global=1;
    public boolean isRunning(){return active;}
    public AnimType getLastAminType(){return last;}
    public void setAnimParam(String n,float d,float r,float i){}
    public void insertSpringBundle(String n,boolean b){}
    public float getModifyResponse(float v){return v*0.8f*global;}
    public void setAnimParamByType(AnimType t){
        last=t;
        boolean low=com.miui.home.launcher.common.DeviceLevelUtils.isLowLevelOrLiteDeviceOrSpecialDevice();
        if(fail)throw new IllegalStateException();
        float base=t==AnimType.OPEN_FROM_HOME?(low?0.18f:0.32f):(low?0.405f:0.47f);
        effect=(Float)de.robv.android.xposed.XposedBridge.call(getClass(),this,"getModifyResponse",base);
    }
""")

cl(a+'WindowElement', 'public void animResetReady(RectFParams p){} public void getActivityOptions(){}')
cl(a+'StateManager','public void onLauncherStartActivity(){}')
cl(l+'common.UnlockAnimationStateMachine')
cl(l+'LauncherProvider')
cl('com.miui.home.recents.util.SpringParamsProvider$Companion','public void generateSpringBundlesByAnimType(Object value){}')
cl('android.graphics.Rect')
cl(l+'util.ClosingAppInfo')
cl('com.miui.home.recents.util.RemoteAnimationTargetSet')
cl('com.android.systemui.shared.recents.system.RemoteAnimationTargetCompat')
cl(a+'RectFParams',"""public String getStartRect(){return "mockRect";} public String getTargetRect(){return "mockEnd";}
public boolean getIgnoreIcon(){return false;} public Object getTargetView(){return this;}""")
cl(a+'AllElementParams','public RectFParams getWindowParams(){return new RectFParams();}')
cl('com.miui.home.recents.NavStubView',"""
    public void findClosingAnimTarget(boolean x){}
    public Object findClosingShortcutIcon(com.miui.home.launcher.util.ClosingAppInfo i){
      return com.miui.home.launcher.common.DeviceLevelUtils.isLowLevelOrLiteDeviceOrSpecialDevice()?null:this;
    }""")
cl(a+'WindowAnimParamsProvider',"""
    private Object result(){return com.miui.home.launcher.common.DeviceLevelUtils.low()?null:new AllElementParams();}
    public Object getOpeningWindowsAnimParams(LC l,VW v,TS t,boolean b,int i,RC r){
        if(i<0)throw new IllegalArgumentException();
        return result();
    }
    public Object getQuickOpeningWindowsAnimParams(LC l,VW v,boolean a,boolean b,RC x,RC y,int i){return result();}
    public Object getOpeningWindowsFromElementAnimParams(LC l,TS t){return result();}
    public Object getClosingShortcutIcon(LC l,TC c){return result();}
    public void getOpeningAnimParams(TC[] t,TS s,VW v,int i,RC r){}
    public void getQuickOpeningAnimParams(VW v,boolean a,boolean b,RC x,RC y,int i){}
    public void findClosingAnimTarget(LC l,TC c){}
""".replace('LC',l+'Launcher').replace('VW','android.view.View').replace('RC','android.graphics.Rect').replace('TS','com.miui.home.recents.util.RemoteAnimationTargetSet').replace('TC','com.android.systemui.shared.recents.system.RemoteAnimationTargetCompat'))
# Compile production sources against genuine compile-only dependencies. Fixtures are only used at test runtime.
ecj=['java','-jar',str(tools/'ecj.jar'),'-proc:none','-nowarn']
prof=tmp/'Profile.java'
prof.write_text('package dev.xk.tapaskitchen; final class Profile { static final String NAME="icon"; }')

run(*ecj,'-1.8',prof,'-bootclasspath',tools/'android.jar','-classpath',tools/'xposed82.jar','-d',out,
    project/'src/Entry.java', *sorted((project/'src'/target).glob('*.java')))
run(*ecj,'-17','-cp',out,'-d',out,*sorted(source.rglob('*.java')),project/'tests/Smoke.java')
for case in (('fly','native','wronglevel') if target=='11727' else ('icon','pace','simple','wronglevel')):
    run('java','-ea','-cp',out,'dev.xk.tapaskitchen.Smoke',case,target,*sys.argv[2:])
