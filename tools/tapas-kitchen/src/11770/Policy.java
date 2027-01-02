package dev.xk.tapaskitchen;

final class Policy {
    static final String HOME = "com.miui.home";
    static final String OTA = "OS2.0.208.0.VMTMIXM";
    static final String VER = "RELEASE-5.39.40.11770-11031659";
    static final String APK_HASH = "f588d408d7941d204114653715832d46f5f19d9d942dd49df8ecfa831a8a119b";
    static boolean matches(String pkg, String process, String device, int api, String build) {
        return HOME.equals(pkg) && HOME.equals(process) && "tapas".equals(device)
                && api==35 && OTA.equals(build);
    }
    static boolean target(long code, String ver, long bytes, String sha) {
        return code==539411770 && VER.equals(ver) && bytes > (3L<<30)
                && bytes <= (4L<<30) && APK_HASH.equals(sha);
    }
}
