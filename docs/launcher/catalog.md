# Launcher decision catalog

[Overview](README.md) · [Definitions](../framework/device-levels.md) · [English TSV](../../data/launcher/gates.tsv) · [Vietnamese TSV](../../data/launcher/gates.vi.tsv)

The 146 entries include inputs, rules, traces, lists and SDK limits. Many entries share a caller or describe different stages of one decision. A trace identifies a dependency whose full effect is unresolved. A list records membership. A rule applies to the named branch after any earlier checks.

**F** is the Folme CPU/GPU minimum. **L** means low or Lite under that build's policy. **L+** adds a special case. **A** selects general simple animation. **B** selects simple open/close on the Dart side. **C** selects simple open/close inside Rust. **SF** refers to the SurfaceFlinger animation path.

Builds use the final numeric group of the [sample version](../../data/launcher/builds.tsv). **D** and **R** are hexadecimal ELF virtual addresses in libapp.so and libapp_launcher.so of 1383. **PP** denotes a Dart object pool offset from x27. [Read the verification notes](../methods.md) before using an address on another binary.

- [G001–G018 · Inputs and classification in 1383](#inputs-and-classification-in-1383)
- [G019–G027 · Transitions and gestures in 1383](#transitions-and-gestures-in-1383)
- [G028–G042 · Recents and dock in 1383](#recents-and-dock-in-1383)
- [G043–G051 · Blur and wallpaper in 1383](#blur-and-wallpaper-in-1383)
- [G052–G064 · Home and widgets in 1383](#home-and-widgets-in-1383)
- [G065–G077 · Additional inputs and materials in 1383](#additional-inputs-and-materials-in-1383)
- [G078–G089 · Other consumers in 1383](#other-consumers-in-1383)
- [G090–G098 · Classification in the DEX builds](#classification-in-the-dex-builds)
- [G099–G119 · Transitions and gestures in the DEX builds](#transitions-and-gestures-in-the-dex-builds)
- [G120–G126 · Recents in the DEX builds](#recents-in-the-dex-builds)
- [G127–G136 · Power, blur and Home in the DEX builds](#power-blur-and-home-in-the-dex-builds)
- [G137–G146 · Device lists and digests](#device-lists-and-digests)

## Inputs and classification in 1383

### G001

**V0 scoring** · rule · 1383

Rust requests version key 1. RAM, CPU and GPU run from 1 to 3. Overall takes the minimum of all three. Dart maps each to 0, 1 or 2 and uses −1 for unknown.

`D 1f5b444 / 1f5b560 · R a6d0cc / bc3624 / 57ed40`

### G002

**Internal RAM** · rule · 1383

Round Process_get_total_memory up to GiB. Through 4 gives tier 1, 5–6 gives 2, and 7+ gives 3. Zero also lands in tier 1 here.

`R bbf350 / bc3aa0`

### G003

**RAM API** · input · 1383

Dart uses DeviceLevel_total_ram resolved by dlsym. _isLowRamDevice needs 0 < RAM ≤ 4. The internal memory calculation can differ.

`R a6d164 / bc2f80 · D a71724`

### G004

**Stored CPU and GPU** · rule · 1383

Read Settings.System.deviceLevelList. For v:1,c:3,g:2 the key 1 entry gives High and Middle. A legal list without key 1 can still leave that query unknown.

`R bb8fa4 / bb9010 / bb993c / bba2b4 / bb9000`

### G005

**Rebuilding V0** · rule · 1383

When the list is absent or malformed, look up ro.board.platform in android.miui CPU/GPU arrays, then ro.product.device in paired overrides. A write and a second read follow.

`R bba774 / bb9718 / bb98e0`

### G006

**Rust Middle policy** · rule · 1383

Try the Lite API, then the Middle policy. Check ro.config.low_ram.middle.{threshold_gb,version,region}, positive rounded RAM within the threshold, nonempty ro.miui.build.region and version-specific region rules including none.

`R 740d50 / bc3dd8 / bbc6a8 / bbb240 / bc1558`

### G007

**Lite policy** · input · 1383

A separate constructor uses ro.config.low_ram.{threshold_gb,version,region}. V0 obtains Lite and Middle from performance APIs. Their equivalence to this constructor remains open.

`R bbb150 / a6d170–190`

### G008

**V1 property** · rule · 1383

Check persist.sys.computility.version in 2024–2050 and both component levels in 1–6. Take their minimum. Dart labels 0 unknown, 1 low, 2 midLow, 3 subMid, 4 normal, 5 high, 6 ultra.

`R bbf088 / bbf228 / a6d2b4 · D 1f5b904`

### G009

**V1 runtime API** · input · 1383

ComputilityLevel_get_computility_level and its version API provide a second source. Dart stores the property result at +0x13 and the API level at +0x1f.

`R bc2bf0 / a6d384 / 59e1f4 · D 1f5ba7c`

### G010

**V2 property** · rule · 1383

Read persist.sys.computilityV2.devicelevel directly. Map 1–4 to low, mid, high and ultra, otherwise −1. Positive input sets local version 2026 even out of range.

`R a6d458 / a6d4c8–4ec · D 1f5bb7c`

### G011

**V2 runtime API** · input · 1383

ComputilityLevel_get_computility_level_v2 and its version API are separate inputs to native fallback logic.

`R bc2db8 / a6d504 · D 1f5bccc`

### G012

**Animation property** · input · 1383

ro.config.device_level_for_animation defaults to −1 at V0 +0x37. The next field at +0x3f holds a separate open/close flag. A global override remains unproven.

`R a6d19c / 58be6c · D 1f5b808–820`

### G013

**Folme F** · rule · 1383

Take min of mapped CPU and GPU, excluding RAM. Exact levels are 0, 1 and 2. Unknown −1 fails both equality tests for 0 and 1.

`D 9d4014 / a7674c / aacbf0 / a76778`

### G014

**Low or Lite L** · rule · 1383

Overall low, a G143 hash, Lite, Middle or 0 < RAM API ≤ 4 suffices. L+ adds G144.

`D a71690 / a717bc / 1002510 · PP 473d8`

### G015

**Simple animation A** · rule · 1383

G142 forces true. Otherwise F in {0,1} selects simple unless the device is in G137. The exception affects only the F clause.

`D a718c0–a719e8`

### G016

**Dart open/close B** · rule · 1383

Read V0 +0x3f from the Rust bridge. Missing V1 API or −1 gives false, 1 gives true. Other values require spring, breeze, sky or light after lowercasing.

`D a76a24 / 1f5b80c · R 5c32f0 · RELA f34c80`

### G017

**Internal Rust open/close C** · rule · 1383

V1 property 1 gives true. At 2–6 only spring qualifies. With invalid V1, require V2 API 1 or native Lite/Middle, then exclude G140.

`R 73e6a0 / 740d50 · RELA f1f960`

### G018

**Native low/middle/lite** · rule · 1383

Check native Lite/Middle, API overall level 1 for key 1, or positive RAM ≤ 4. Used for shortcut pinning, initialization and Settings search.

`R 73e7b8 / bc350c`

## Transitions and gestures in 1383

### G019

**Multi-window element** · rule · 1383

enableMultiWindowElement requires both A and L false. This selects a transition element. OS split-screen availability has its own checks.

`D a71660`

### G020

**Desktop snapshot** · rule · 1383

shouldSnapshotDesktopWhenNoScaleAnim requires F exactly 1 and A true. Low and middle diverge here.

`D 1b9f228`

### G021

**App opening** · rule · 1383

B sets useNoSourceTag and blocks PreStartupUtils.isSupportPreStartup. Push, pop, spring generation and destination bounds also read it.

`D 17aa8cc / 17aaa64 / 1b98fc0 / 1f87e3c / 1ba71f4`

### G022

**Fast launch** · rule · 1383

C blocks the native fast path. Deep shortcuts, half split, dock, small windows, laptop, PiP and transition merging can also affect eligibility.

`R 7a4400 / 7a4428`

### G023

**Wallpaper duration** · rule · 1383

C multiplies the bounded global transition_animation_duration_ratio by 0.8 within this wallpaper helper.

`R 83e928 / 83e9dc · float 192efc`

### G024

**Five startup writes** · rule · 1383

A or B skips writes to support_element, support_status_bar_follow, support_dynamic_island, support_dynamic_island_blur and support_dynamic_island_middle. Previous values may remain.

`D 1cc627c–1cc6408`

### G025

**User rate** · rule · 1383

Keep valid miui_home_animation_rate codes 0–2. Default to 2 for B, else 0 for F high or G137, else 1. Initialization can persist the default.

`D 1d0e0e0 / 1d0e2a8`

### G026

**Gesture factor** · rule · 1383

Rate codes 0, 1, 2 select 1.00, 0.86, 0.75. A foldable in large-screen mode applies another factor of 1.05.

`D a7e668 · PP 2a128 / 2a130`

### G027

**Unlock** · rule · 1383

L+ or rate 2 disqualifies one user-present path. The alpha path instead needs rate 2 and either F low or B.

`D 1001dac / 10025a0`

## Recents and dock in 1383

### G028

**Stacked Recents** · rule · 1383

Require V2 property ≥ 3 and a phone or Q18. Phone excludes pads and folds. An unsupported 2 can be written back as 1. Q18 keeps 0 or 2 and maps other choices to 2.

`D a7d764 / a325c8 / 1ccb184 / 1ccb37c`

### G029

**Lite V2** · rule · 1383

Lite plus miuiLiteVersion ≥ 2 selects horizontal early on non-pads and rejects quick switch. This version belongs to the Lite policy.

`D 10d2674 / 10d2654 / 112d4c4`

### G030

**App to Recents** · rule · 1383

shouldUseAppToRecentsTransition accepts L+ or malachite or amethyst independently of layout selection.

`D 11394f8 · PP 50da8`

### G031

**Stack shadow** · rule · 1383

Set k to 0.23 for F high and 0.15 otherwise. Alpha is 1 − clamp(8 × (−x − k), 0, 1), floored to zero below 0.01. At −0.25 this gives 0.84 or 0.20.

`D 12f2330 · PP 292c8 / 1f188 / 9db0`

### G032

**Task lock** · rule · 1383

canLockTaskView rejects F low. An overall low caused solely by RAM does not trigger this helper.

`D 14caaf4`

### G033

**Task menu** · rule · 1383

cannong bypasses the phone/fold low-memory rejection. The helper flags dandelion, angelica, angelicain, angelican, cattail and Lite/Middle. Task state also matters.

`D 14d20e4 / 14d1f6c`

### G034

**Recents corners** · rule · 1383

After preliminary checks, reject F low or Lite. Pads also reject F middle and pipa, dizi or ruan.

`D 1e2ee74 / 1e2ef50 / 1e2f048`

### G035

**Keyboard animation** · rule · 1383

The tier branch of RecentsKeyBoardController._isSupportAnimInAT needs V1 API > 4.

`D 114b0fc`

### G036

**Dock scroll** · rule · 1383

Initialized V2 Low uses 100 ms and _followTo. Other cases use 80 ms and _emitFollow. The scroll handler checks elapsed time.

`D 18c5798 / 18c4954 / 18c43cc / 18c44b8`

### G037

**Dock position** · rule · 1383

AppState.onEnter and RecentsState.onExit can hold the dock in place on Low during an app transition. Previous state matters.

`D 18c79a0 / 18c5bbc · PP 86e70 / 86f50`

### G038

**App-only SF** · rule · 1383

Require V2 Low, OPEN_FROM_HOME or CLOSE_TO_HOME, and a qualifying no-source transition.

`D 1ba0974 / 1f879cc · PP 476a8–476b8`

### G039

**SF eligibility** · rule · 1383

Check availability and enablement. Multiple tasks, active icons, invalid app surfaces or geometry can still reject a transition.

`D 1b9f4e0 / 1b9f660 / 1b9fe60`

### G040

**Sliding overlay** · rule · 1383

beginSfSlide rejects uninitialized V2 or values above 2 at this test. Initialized −1 passes this comparison. Split and other checks remain.

`D 1a33de0 / 1a340bc / 1a340d4`

### G041

**Landscape rotation** · rule · 1383

V2 ≥ 3 is required by isLandscapeAppRotationEnabled. Consumers include orientation changes, hero rotation, small-window bounds and cropping.

`D a5b110 / 1ba10d0 / 1c02f58`

### G042

**Side swipe and hold** · rule · 1383

Two preference screens and shortcut loading check V2 ≥ 3. MiShortcutUtils and configuration still participate.

`D 1592d74 / 1598dbc / 1ee27d8`

## Blur and wallpaper in 1383

### G043

**Background blur** · rule · 1383

Requires persist.sys.background_blur_supported and secure/background_blur_enable equal to 1. The HyperOS 4 branch also reads material_style.

`D 1ed7cc8 / 9b4a4c`

### G044

**Three-layer blur** · rule · 1383

Requires background blur and excludes G138. peridot is both in G137 and excluded here.

`D a7df94 / a7dfd0`

### G045

**Recents entry and exit** · rule · 1383

A exits fast blur early and selects a simple overlay on entry. The other path can reach the three-layer test.

`D 1744780 / 1744860 / 11085f0 / 1109ea4`

### G046

**Window blur** · rule · 1383

Three-layer blur rejects this helper. Otherwise it needs the reactive flag at DeviceConfig +0x10b and F high.

`D aacb70`

### G047

**Dock material** · rule · 1383

With background blur, HyperOS ≥ 4 and style 1 select glassOs4. Other enabled cases select miuiXOs3Blur. If disabled, try basicBlur then normal.

`D 1439478 / 14394f8 / 14395ac`

### G048

**Basic blur** · rule · 1383

Require PassBlurBackgroundLight support at internal value ≥ 294, Lite off, F other than 1, and a name outside yunluo, pipa, xun, dizi and ruan. Units unresolved.

`D 143964c / 14397ac · PP e2320`

### G049

**Tablet Recents blur** · rule · 1383

This install site requires a pad. Check SecurityCenter metadata recents_blur_v2_enabled, model group, F and Lite. Mode initialization can write secure/miui_home_recents_blur_mode.

`D 1cc6428 / 1cc7910 / a765c0 / 1cc7acc`

### G050

**Folder blur rate** · rule · 1383

FolderSheet checks A on a 15 Hz path. FolderCling can choose rate120Hz for V2 ≤ 2 elsewhere. Neither establishes panel refresh rate.

`D 1000f30 / 1116bd8 · PP 7e9d8 / 7e9e8`

### G051

**Wallpaper motion** · rule · 1383

Known V1 property needs ≥ 4. Unknown requires L false and a device outside G141.

`D 1a92084 / 1a92144 / 1a91f48`

## Home and widgets in 1383

### G052

**Widget bitmap** · rule · 1383

L selects a maximum scale of 0.80 versus 1.00. Widget availability has additional tablet RAM and Lite/Middle checks.

`D 17f24c4 / bd29dc · PP 23b18`

### G053

**Overview menu** · rule · 1383

Shortcut menu layer scale is 0.93 with L and 0.95 otherwise.

`D 1bda014 · PP 2cee0 / 8460`

### G054

**Drag boost timer** · rule · 1383

Scenario 0x51f schedules 500000 or 4000000 Dart duration units for F high or other. These imply 0.5 s or 4 s in microseconds. Clock behavior remains unmeasured.

`D 1702408 / 1702474 · PP 66b0 / 65178`

### G055

**Download icon** · rule · 1383

MAML progress needs F high plus a device filter that checks the device name digest. See G145 and G146 for the two QCOM exclusions.

`D 1f5a33c / 1f5a378 / 1f5a3e4 / 1a67f50`

### G056

**Folder and drawer** · trace · 1383

A recommendation path queries F low after RecommendController. Drawer initialization stores F high in reactive state. The final visual outcome is unresolved.

`D 9d3f54 / 1471174 / 1e1cacc`

### G057

**Big icons** · rule · 1383

Ordinary non-pads outside Lite/Middle pass directly. Other cases consult isM19Series. LiteFancyIconConfig also checks Lite/Middle.

`D dbdbf8 / 1e0ef10`

### G058

**Widget stack indicator** · rule · 1383

Initialized V2 ≤ 2 skips _showAndScheduleHide. Widget count, activity and page matter. This controls a widget indicator independently of Recents.

`D 172e794 / 172e810 / 172e904`

### G059

**Paired icons** · trace · 1383

V2 Ultra is read when building backgrounds for MultipleSplitIconWidget and PairShortcutIconWidget. Shortcut creation remains a separate question.

`D 1f34d08 / 1ae6df8 / 1ae8144`

### G060

**Page changes** · rule · 1383

charoite and creek match isLowEndDeviceSync, called from HyperPageTransition, ScreenshotPageTransition and ExpandSecondaryTransition.

`D 15f6b10 · PP ba1d8`

### G061

**Easy Mode** · rule · 1383

A ro.build.product check for dandelion, angelica, angelicain, angelican and cattail feeds isNeedRemoveEasyMode.

`D 1edfec0 / 1edfc84`

### G062

**Minus screen** · rule · 1383

Check a product list containing steppe_d_in, low_memory_remove_minus_screen and positive RAM ≤ 4. Separate product paths exist.

`D 1f5c8d4 / 1f5ca58 · PP 61410`

### G063

**Addon logging** · trace · 1383

After initialization normal, high and ultra qualify as high end here. The direct caller logs addon initialization.

`D 1a72574 / 1f61f9c / 1f6201c · R 57aa78`

### G064

**Region lists** · trace · 1383

degas and tapas occur together in 47-name and 50-name region lists near jp_kd and jp_sb. Assistant region tier labels do not establish graphics classification.

`D 1f5bdcc / 1f5a7c4 · PP 612b8 / 612c0`

## Additional inputs and materials in 1383

### G065

**Separate channel** · trace · 1383

DeviceLevelUtil queries a MethodChannel and maps 1–3 to 0–2. The selected 0x45f8 accesses stay within this helper. No external effect assigned.

`D 1f5b1ac / 1f5b294 / 1f5b2d4 / 1f5b3f8 · Dart-slots.tsv`

### G066

**Smart Hub** · input · 1383

SmartHub Lite V1/V2 reads package metadata for WorldCirculate and Handoff. It uses a separate classification.

`D 1cc6d58 / 1cc6ca8 / 1cc6f98 / 1cc66bc / 1cc7898`

### G067

**Hyper Material** · rule · 1383

Require device capability at slot 0x2d38 and DeviceConfig +0x97 ≥ 4. Blur support also consults 0x2d40.

`D c2fd18 / 9b4a4c / 1ed7d2c / 1ed7d50`

### G068

**Glass** · rule · 1383

Require Hyper Material and material_style 1. The 47 direct calls include drag lighting, widgets, All Apps and tablet hotseat. Product-wide Soft Glass availability is a separate claim.

`D c2fcc0 / c2fcf0 / 1ed7dc4`

### G069

**Classic** · rule · 1383

Require Hyper Material and style 0. The style slot is 0x2d58.

`D 1525224 / 1525254`

### G070

**Disabled material** · rule · 1383

No Hyper Material or style −1 disables material. Tagged 1 and −1 compare as 2 and −2 in the AOT instructions.

`D da972c / da9764`

### G071

**Live settings** · input · 1383

_refreshBlurEnabled writes 0x2d40 while _refreshMaterialStyle writes 0x2d58. These slots can change independently.

`D 1ed8048 / 1ed8108 / 1ed84f0 / 1ed8648`

### G072

**Widget blur** · rule · 1383

Require blur, atLeastHyperOs2 and a negative _isBetaOs test. This particular beta helper always returns false in the sample.

`D 1dfd2e8 / 1dfd358 / 1dfd370`

### G073

**Folder icon blur** · rule · 1383

After isBlurSupported, call DeviceConfig.isUseDefaultFolderIcon.

`D 9c77a8 / 9c7810 / 9c7828`

### G074

**Folder corners** · rule · 1383

isSmoothCornerFolderDevice accepts isHongkong or isP16. These helper names alone cannot identify retail models.

`D 17caec8 / 17caedc / 17caef0`

### G075

**Search material** · rule · 1383

Both predicates need object flag +0xb and isMaterialEffectivelyEnabled. The latter consults slot 0x29a0 and state +0x27.

`D 15fb2a8 / 15fc5b8 / 14f3980`

### G076

**Thumbnail texture** · trace · 1383

supportsTextureBlur compares cache 0xbc8 against PP e1278. The unit and threshold remain unresolved.

`D 18028b4 / 18028d0`

### G077

**Wallpaper effects button** · trace · 1383

Check OS version, beta state, wallpaper SDK and blur support through the Rust DesktopWallpaperApi.

`D 1e0ab94 / 1e0ac38 / 1e0ae84 / 1105d84`

## Other consumers in 1383

### G078

**Alt+Tab focus** · rule · 1383

The focus wrapper reads V1 API +0x1f. Values ≤ 4 skip the following block.

`D 14d6700 / 14d6838 / 14d683c · Dart-check.tsv`

### G079

**Floating dock RAM** · rule · 1383

O84R or O84XR plus positive RAM ≤ 4 feeds floating dock disablement, floating-window and dock-area checks.

`D 1566278 / 1923218 / 1923244`

### G080

**Dock background** · rule · 1383

Show when flag +0xd7 is off or field +0x97 ≥ 4. The official name of +0xd7 remains unresolved.

`D 127b2e8 / 127b300`

### G081

**Rotation and pre-start** · trace · 1383

Pending pre-start checks landscape rotation, large-screen fold state and RotationHelper. Hero rotation has its own checks.

`D 17aa680 / 1ba108c / a5b110`

### G082

**System pre-start** · input · 1383

RemoteAnimationManager delegates via WindowTransitionAgentImpl to Rust. PreStartupUtils and B are additional checks.

`D 17aad0c / 17aadd0 / 17aae68 / 17aa9b0`

### G083

**Icon encoding** · trace · 1383

In the set_icon_encode_boost_impl region C skips a positive-integer check. Encoding duration and clock impact remain unmeasured.

`R 8f904c / 8f9050 / 8f9064`

### G084

**Uninstall** · rule · 1383

Return 0 for A or F low, 1 for remaining F middle and 2 otherwise. Even exempt devices encounter the F low check.

`D f8c324 / f8c348 / f8c3e0 / f8c3f8`

### G085

**Shortcut labels** · trace · 1383

Workspace and laptop controllers read V0 components. A direct minimum compared with 2 precedes an opacity branch in hideShortcutTitle.

`D 146a794 · Dart-check.tsv`

### G086

**Widget picker** · trace · 1383

V0 Lite and Middle affect control flow before wallpaper and fast blur color reads.

`D 1d08bf8 / 1d08c7c / 1d08c94`

### G087

**Keep search alive** · trace · 1383

isAdvanceDevice examines a high-end fallback and PP 8ef0, 8ef8 and 8f00. Keep-alive, overlay and search bar call it. Numeric mapping remains unresolved.

`D a771e8 / a77280 · ARM64-calls.tsv`

### G088

**Settings search** · trace · 1383

prepare_data negates an OR of C and another flag. A separate native low/middle/lite check also occurs. Exact hidden entries remain unresolved.

`R 9d4854 / 9d4858 / 9d4860 / 9d5640`

### G089

**Widget tracking** · trace · 1383

TrackingComponentParams, WidgetTracking and ServiceDeliveryLayoutHostImpl read V0 while building telemetry. No visual effect established.

`D · Dart-check.tsv, caller column`

## Classification in the DEX builds

### G090

**DEX Folme** · rule · 8367, 10841, 11718, 2408, 2372

Use the MIUIX CPU/GPU minimum on the 0–2 scale. Unknown −1 misses both 0 and 1. viva and vida force both components to 0.

`DeviceLevelUtils.getDeviceLevelOfCpuAndGpu`

### G091

**Additional Folme case** · rule · 11718, 2408, 2372

The device digest 8591294e5616ecd5261bf3b6a6eacf2c also forces both components to 0 in these three builds.

`DeviceLevelUtils.getDeviceLevelOfCpuAndGpu`

### G092

**DEX simple animation** · rule · 8367, 10841, 11718, 2408, 2372

F exactly 0 or 1 selects simple unless Build.DEVICE occurs in the 14-name G137 list.

`DeviceLevelUtils.isUseSimpleAnim / <clinit>`

### G093

**Legacy animation level** · rule · 8367, 10841, 11718, 2408, 2372

DEVICE_LOW_END_WHITE_LIST forces low. Other devices query miui.os.Build.getDeviceLevelForAnimation. Combine low with the applicable Lite/Middle logic.

`DeviceLevelUtils.getDeviceLevel / isLowLevelOrLiteDevice`

### G094

**Special device** · rule · 8367, 10841, 11718, 2408, 2372

L+ extends L with a device exception. DeviceConfigs on 6/7 checks digest bd9059497b4af2bb913a8522747af2de.

`DeviceLevelUtils / isSpecialDeviceUsingLowLevelAnim`

### G095

**Low-memory icon paths** · rule · 2408, 2372

LOW_MEMORY_DEVICES loads DANDELION_SERIES and combines it with Lite/Middle. The extended check adds a special device. Adaptive icon and back animation use separate checks.

`DeviceLevelUtils.isLowMemoryDevices / FloatingIconView / FloatingIconLayer2`

### G096

**Display to memory ratio** · input · 2408, 2372

SpecificDeviceConfig sets bit 4 at widthPixels × heightPixels / totalPhysicalMemory ≥ 0.703125. A destruction path calls it. Memory units need runtime confirmation.

`SpecificDeviceConfig.<clinit> / isBigScreenLowMemory`

### G097

**Reflection** · trace · 10841

MIUIX looks up a Computility method. Lookup alone cannot establish the Home open/close policy.

`miuix.device.DeviceUtils / getComputilityLevel`

### G098

**Computility source** · input · 11718, 2408, 2372

MIUIX calls com.miui.performance.ComputilityLevelUtils in MiuiBooster.jar. Valid levels span 1–6. Each caller handles −1 separately.

`miuix.device.DeviceUtils / ComputilityLevelUtils`

## Transitions and gestures in the DEX builds

### G099

**Opening scale** · rule · 10841

A WindowAnimParamsProvider path selects 0.92 using L.

`WindowAnimParamsProvider · 0x3f6b851f`

### G100

**DEX open/close** · rule · 11718, 2408, 2372

With a valid level use simple for 1 or G139. Consumers include springs, window parameters and widget/icon destinations.

`DeviceLevelUtils.isUseSimpleOpenCloseAnim / ComputilityConfig$SimpleOpenCloseStrategy`

### G101

**Fallback at −1** · rule · 2408, 2372

isUseSimpleOpenOrCloseAnim constructs a fallback from L+ minus G140. DeviceLevelUtils.init supplies it to the strategy. The extra Or in the name matters.

`DeviceLevelUtils.init / isUseSimpleOpenOrCloseAnim / ComputilityConfig.setIsUseSimpleOpenOrCloseAnim`

### G102

**Duration ratio** · rule · 8367, 10841, 11718, 2408, 2372

8367 and 10841 use L+. The later DEX samples use simple open/close. True selects 0.8 and false selects 1.0.

`DeviceLevelUtils.getDeviceLevelTransitionAnimRatio / TransitionAnimDurationHelper`

### G103

**Default animation rate** · rule · 8367, 10841, 11718, 2408, 2372

8367 and 10841 use L, later DEX samples use simple open/close. True gives 2, else F high or G137 gives 0, otherwise 1. Stored preferences can affect the final code.

`DeviceLevelUtils.getDefaultAnimationRate / miui_home_animation_rate`

### G104

**Rate control** · rule · 8367, 10841, 11718, 2408, 2372

Reject F low. Also reject L+ in 8367/10841 or simple open/close in later DEX samples.

`DeviceLevelUtils.supportSetAnimationRate`

### G105

**Wallpaper threshold** · rule · 11718, 2408, 2372

Known level needs ≥ 4. At −1, 11718 returns false. Builds 2408/2372 require L false and a device outside G141.

`ComputilityConfig$WallpaperStrategy / DeviceLevelUtils.isUseWallpaperAnim`

### G106

**Serial events in 5.39** · rule · 10841, 11718

Require > 200 ms after an earlier event in the group. Home IDs 1001/1002 and Recents 7005/7006/7014 are covered.

`StateManagerEventInterceptor.checkAllowSendSerialEvent`

### G107

**Serial events in 6/7** · rule · 2408, 2372

Below 5 including −1 require > 300 ms. Otherwise require > 200 ms. The timed branch updates the timestamp even on rejection. isHomeClickRunning can exit earlier. Added Home 2025/2022 and Recents 7004.

`StateManagerEventInterceptor.checkAllowSendSerialEvent / <init>`

### G108

**Fast Launch in 5.39** · rule · 10841, 11718

Check Android ≥ 14, framework quick start, L and A. Build 11718 adds SF and international-build checks. Target restrictions remain.

`FastLaunchUtils$Companion.isSupportFastLaunch`

### G109

**Fast Launch in 6/7** · rule · 2408, 2372

Require a view, Android ≥ 14 and persist.sys.hyper_transition. Q17 bypasses L. Q17 or SF on a non-international build can bypass A. Target and window state still matter.

`FastLaunchUtils$Companion.isSupportFastLaunch / DeviceConfigs.<clinit>`

### G110

**SF property** · rule · 2408, 2372

persist.miui.home_sf_anim 0 or false rejects. 1 or true asks isSystemSupported. Other inputs select automatic mode.

`SfAnimCapability$Companion.isSceneSupport`

### G111

**Automatic SF** · rule · 2408, 2372

Require Android ≥ 15. Exclude mondrian, marble, emerald, pearl, sea, obsidian, charoite. Phones with A false fail this branch. Check middle F outside Lite/Middle and G137, or Q17, plus system support.

`SfAnimCapability$Companion.isSceneSupport / isMiddleLevelSfAnim`

### G112

**SF layers and big icons** · rule · 2408, 2372

Multi-layer requires shouldUseSfAnim and A false. Big icons require shouldUseSfAnim and the corresponding system API.

`SfAnimCapability.<clinit>`

### G113

**Unconfirmed SF list** · trace · 2408, 2372

The high-level exclusion field contains nezha, popsicle, pudding, pandora, annibale and myron. No field read observed in the two samples.

`SfAnimCapability.<clinit>`

### G114

**Interruptions** · rule · 2408, 2372

Horizontal interruption needs persist.sys.interruption_anim and A false. Landscape breakability needs a non-folding device and A false.

`DeviceConfigs.isSupportHorizontalInterrupt / DeviceConfig.isSupportLandscapeBreakable`

### G115

**Callbacks and reuse** · rule · 2408, 2372

Check ro.miui.shell_anim_enable_fcb, persist.sys.hyper_transition_v ≥ 2 and persist.miui.home_reuse_leash separately.

`WindowTransitionCallbackHelper / RemoteAnimationFinishCallbackManager`

### G116

**Pre-start and status bar** · input · 2408, 2372

Touch-down reads persist.sys.prestart.proc, bar follow reads persist.hyper.barfollow_anim, and the island helper checks persist.sys.feature.island.

`PreLaunchAppUtil / DeviceConfigs / DynamicIslandAnimInterruptHelper · <clinit>`

### G117

**Gesture speed** · rule · 2408, 2372

A positive persist.sys.gesture_anim_magic_speed overrides the default. SpringParamsProvider parses persist.miui.home_ms as a float with default 1.

`Utilities.getGestureAnimMagicSpeed / SpringParamsProvider$Companion.generateSpringBundlesByAnimType`

### G118

**Gesture priority thread** · rule · 2408, 2372

For an excluded digest, F high/middle or G137, return false on Android ≥ 12 with RT enabled. Other cases return true.

`CommonRecentAndGestUtils.isUseGesturePriorityThread / BoostRtHelper.isSchedRTDisabled`

### G119

**Transaction queue** · rule · 2408, 2372

Share for high F or for an argument in TRANSACTION_QUEUE_SHARE.

`PhoneDeviceUtils.shouldShareTransactionQueue`

## Recents in the DEX builds

### G120

**Two Recents layouts** · rule · 8367, 10841, 11718

The setting exists but the factory creates horizontal for 1 and vertical otherwise.

`TaskStackViewLayoutStyle.create`

### G121

**Stack chooser** · rule · 2408, 2372

MIUIX Computility ≥ 5 and both fold flags false are required. LauncherProvider repeats the test for the option count.

`RecentsLayoutUtil.isSupportStackLayout / LauncherProvider.call`

### G122

**Layout factory** · rule · 2408, 2372

Lite V2 selects horizontal. The usual path reads Settings.Global. The factory accepts 2 stacked, 1 horizontal, otherwise vertical without repeating the tier test.

`TaskStackViewLayoutStyle.create / task_stack_view_layout_style`

### G123

**Lock in 6/7** · rule · 2408, 2372

On Android ≥ 13, Lite or Middle denies locking. Both builds require SDK 34 or newer.

`recents.Utilities.canLockTaskView`

### G124

**Task menu on Android 13+** · rule · 2408, 2372

Outside KDDI and SoftBank, any of World Circulate, screen pinning, task lock, multi-window or small window can qualify.

`RecentMenuView.isUseAndroidTShowTaskMenu / canShowTaskMenuForT / isJapanOperators`

### G125

**Alternate task menu** · rule · 2408, 2372

Outside the Android T path, phones and folds check cannong or absence of low memory. Other devices check multi-window or small window.

`TaskView.canShowTaskMenu`

### G126

**Old split-screen branch** · SDK limit · 8367, 10841, 11718, 2408, 2372

Android ≥ 13 delegates to reflectSystemSupportSplitWindow. Only 8367 can reach the older phone RAM path on a supported Android 11/12 host in this set.

`DeviceConfig.checkIsSupportSplitWindow`

## Power, blur and Home in the DEX builds

### G127

**Power saver** · SDK limit · 8367, 10841, 11718, 2408, 2372

The helper returns false from Android 9. All five DEX samples require API ≥ 30. The later PowerManager code cannot decide this path on supported hosts.

`Utilities / AbstractFloatingView.isPowerSaverPreventingAnimation`

### G128

**Three-layer exclusion** · rule · 10841, 11718, 2408, 2372

The independent background blur decision is followed by the G138 exclusion list.

`BlurUtilities.isThreeLayerBlurSupported / <clinit>`

### G129

**Legacy Recents blur** · rule · 2408, 2372

Multi-window or existing three-layer blur returns NO here. The complete/dev branch can return SIMPLE from Android 12. The last branch selects NO for A and SIMPLE otherwise.

`BlurUtils.getBlurType`

### G130

**MIUIX Hyper Material** · rule · 2408, 2372

Require blur and HyperMaterialUtils version ≥ 4. The helper reads advanced_visual_release and the background blur support, version and default properties.

`MiuixMaterialBlurUtilities.isSupportHyperMaterialBlur / HyperMaterialUtils.<clinit>`

### G131

**Folder opening** · rule · 2408, 2372

isUserBlurWhenOpenFolder checks F high directly. G137 does not exempt this test.

`BlurUtils.isUserBlurWhenOpenFolder`

### G132

**Complete animation feature** · rule · 8367, 10841, 11718, 2408, 2372

MiuiFeatureUtils defaults feature_complete_animation to true. Uninstall calls it in all five samples. Builds 8367 through 11718 also call it in startLoadingAnim.

`DeviceConfig.isSupportCompleteAnimation / UninstallDialog / UninstallDialogWrapper`

### G133

**Icon labels** · rule · 2408, 2372

No-word availability needs MIUI ≥ 13 outside Lite/Middle. Animating the label change separately checks F high.

`NoWordSettingHelperKt.isNoWordAvailable / DragViewAnimation.isShowOrHideTitleWithAnim`

### G134

**Global search** · rule · 2408, 2372

Levels 4–6 qualify for FinderGlobalSearchUtil.isAdvanceDevice. At −1 use FinderController.isHighEndDevice.

`FinderGlobalSearchUtil.isAdvanceDevice`

### G135

**14T gesture area** · trace · 8367

The degas digest matches NavStubView.SPECIAL_HOT_SPACE_DEVICES and GestureStubView.SPECIAL_GESTURE_STUB_SIZE_DEVICES. These affect the gesture target.

`NavStubView / GestureStubView`

### G136

**14T download progress** · rule · 2408, 2372

degas matches MTK_ADD_DEVICES for hardware beginning with mt. The MAML progress icon still needs F high and Android ≥ 10.

`DeviceLevelUtils.supportDownloadAnimationDevice / needMamlProgressIcon`

## Device lists and digests

### G137

**F exemptions** · list · 8367, 10841, 11718, 2408, 2372, 1383

`polaris`, `dipper`, `equuleus`, `perseus`, `ursa`, `monet`, `monetin`, `vangogh`, `cezanne`, `atom`, `bomb`, `duchamp`, `yuechu`, `peridot`

`DeviceLevelUtils / BlurUtilities / ComputilityConfig · Dart pool and Rust relocation tables`

### G138

**Three-layer exclusions** · list · 10841, 11718, 2408, 2372, 1383

`chenfeng`, `peridot`, `thor`, `unicorn`, `mayfly`, `diting`, `mondrian`, `zizhan`

`DeviceLevelUtils / BlurUtilities / ComputilityConfig · Dart pool and Rust relocation tables`

### G139

**Simple open/close devices** · list · 11718, 2408, 2372

Level 1 or spring, breeze, sky, light

`DeviceLevelUtils / BlurUtilities / ComputilityConfig · Dart pool and Rust relocation tables`

### G140

**Fallback exclusions** · list · 2408, 2372, 1383

`beryl`, `citrine`, `tanzanite`

`DeviceLevelUtils / BlurUtilities / ComputilityConfig · Dart pool and Rust relocation tables`

### G141

**Wallpaper fallback exclusions** · list · 2408, 2372, 1383

`malachite`, `amethyst`

`DeviceLevelUtils / BlurUtilities / ComputilityConfig · Dart pool and Rust relocation tables`

### G142

**Force A digest** · list · 1383

`c8c8baf7151457f272e578a779d93290`

`D · PP 0x8e10`

### G143

**Low device digests** · list · 1383

`4bb6777bb903cae3166e826932f7fe94`, `be8c477aab1c04b4a9b7640633f62bee`, `74c9687238a05332b9c4e1129340f281`, `06cfcadd99933d42bf1f7ba542f799b9`, `9c6713ee9b81fc23f9c2ed117f44a471`, `533c5ba8368075db8f6ef201546bd71a`, `cd13b6a6af66fb774faa589a9d18f906`

`D · PP 0xdf50`

### G144

**Additional L+ digest** · list · 1383

`bd9059497b4af2bb913a8522747af2de`

`D · PP 0x473d8`

### G145

**QCOM download exclusion 1** · list · 1383

`550a6aee24871befa055ffd52f92eba9`

`D · PP 0x60fd8`

### G146

**QCOM download exclusion 2** · list · 1383

`1cacf8ccb61cb3325bf40e6ecbe919e3`

`D · PP 0x60fe0`
