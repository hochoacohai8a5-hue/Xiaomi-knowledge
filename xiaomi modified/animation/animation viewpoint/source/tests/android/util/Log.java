package android.util;
public final class Log {
    public static int lines;
    public static String last;
    public static int i(String tag, String message) {
        if (!tag.equals("XKViewpoint2")) throw new AssertionError();
        lines++;
        last=message;
        return 0;
    }
}
