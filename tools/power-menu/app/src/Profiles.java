package dev.xk.miuimenu;
final class Profiles {
    static boolean matches(String version, int sdk, String route) {
        switch (version) {
            case "V12.5.5.0.RKGMIXM": return sdk == 30 && route.equals("direct11");
            case "V12.5.11.0.RKBMIXM": return sdk == 30 && route.equals("policy11");
            case "V13.0.16.0.RGCMIXM": return sdk == 30 && route.equals("policy11");
            case "V13.0.12.0.SGCMIXM": return sdk == 31 && route.equals("loader12");
            case "V14.0.9.0.SKGMIXM": return sdk == 31 && route.equals("loader12");
            case "V13.0.9.0.SKEMIXM": return sdk == 31 && route.equals("loader12");
            case "V14.0.3.0.TKEMIXM": return sdk == 33 && route.equals("loader13");
            case "V13.0.8.0.SGEMIXM": return sdk == 31 && route.equals("loader12");
            case "V14.0.2.0.TGCMIXM": return sdk == 33 && route.equals("loader13");
            case "V14.0.7.0.TMTMIXM": return sdk == 33 && route.equals("loader13");
            case "V14.0.14.0.TMTMIXM": return sdk == 33 && route.equals("loader13");
            default: return false;
        }
    }
}
