"""Exercise the actual callback classes on a JVM with a fake Android/Xposed layer.
This does not test native ART dispatch, system_server or actual UI rendering."""
import pathlib, tempfile, subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
temp=tempfile.TemporaryDirectory()
wd=Path(temp.name)
def stub(name, body):
    pkg,cl=name.rsplit('.',1)
    f=wd/(name.replace('.','/')+'.java')
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text('package '+pkg+';\n'+body)
x='de.robv.android.xposed.'
stub(x+'XC_MethodHook','''
public class XC_MethodHook {
  public static class MethodHookParam {
    public Object thisObject; public Object[] args; Object result; public boolean skip;
    public boolean hasThrowable(){return false;}
    public Object getResult(){return result;}
    public void setResult(Object v){this.result=v;skip=true;}
  }
  public static class Unhook { String n;Unhook(String n){this.n=n;} public void unhook(){XposedBridge.hooks.remove(n);} }
  protected void beforeHookedMethod(MethodHookParam p){}
  protected void afterHookedMethod(MethodHookParam p){}
}
''')
stub(x+'XposedBridge','''
import java.lang.reflect.*; import java.util.*; import de.robv.android.xposed.XC_MethodHook.*;
public class XposedBridge {
  public static Map<String,XC_MethodHook> hooks=new HashMap<>();
  public static void deoptimizeMethod(Member m){}
  public static Unhook hookMethod(Member m,XC_MethodHook h){
    String key=m.getDeclaringClass().getSimpleName()+"."+m.getName();
    hooks.put(key,h); return new Unhook(key);
  }
  public static MethodHookParam before(String key,Object o,Object... args){
    MethodHookParam p=new MethodHookParam();p.thisObject=o;p.args=args;
    if(hooks.containsKey(key)) hooks.get(key).beforeHookedMethod(p); return p;
  }
  public static Object after(String key,MethodHookParam p,Object value){
    p.result=value;if(hooks.containsKey(key)) hooks.get(key).afterHookedMethod(p);return p.getResult();
  }
}
''')
stub(x+'IXposedHookLoadPackage','public interface IXposedHookLoadPackage {void handleLoadPackage(de.robv.android.xposed.callbacks.XC_LoadPackage.LoadPackageParam p);}')
stub(x+'callbacks.XC_LoadPackage','public class XC_LoadPackage {public static class LoadPackageParam {public String packageName,processName;public ClassLoader classLoader;}}')
stub('android.util.Log','public class Log {public static void i(String tag,String m){} public static void w(String t,String m,Throwable e){throw new AssertionError(e);}}')
stub('android.os.Build','public class Build {public static class VERSION {public static int SDK_INT;public static String INCREMENTAL;}}')
stub('android.os.Looper','public class Looper {public static Looper myLooper(){return new Looper();}}')
stub('android.os.Handler','''public class Handler {public Runnable pending;
public boolean postDelayed(Runnable r,long ms){assert ms==5000;pending=r;return true;}
public boolean hasCallbacks(Runnable r){return r==pending;} public void removeCallbacks(Runnable r){if(r==pending)pending=null;} }''')
stub('android.app.KeyguardManager','public class KeyguardManager { public static boolean locked; public boolean isKeyguardLocked(){return locked;} public boolean isDeviceLocked(){return locked;} }')
stub('android.provider.Settings','public class Settings {public static class Global {public static int lock;public static final String DEVICE_PROVISIONED="configured"; public static int getInt(Object o,String name,int def){return name.equals(DEVICE_PROVISIONED)?1:lock;} }}')
stub('android.content.Context','public class Context {public <T>T getSystemService(Class<T> cls){return cls.cast(new android.app.KeyguardManager());} public Object getContentResolver(){return this;}}')
stub('android.content.ComponentName','''public class ComponentName {
  String p,n;public ComponentName(String p,String n){this.p=p;this.n=n;}
  public String getClassName(){return n;}public String getPackageName(){return p;}
}''')
stub('miuix.os.Build','public class Build {public static boolean IS_INTERNATIONAL_BUILD=true;}')
p='com.android.systemui.'
stub(p+'shared.plugins.PluginActionManager','public class PluginActionManager { Object loadPluginComponent(android.content.ComponentName n){return null;} }')
stub(p+'shared.plugins.PluginInstanceManager','public class PluginInstanceManager { public static class PluginHandler { Object handleLoadPlugin(android.content.ComponentName n){return null;} }}')
stub(p+'plugins.PluginEnablerImpl','public class PluginEnablerImpl { boolean isEnabled(android.content.ComponentName n){return true;} }')
stub(p+'globalactions.GlobalActionsComponent','public class GlobalActionsComponent {void handleShowGlobalActionsMenu(){} }')
p='com.android.server.policy.'
stub(p+'GlobalActionsProvider','''public class GlobalActionsProvider {
  public boolean disabled;public int shown; public Object mGlobalActionListener; public Object this$0=this,mBar=this;
  public boolean isGlobalActionsDisabled(){return disabled;}
  public void showGlobalActions(){shown++;}
}''')
stub(p+'WindowManagerPolicy','public class WindowManagerPolicy {public static class WindowManagerFuncs{}}')
stub(p+'PhoneWindowManager','public class PhoneWindowManager { public Object mGlobalActions; public WindowManagerPolicy.WindowManagerFuncs mWindowManagerFuncs=new WindowManagerPolicy.WindowManagerFuncs(); void showGlobalActionsInternal(){} }')
stub(p+'FindDevicePowerOffLocateManager','public class FindDevicePowerOffLocateManager {public static int n;static void sendFindDeviceLocateBroadcast(android.content.Context c,String s){assert s.equals("global_actions");n++;}}')
stub(p+'MiuiGlobalActions','''public class MiuiGlobalActions {
public android.content.Context mContext=new android.content.Context(); public GlobalActionsProvider mGlobalActionsProvider=GlobalActions.pr;
public Object mRoot;void showDialog(boolean k,boolean p){} }''')
stub(p+'GlobalActions','''public class GlobalActions {
public static GlobalActionsProvider pr=new GlobalActionsProvider(); public GlobalActionsProvider mGlobalActionsProvider=pr;
public boolean mShowing=true,mGlobalActionsAvailable=true; public Object mLegacyGlobalActions;
public android.os.Handler mHandler=new android.os.Handler();public Runnable mShowTimeout=()->{};
public GlobalActions(android.content.Context c,WindowManagerPolicy.WindowManagerFuncs f){pr.mGlobalActionListener=this;}
void showDialog(boolean k,boolean p){pr.showGlobalActions();} void onGlobalActionsShown(){}
}''')
stub('dev.xk.miuimenu.Test','''
import static de.robv.android.xposed.XposedBridge.*;
import de.robv.android.xposed.XC_MethodHook.MethodHookParam;
import android.content.ComponentName;
import com.android.server.policy.*;
public class Test {
 static final String PKG="miui.systemui.plugin", NAME="miui.systemui.globalactions.GlobalActionsPlugin";
 static final String GET="ComponentName.getClassName", ENABLE="PluginEnablerImpl.isEnabled";
 static Object read(ComponentName c){return after(GET,before(GET,c),c.getClassName());}
 static void loader(boolean trial,boolean twelve)throws Exception{
   hooks.clear();Loader.install(Test.class.getClassLoader(),trial,twelve);
   String key=twelve?"PluginHandler.handleLoadPlugin":"PluginActionManager.loadPluginComponent";
   for(int i=0;i<5;i++){
     ComponentName c=new ComponentName(i==2?"other":PKG,i==3?"other":NAME);
     miuix.os.Build.IS_INTERNATIONAL_BUILD=i!=4;
     MethodHookParam lp=before(key,null,c);
     assert read(c).equals(c.getClassName());
     after(ENABLE,before(ENABLE,null,c),i!=1);
     assert read(new ComponentName(PKG,NAME)).equals(NAME);
     assert (!read(c).equals(c.getClassName()))==(i==0 && trial);
     assert read(c).equals(c.getClassName());
     after(key,lp,null);assert !hooks.containsKey(GET);
   }
 }
 static void policy(boolean trial,boolean direct)throws Exception{
   hooks.clear();Policy.install(Test.class.getClassLoader(),trial,direct);
   final String call="PhoneWindowManager.showGlobalActionsInternal",show="MiuiGlobalActions.showDialog";
   PhoneWindowManager win=new PhoneWindowManager();MiuiGlobalActions old=new MiuiGlobalActions();
   GlobalActionsProvider pr=GlobalActions.pr;pr.mGlobalActionListener=null;
   GlobalActions ga=direct?null:new GlobalActions(old.mContext,win.mWindowManagerFuncs);
   if(!direct)ga.mLegacyGlobalActions=old;
   win.mGlobalActions=direct?old:ga;
   for(int i=0;i<=6;i++){
      android.app.KeyguardManager.locked=i==1;pr.disabled=i==2;android.provider.Settings.Global.lock=i==3?1:0;
      if(!direct)ga.mGlobalActionsAvailable=i!=4;else pr.mBar=i==4?null:pr;
      int calls=pr.shown,n=FindDevicePowerOffLocateManager.n;
      MethodHookParam outer=before(call,win); MethodHookParam p=before(show,old,i==0,i!=5);
      boolean ok=trial && i==6;
      assert p.skip==ok;assert pr.shown==calls+(ok?1:0);
      assert FindDevicePowerOffLocateManager.n==n+(ok?1:0);
      after(call,outer,null);assert !before(show,old,false,true).skip;
      if(!direct)assert (ga.mHandler.pending!=null)==ok;
   }
 }
 public static void main(String[] args)throws Exception{
    for(boolean t:new boolean[]{false,true})for(boolean b:new boolean[]{false,true}){
       loader(t,b);policy(t,b);
    }
    System.out.println("PASS JVM callback simulations (4 routes, observe + trial, 48 scenarios)");
 }
}
''')
classes=wd/'classes';classes.mkdir()
args=[str(p) for folder in [wd,root/'app/src'] for p in folder.rglob('*.java')]
subprocess.run(['java','-jar',root/'.tool/ecj.jar','-1.8','-proc:none','-d',classes,*args],check=True)
subprocess.run(['java','-ea','-cp',classes,'dev.xk.miuimenu.Test'],check=True)
