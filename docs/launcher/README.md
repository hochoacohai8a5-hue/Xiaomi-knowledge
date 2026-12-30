# Xiaomi System Launcher

[Project](../../README.md) · [Decision catalog](catalog.md) · [Device levels](../framework/device-levels.md) · [Sources](../sources.md)

The package name `com.miui.home` spans several implementations. Start with the installed version and its SHA-256. A HyperOS marketing version, upload date or Android target SDK cannot identify the binary.

## Six standalone samples

| Build | Version code | Min / target / compile SDK | DEX | Distribution evidence |
| --- | ---: | --- | ---: | --- |
| 4.39.14.8367 | 439148367 | 30 / 33 / 31 | 2 | Earliest code family in this set. Exact donor ROM unresolved. |
| 5.39.35.10841 | 539360841 | 33 / 34 / 34 | 2 | Uploader reports Xiaomi 13 Pro Global `OS2.0.102.0.VMBMIXM`, Android 15. |
| 5.39.40.11718 | 539411718 | 33 / 34 / 34 | 2 | Uploader reports Redmi Note 13 on `OS2.0.216.0.VNQCNXM`. The index maps it to `gold` in China. |
| 6.01.05.2408 | 601052408 | 34 / 35 / 35 | 2 | Shared as HyperOS 3.1 from Xiaomi 17. Exact donor build unresolved. Only sample with both ARM64 and ARMv7 libraries. |
| 7.50.06.2372 | 750062372 | 34 / 35 / 35 | 2 | Shared as Xiaomi 17 HyperOS 3.1 on Android 17, `OS3.0.330.13.XPCCNXM`. |
| 8.01.03.1383 | 801031383 | 35 / 36 / 36 | 0 | Manifest declares `hasCode=false` and `hyperos.rustruntime.v5`. Four ARM64 libraries, including Dart AOT and Rust. |

See [full manifests, hashes and listings](../../data/launcher/builds.tsv) and [ROM provenance](../sources.md). All six passed the original APK v3 signature check and share the same recorded certificate fingerprint. An uploader's donor attribution still needs an APK hash from that OTA for confirmation.

The [three MiuiHome APKs extracted from 14T Global firmware](../../data/roms/bundled-launchers.tsv) have suffixes **8290**, **10335** and **348**. They are additional, targeted checks. In particular, a report about 5.39.40 on a 14T does not establish that it shipped exactly 11718.

## What changed between branches?

| Feature | 8367 and 10841 | 11718 | 2408 and 2372 | 1383 |
| --- | --- | --- | --- | --- |
| General simple animation | Folme plus 14 exemptions | Same | Same | Same exemptions plus a force-simple digest |
| Duration / default speed | L+ / L | Simple open/close | Simple open/close | Native wallpaper duration uses C, default speed uses B |
| Recents | Vertical or horizontal | Vertical or horizontal | Chooser tests Computility ≥ 5 and fold flags | V2 device ≥ 3 plus form factor |
| Wallpaper motion | No equivalent threshold asserted | Level ≥ 4, unknown fails | Level ≥ 4 with a fallback for −1 | V1 property ≥ 4 with a fallback for unknown |
| Serial event filter | 10841 uses > 200 ms | > 200 ms | > 300 ms below level 5, > 200 ms otherwise | Same filter not established |

Letters refer to [specific predicates](../framework/device-levels.md). Unless a row names a feature, a match says nothing about the rest of the UI.

### DEX lineage

For `com/miui/home/`, matching relative paths gave 5,196 comparable smali files in 2408 and 2372. Of these, **4,985 (95.94%)** had identical bytes and 211 differed. Another 15 paths appeared only in 2408 and 18 only in 2372. This comparison includes surviving smali metadata and excludes resources, native code and classes outside the path prefix. [Per-class hashes](../../data/launcher/compare-6-7.tsv.xz) also cover two adjacent packages.

One meaningful difference is `SdkVersion.ATLEAST_X` in 2372. It tests `SDK_INT ≥ 37`. `TouchInteractionService` uses the branch for taskbar creation and Overview key registration. `OverviewProxyImpl` also changes. The corresponding SDK helper in 2408 ends at `ATLEAST_W`. Both APKs target 35. The SDK check explains why identical manifest targets can conceal different host behavior.

### Counting consumers

These numbers count direct invocations from outside the main `DeviceLevelUtils` class, excluding the separate search implementation. [Full counts](../../data/launcher/direct-invokes.tsv) include internal calls in another column.

| Method | 8367 | 10841 | 11718 | 2408 | 2372 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `isUseSimpleAnim` | 29 | 14 | 29 | 35 | 35 |
| `isUseSimpleOpenCloseAnim` | 0 | 0 | 18 | 19 | 19 |
| `isLowLevelOrLiteDevice` | 5 | 17 | 10 | 10 | 10 |
| `isLowMemoryDevices` | 0 | 0 | 0 | 7 | 7 |
| `supportSetAnimationRate` | 4 | 4 | 4 | 6 | 6 |

A zero here means no direct call matched that method in this scope. In 10841 MIUIX already looks up a Computility API. The later open/close strategy has its own consumers. The 0.92 window scale illustrates the change in policy. In 10841 the relevant branch queries low/Lite. In 11718 the simple open/close decision selects that path. It scales the final bounds to 92% around the center. The alternative starts from the source element bounds. See [G097–G105](catalog.md#g097).

### Why a 250 ms second tap can disappear

`StateManager.sendEvent` asks `StateManagerEventInterceptor.checkAllowSendSerialEvent` before `sendEventActually`. For three events at 0, 250 and 500 ms in one group, assume the first passes and the early `isHomeClickRunning` path is inactive.

| Tested branch | At 250 ms | At 500 ms |
| --- | --- | --- |
| 10841 or 11718 | Pass | Pass |
| 2408 or 2372, level −1 or 1–4 | Reject | Reject |
| 2408 or 2372, level 5–6 | Pass | Pass |

On the timed 6/7 branch the rejected event also moves the reference timestamp. The third gap is 250 ms. A gap of exactly 300 ms still fails the stricter comparison. The checks apply to selected Home and Recents event IDs, listed in [G106–G107](catalog.md#g106). This affects event admission before rendering. FPS measurements alone would miss it.

### Recents, fast launch and SurfaceFlinger

The 6/7 chooser checks eligibility for Stack and the layout factory interprets the stored selection separately. In 1383 the ordinary phone path can also write an unsupported selection of 2 back to 1. Q18 and Lite V2 have additional rules. A snapshot of the setting by itself cannot establish why the UI changed.

The SurfaceFlinger (SF) property controls a separate decision. An SF property value of 1 still requires system support in 6/7. Automatic mode checks OS level, model and animation eligibility. In 1383 one app-only SF path actually **requires Low** with a qualifying no-source transition. Higher tiers do not form a strict superset of every path. See [G038–G042](catalog.md#g038) and [G108–G116](catalog.md#g108).

## 1383 crosses a language boundary

| Library | Role in this investigation | Focused direct branches |
| --- | --- | ---: |
| `libapp.so` | Dart AOT, UI policy, layout and animation callers | 1,285 |
| `libapp_launcher.so` | Rust, device data, bridge and native transition logic | 163 |
| `libnative_widget_sdk.so` | Scanned with the same narrow symbol filter | 0 |
| `libresources_frb.so` | Scanned with the same narrow symbol filter | 0 |

The ELF scan includes direct `B` and `BL` instructions. A tail branch can be a `B`. Indirect calls and inlined checks evade the filter. The two zero rows only describe the chosen targets. The [branch table](../../data/launcher/ARM64-calls.tsv) and [Dart field candidates](../../data/launcher/Dart-check.tsv) support independent inspection.

In one Recents example, V2 controls whether the layout is available, F changes the shadow, and A can send entry through a simple overlay. At a shadow input of −0.25, the function returns 0.84 for F high and 0.20 otherwise. These are pre-render values. See [G028–G031](catalog.md#g028) and [G045](catalog.md#g045).
