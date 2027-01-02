package dev.xk.tapaskitchen;

final class Policy {
    static final String HOME = "com.miui.home";
    static final String OTA = "OS2.0.208.0.VMTMIXM";
    static final String VER = "RELEASE-5.39.40.11727-12151939";
    static final String APK_HASH = "f834c5ad3970c453ad0fd29a64bc00e1ece46e751d6b93641baed271db072223";

    static boolean matches(String pkg, String process, String device, int api, String build) {
        return HOME.equals(pkg) && HOME.equals(process) && "tapas".equals(device)
                && api==35 && OTA.equals(build);
    }
    static boolean target(long code, String ver, long bytes, String sha) {
        return code==539411727 && VER.equals(ver) && bytes > (3L<<30)
                && bytes <= (4L<<30) && APK_HASH.equals(sha);
    }
}
