"""JVM protocol tests. Android and broadcast delivery are test doubles, no device."""
import subprocess,tempfile,sys,pathlib
P=pathlib.Path
root=P(__file__).resolve().parents[1]
src=root/'src/dev/xk/viewpoint'
classes={
'android.app.Activity':'public static final int RESULT_OK=-1;',
'android.os.Handler':'',
'android.os.Process':'public static int myPid(){return 5432;}',
'android.database.ContentObserver':'''
 public ContentObserver(android.os.Handler h){}
 public void onChange(boolean b){}''',
'android.content.ContentResolver':'''
 public void registerContentObserver(String key,boolean all,android.database.ContentObserver listener) {
   if(!key.equals("xk_viewpoint_tapas208_v2")||all)throw new AssertionError();
 }''',
'android.content.Context':'''
 public static final int RECEIVER_EXPORTED=2;
 public BroadcastReceiver receiver;
 public void registerReceiver(BroadcastReceiver r,IntentFilter f,String perm,android.os.Handler h,int flag) {
    if(!perm.equals("dev.xk.viewpoint.tapas.permission.CONTROL")||flag!=2||h==null)throw new AssertionError();
    receiver=r;
 }''',
'android.content.IntentFilter':'public IntentFilter(String action){}',
'android.content.BroadcastReceiver':'''
 public int result;
 public String data;
 public boolean ordered=true;
 public boolean isOrderedBroadcast(){return ordered;}
 public void onReceive(Context c,Intent i){}
 public void setResultData(String d){data=d;}
 public void setResultCode(int c){result=c;}''',
'android.content.Intent':'''
 public String cmd, action;
 public Intent(String s,String c){cmd=c;action=s;}
 public String getAction(){return action;}
 public String getStringExtra(String k){return "command".equals(k)?cmd:null;}''',
'android.provider.Settings':'''
 public static class Secure {
    public static String raw;
    public static boolean writable=true;
    public static String getUriFor(String key){return key;}
    public static String getString(android.content.ContentResolver r,String key){return raw;}
    public static boolean putString(android.content.ContentResolver r,String key,String value){
        if(!"xk_viewpoint_tapas208_v2".equals(key))throw new AssertionError();
        if(!writable)return false;
        raw=value;return true;
    }
 }''',
'dev.xk.viewpoint.Entry':'''
 static final String TAG="XKViewpoint2";
 static void error(String s,Throwable t){throw new AssertionError(t);}''',
'dev.xk.viewpoint.TestPanel':'''
 static void yes(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
   Stock.install(args[0]);
   android.content.Context c=new android.content.Context();
   android.os.Handler h=new android.os.Handler();
   ProfileObserver o=new ProfileObserver(new android.content.ContentResolver(),h);
   o.start();o.attachPanel(c,h);
   android.content.BroadcastReceiver r=c.receiver;
   r.onReceive(c,new android.content.Intent(Profile.ACTION,"query"));
   yes(r.result==-1 && r.data.equals("0.95|default|5432"));
   for(String s:new String[]{"stock:1","rn11s4g:15","mi9:89","custom:128.5:30:75:0.80:1999"}){
      r.result=0;
      r.onReceive(c,new android.content.Intent(Profile.ACTION,s));
      yes(r.result==-1 && r.data.equals("0.95|"+s+"|5432"));
      yes(Profile.snapshot().value.equals(s));
   }
   String last=android.provider.Settings.Secure.raw;
   for(String s:new String[]{null,"","invalid","custom:110:0:150:1:888","custom:135:0:0:4:889"}){
      r.result=0;r.onReceive(c,new android.content.Intent(Profile.ACTION,s));
      yes(r.result==0 && last.equals(android.provider.Settings.Secure.raw));
   }
   r.ordered=false;r.onReceive(c,new android.content.Intent(Profile.ACTION,"stock"));
   yes(r.result==0 && Profile.snapshot().value.equals(last));
   r.ordered=true;android.provider.Settings.Secure.writable=false;
   r.onReceive(c,new android.content.Intent(Profile.ACTION,"stock"));
   yes(r.result==0 && Profile.snapshot().value.equals(last));
   android.provider.Settings.Secure.raw="rn11s4g:22";
   o.onChange(false);yes(Profile.snapshot().profile==Profile.RN11S4G);
   android.provider.Settings.Secure.raw="custom:180";
   o.onChange(false);yes(Profile.snapshot().profile==Profile.STOCK);
   System.out.println("PASS: query, ACK, presets, custom, invalid input, denied write, observer, fallback (mock)");
 }'''
}
if len(sys.argv)!=2:sys.exit('python3 tests/bridge.py /path/to/MiuiSystemUI.apk')
with tempfile.TemporaryDirectory() as t:
 d=P(t)
 for name,body in classes.items():
  package,cl=name.rsplit('.',1)
  f=d/(name.replace('.','/')+'.java')
  f.parent.mkdir(parents=True,exist_ok=True)
  f.write_text('package '+package+';\npublic class '+cl+'{'+body+'}\n')
 subprocess.run(['java','--module','jdk.compiler/com.sun.tools.javac.Main','-d',d,*d.rglob('*.java'),
     src/'Profile.java',src/'ProfileObserver.java',src/'Stock.java',root/'tests/android/util/Log.java'],check=True)
 subprocess.run(['java','-cp',d,'dev.xk.viewpoint.TestPanel',sys.argv[1]],check=True)
