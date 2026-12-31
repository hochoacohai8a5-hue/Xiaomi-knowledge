# Super Wallpaper on MIUI 12.5–14

[Project](../../README.md) · [Software Tier Gates](README.md) · [Evidence tables](../../data/README.md#super-wallpaper) · [Sources](../sources.md#super-wallpaper)

**The Redmi Note 8 Pro (`begonia`) and Redmi Note 10S (`rosemary`) both ran Geometry more smoothly than the Redmi Note 11 4G (`spes`) in the owner's hands-on comparison.** All three were absent from the Super Wallpaper device whitelists examined here. The lists tell us which codenames a particular software check accepts. They give no indication of how evenly a phone renders Geometry once the scene is running.

## How the old activation method worked

On some MIUI builds through Android 12, owners could unlock Xiaomi's own **Super wallpapers** entry in Themes without root. The method was to update the existing MiWallpaper system app (`com.miui.miwallpaper`) with a compatible, Xiaomi-signed APK, reopen **Themes → Wallpapers → Super wallpapers**, then download or select a scene, preview it and apply it. The update could supply a missing support provider and a screen for choosing scenes. The phone kept its original device codename.

The owner recalls using **`ALPHA-2.6.552-10262006-ogl`**. The original installer was lost. The surviving [552 sample](#which-apk-was-552) cannot account for that result on its own.

### What happened on the phones

| Device | Owner's account | Stock firmware examined separately |
| --- | --- | --- |
| Redmi Note 7 (`lavender`) | The update enabled Super Wallpaper. The always-on display (AOD) stage was absent. | L · MIUI 12.5, Android 10 · `V12.5.3.0.QFGMIXM` |
| Redmi Note 8 Pro (`begonia`) | The update worked without the AOD stage. Geometry ran smoothly. | G · MIUI 12.5, Android 11 · `V12.5.8.0.RGGMIXM` |
| Redmi Note 10S (`rosemary`) | Worked on MIUI 13 with Android 12. The same method stopped working after the move to MIUI 14. | R → T · `V13.0.16.0.SKLMIXM` → `V14.0.11.0.TKLMIXM` |
| Redmi Note 11 4G (`spes`) | Worked on MIUI 13 with Android 12. The owner lost this route on MIUI 14 as well. | D → F · `V13.0.12.0.SGCMIXM` → `V14.0.5.0.TGCMIXM` |

The exact builds and installed app versions during the original trials were not recorded. The reference ROMs show why an update was plausible. On MIUI 12.5, the Note 7 and Note 8 Pro shipped with MiWallpaper version codes `203000065` and `206000300`. On MIUI 13, the Note 11 went from `206000541` on Android 11 (B, `V13.0.16.0.RGCMIXM`) to `206000549` on Android 12. The Note 10S shipped `206000547` on Android 12. All five codes are below `206000552`.

The 552 APK declares a minimum SDK of 26, but the oldest ROM inspected here runs Android 10. The data do not establish activation on Android 8 or 9.

### Geometry outside the whitelist

The owner saw more stutter on `spes` than on either `begonia` or `rosemary`. The Redmi Note 8 Pro even felt comparable to a Mi 9 in this scene. There was no head-to-head ranking between the two smoother Redmi phones. No frame-time traces, matched scene versions or thermal logs survive, so the comparison is qualitative and does not identify a hardware bottleneck.

The [resource arrays](../../data/software-tier-gates/super-wallpaper/arrays.tsv) let us check the whitelist claim independently. The 39-entry list in G, R and D omits all three codenames. So does the later 57-entry list in T and F. **Neither the Note 10S nor the Note 11 lost a whitelist entry in that transition.** What changed was how the software used the list. The later APK even names `com.miui.miwallpaper.geometry` in its scene catalog while its device check rejects both phones under the base settings.

## Why an app update could expose the menu

Across 20 Global recovery ROMs, the same package name covers four implementations. The [APK table](../../data/software-tier-gates/super-wallpaper/wallpaper.tsv) counts each ROM once, including identical APKs shipped on different phones.

| Implementation | ROMs | Response to the support request | What the APK supplies |
| --- | ---: | --- | --- |
| MiWallpaper | 12 | No provider at the requested authority | No Super Wallpaper list activity |
| List | 2 | Writes `true` directly | Scene list, zero services matching the exact action below |
| SnowMountain | 4 | Writes `true` directly | Scene list plus Snow Mountain and its preview service |
| WallpaperT | 2 | Checks device eligibility first | Scene catalog, with the list activity in Themes |

In the older APKs, `SuperWallpaperHelper.isSupportSuperWallpaper()` compares `android.os.Build.DEVICE` with `array/support_super_wallpaper_devices`. The Redmi Note 7 sample has 23 entries. The other 17 older samples have 39. **The provider can answer the menu request without calling that helper.** The Xiaomi 12X (`psyche`, P) and POCO F4 (`munch`, K) are missing from their list, yet their providers write `true`. Conversely, `surya` and `apollo` are listed in S and X, but their APKs lack the requested provider.

### Two different checks on MIUI 13 with Android 12

In `com.android.thememanager`, `WallpaperSettingsActivity` calls `content://com.miui.miwallpaper.wallpaper` with `GET_SUPPORT_SUPER_WALLPAPER` and reads `support_super_wallpaper` from the returned bundle. The surrounding [Themes code](../../data/software-tier-gates/super-wallpaper/themes.tsv) differs even between the two Redmi phones.

| Phone and stock Themes version | What happens in the menu code |
| --- | --- |
| `rosemary` · `2.0.6.9-global` · `L()` | Reads the support result, gets `super_wallpaper_list_page_action` and checks the resulting intent before showing the entry. |
| `spes` · `2.1.5.12-global` · `N()` | First queries installed services for `miui.service.wallpaper.SuperWallpaperService`. A null or empty result stops the method before the provider call. |

A separate installed package can supply a matching service. Counting only the services inside MiWallpaper cannot reconstruct the original phone's package state. A visible menu, an installed Geometry engine, a working lock-to-Home transition and AOD playback are separate observations.

### Which APK was 552?

| Reference | What the bytes establish |
| --- | --- |
| Redmi 12C (`earth`, H) · `ALPHA-2.6.552-10262006-ogl` · 7,065,368 bytes | Lacks the support authority and list activity. Its `miui.service.wallpaper.MamlSuperWallpaperService` action differs from the exact action queried on `spes`. |
| POCO F3 (`alioth`, I) · `ALPHA-2.6.551-09272134-ogl` · 61,816,425 bytes | Provides the list and answers the support request directly. In `classes.dex`, `WallpaperProvider.call()` at `code_item` offset `0x35f60c` loads 1 at `+0x21` and writes the boolean at `+0x26`. The two embedded services belong to Snow Mountain. |

A contemporary guide advertised 551 for MIUI 12.5 and 13. That matches the mechanism seen in I. It does not establish which file the owner installed. The distinction matters even with a complete version name. The POCO F4 sample and a [public APK listing](../sources.md#super-wallpaper) both say `ALPHA-2.6.546-07122040-ogl` but have different hashes and sizes (18,849,547 and 61,800,477 bytes). The evidence leaves the historical 552 file unidentified.

## Why the old method stopped working

On the two **MIUI 14 / Android 13** builds for `spes` and `rosemary`, the same WallpaperT APK introduces two independent obstacles.

1. **Android rejects the old package as a downgrade.** Both ROMs ship `1.9.8-ALPHA-07281545` with `versionCode 500198000`. The recalled 552 release has code `206000552`. Android compares these integers, so a normal install cannot replace the newer package with 552.
2. **The stock provider now checks the device.** In `com.miui.superwallpaper.SuperWallpaperUtils.initEnableSuperWallpaper()`, a true `bool/enable_super_wallpaper` enables support. Otherwise `miui.os.Build.DEVICE` must appear in `array/enable_super_wallpaper_device`. The base boolean is false and both names are absent. With those resources, `WallpaperProvider.call()` returns an empty bundle before dispatching the support request.

The package is still `com.miui.miwallpaper`. Themes performs its own availability check in `P()`. It already contained `SuperWallpaperListActivity` and `UnitySuperWallpaperDetailActivity` in the Android 12 samples R and D. On the Android 13 builds, Themes controls the menu and WallpaperT still decides how to answer the support request.

**MIUI 14 alone is an unreliable cutoff.** On the Redmi Note 10 (`mojito`), MIUI 13 and 14 on Android 12 (C and E) ship byte-identical copies of both apps. On the Mi 10T series (`apollo`, X), MIUI 14 on Android 12 already ships code `206000554`, above 552. The evidence explains why the old update fails on specific builds. It does not establish a universal root requirement for every later ROM.

## How to check another build

1. Record the model, full build, region, Android version and prior system app updates. Use the installed packages for a live comparison. A stock recovery ZIP only establishes the factory baseline.
2. Match the files against the [ROM index](../../data/software-tier-gates/super-wallpaper/roms.tsv) and APK SHA-256 values. Inspect the manifest authority, exact service action and activity names, then follow the [DEX methods](../../data/software-tier-gates/super-wallpaper/methods.tsv) and the resources they read. Check active overlays separately.
3. On a phone with the scene already installed, record menu visibility, preview, application, lock screen, unlock, Home and AOD separately. For a performance comparison, use the same Geometry version and transition, match refresh rate and temperature, and collect frame times across repeated runs.

These read-only commands identify the installed packages and the services visible to the shell. Themes can have different package visibility. Remove identifiers and unrelated app details before sharing any output.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell getprop ro.build.version.sdk
adb shell pm path com.miui.miwallpaper
adb shell dumpsys package com.miui.miwallpaper
adb shell dumpsys package com.android.thememanager
adb shell dumpsys package com.miui.miwallpaper.geometry
adb shell cmd package query-services --brief -a miui.service.wallpaper.SuperWallpaperService
adb shell dumpsys wallpaper
```

Run `python3 tools/verify.py` at the repository root to check the published tables and file hashes offline. This checks the firmware comparison only. Reproducing the historical install requires the original APK and device state.
