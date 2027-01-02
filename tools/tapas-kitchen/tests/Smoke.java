package dev.xk.tapaskitchen;
import com.miui.home.launcher.common.DeviceLevelUtils;
import com.miui.home.launcher.Launcher;
import com.miui.home.recents.util.RectFSpringAnim;
import com.miui.home.recents.util.RectFSpringAnim.AnimType;
import com.miui.home.recents.anim.*;
import static dev.xk.tapaskitchen.Policy.*;
import static de.robv.android.xposed.XposedBridge.call;

public final class Smoke {
    public static void main(String[] args) throws Exception {
        String scenario=args[0];
        assert matches(HOME,HOME,"tapas",35,OTA);
        assert !matches(HOME,HOME,"degas",35,OTA);
        assert !matches(HOME,HOME+":other","tapas",35,OTA);
        assert !matches(HOME,HOME,"tapas",35,"OS2.0.210.0.VMTMIXM");
        assert !matches(HOME,HOME,"tapas",36,OTA);

        boolean stock="11727".equals(args[1]);
        long code=stock?539411727:539411770;
        long ram=3650L<<20;
        assert target(code,VER,ram,APK_HASH);
        assert !target(code+1,VER,ram,APK_HASH);
        assert !target(code,VER,6L<<30,APK_HASH);
        assert !target(code,VER,3L<<30,APK_HASH);
        assert !target(code,VER,ram,"oops");
        if(args.length>2)assert APK_HASH.equals(Entry.digest(args[2]));
        if("simple".equals(scenario))DeviceLevelUtils.simple=true;
        if("wronglevel".equals(scenario))DeviceLevelUtils.sDeviceLevel=2;
        Motion m=new Motion(Smoke.class.getClassLoader());

        boolean active=!"simple".equals(scenario)&&!"wronglevel".equals(scenario);
        boolean enabled="pace".equals(scenario);
        m.install(active?scenario:stock?"native":"pace");
        assert DeviceLevelUtils.low();
        Launcher l=new Launcher();
        assert (boolean)call(Launcher.class,l,"shouldShowUserPresentAnimation")==active;
        l.editing=true;
        assert !(boolean)call(Launcher.class,l,"shouldShowUserPresentAnimation");
        FastLaunchUtils$Companion f=new FastLaunchUtils$Companion();
        assert (boolean)call(f.getClass(),f,"isSupportFastLaunch",null,null,null)=="native".equals(scenario);
        try {call(f.getClass(),f,"isSupportFastLaunch",null,new Object(),null);throw new AssertionError();}
        catch(RuntimeException expected){}
        assert DeviceLevelUtils.low();
        var nav=new com.miui.home.recents.NavStubView();
        assert (call(nav.getClass(),nav,"findClosingShortcutIcon",(Object)null)!=null)==(!stock&&active);
        var wp=new WindowAnimParamsProvider();
        assert (call(wp.getClass(),wp,"getOpeningWindowsAnimParams",null,null,null,false,1,null)!=null)==(!stock&&active);
        try {call(wp.getClass(),wp,"getOpeningWindowsAnimParams",null,null,null,false,-1,null);throw new AssertionError();}
        catch(RuntimeException expected){}
        assert DeviceLevelUtils.low();
        var spring=new RectFSpringAnim();
        call(spring.getClass(),spring,"setAnimParamByType",AnimType.OPEN_FROM_HOME);
        assert Math.abs(spring.effect-(enabled?0.32f:0.144f))<0.0001f;
        spring.global=0.5f;
        call(spring.getClass(),spring,"setAnimParamByType",AnimType.CLOSE_TO_HOME);
        assert Math.abs(spring.effect-(enabled?0.235f:0.162f))<0.0001f;
        spring.global=0;
        call(spring.getClass(),spring,"setAnimParamByType",AnimType.OPEN_FROM_HOME);
        assert spring.effect==0;
        spring.global=1;
        call(spring.getClass(),spring,"setAnimParamByType",AnimType.CLOSE_TO_ELEMENT);
        assert Math.abs(spring.effect-0.324f)<0.00001;
        spring.fail=true;
        try {call(spring.getClass(),spring,"setAnimParamByType",AnimType.CLOSE_TO_HOME);throw new AssertionError();}
        catch(RuntimeException expected){}
        assert DeviceLevelUtils.low();

        System.out.println("PASS JVM "+args[1]+" "+scenario);
    }
}
