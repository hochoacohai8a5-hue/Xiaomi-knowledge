# App Vault, its icon and the Xiaomi widget picker

[Software Tier Gates](README.md) · [Discover routing](google-discover.md) · [Ads](ads.md) · [On-device checks](service-reproduction.md#check-a-running-phone)

A Xiaomi 14T user reported that the Play Store showed Uninstall without Open, no App Vault icon was visible, and **Add widgets** still worked. The sampled APK explains how those observations can coexist. We have no PackageManager dump from that phone.

## One APK, several entry points

The Global package is `com.mi.globalminusscreen`. All three [firmware samples](../../data/software-tier-gates/services/firmware.tsv) contain the same 13.33.61 APK under `/mi_ext/product/priv-app/MIUIGlobalMinusScreenWidget/`.

| Manifest entry | Role | How to identify it |
| --- | --- | --- |
| `LauncherAlias` → `MainActivity` | Normal app launch | Alias starts enabled and exported, with `MAIN` and `LAUNCHER` |
| `core.overlay.AssistantOverlayService` | Feed overlay for a compatible Launcher | `com.miui.launcher.WINDOW_OVERLAY` |
| `picker.business.home.pages.PickerHomeActivity` | Widget catalog | Exported, `VIEW`, scheme `widget`, host `picker` and path prefix `/home` |
| `PASettingEntranceActivity` | Settings entry | `com.mi.globalminusscreen.action.LAUNCHER_PERSONAL_ASSISTANT_SETTING` |

Android allows an [activity alias](https://developer.android.com/guide/topics/manifest/activity-alias-element) to own the launcher intent filter. [PackageManager](https://developer.android.com/reference/android/content/pm/PackageManager) looks for a front-door activity using `MAIN` with `INFO` or `LAUNCHER`. This APK has no alternate `INFO` front door. Disabling the alias can leave that lookup empty while the widget intent still resolves. Play Store behavior is consistent with this mechanism, but its own button logic was not traced.

## When the icon disappears

The relevant checks are in App Vault, independently of the Launcher's [provider switch](google-discover.md#two-native-decisions).

1. `PAApplication.onCreate` schedules `service.track.w.run`, case 2. The path marked `application on init` calls `q5.a.h(context, source, false)`. It checks `oa.l.B`, resolves the current launch component and can disable it when present.
2. `oa.l.B` returns true for customized region `jp_sb`, its AER mode check or `oa.l.y()`. The last path logs `shouldDisableIcon -> PEP device`. It accepts `ruyi` in `Build.DEVICE` or `ro.miui.cust_device`, or a `tier3` search value read via `oa.l.e()`. The log does not define the expansion of PEP.
3. A separate update in `ga.e.run`, case 12, targets `.LauncherAlias`. It skips that update while the user is in the minus screen. Otherwise it checks Firebase Remote Config `widget_icon_enable`, with a true fallback when unavailable. A forced disable wins over the remote flag.
4. Where a state change is needed, `setComponentEnabledSetting` uses 2 for disabled or 1 for enabled, with flag 1 (`DONT_KILL_APP`). This operation targets a component. It leaves the picker declaration intact.

Consequently, `tier2` alone cannot guarantee a visible icon. The [OTA provider exception](google-revenue-share.md#app-vault-classification) also does not exempt a device from this icon path.

## Why Home can still add widgets

In **MiuiHome 8.01.03.348** on `degas`, the Dart code in `libapp.so` checks for an installed Global assistant and reads its compatibility metadata separately.

| ELF virtual address | Evidence |
| --- | --- |
| `0x1abaf68` | `AssistantWidgetCompatGlobal.isSupportMIUIWidget` calls `ApplicationConfig.isNewGlobalAssistantInstalled` |
| `0x1abb008` and `0x1abb048` | Read `miuiwidget.global.compat.version` as an integer, then test for at least 1. The sampled App Vault manifest declares 1 |
| `0x1abb140` | `getPickerHomeActivity` constructs the component for the Global picker |
| `0x1abb298` | `getPkgName` supplies the Global assistant package name |

The reported screen matches `pa_picker_home_title` (`0x7f1303cc`). Its red warning matches `pa_picker_tips_count_limit_forbidden` (`0x7f1303ea`), which refers to a widget count limit. The resource does not establish the numeric cap or which features remain reachable elsewhere.

Disabling or uninstalling the entire package removes a dependency of this Xiaomi picker path. The finding concerns Xiaomi widgets on the sampled Global Launcher. Standard Android widget hosting and individual widget providers need separate checks. No test here requires uninstalling anything.
