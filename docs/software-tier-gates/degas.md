# Xiaomi 14T on HyperOS 4 · Why can two phones animate differently?

[Tiếng Việt](degas.vi.md) · [Software Tier Gates](README.md) · [14T history](../devices/xiaomi-14t.md) · [Sources and hashes](../../data/software-tier-gates/degas/sources.tsv) · [ARM64 sites](../../data/software-tier-gates/degas/arm64-1383.tsv)

**2 January 2027 · Xiaomi 14T Global (`degas`), Dimensity 8300-Ultra (`mt6897`), Android 17 / API 37.** The owner reports raising Computility V2 CPU/GPU/device levels from `2/2/2` to `4/4/4`. Recordings show Zalith Launcher rotating as it changes size, including with two floating windows. A separate screenshot shows Stack selected. In Launcher 1383, both eligibility checks read the **V2 device level**. Level 3 clears both thresholds. Home blur has separate controls.

## Why the impact is serious

**Project assessment · very high severity for UI consistency and preference retention.** A single device rating affects both the transition into a landscape app and the availability of a Recents layout. When the rating drops below the threshold, Launcher can overwrite the saved layout. Restoring eligibility can leave the user having to select Stack again. Matching model names and HyperOS numbers alone make a poor control for this behavior.

The potential reach is broad. Both comparisons in 1383 use a shared device rating without a `degas`-specific denylist. Distributing the same logic in Launcher updates would make every model running this path with D below 3 fail these checks. Phones that previously offered Stack also risk losing a saved preference. **The number of models that actually lost a feature is unknown.** Only the 14T falls below the threshold in the four ROM configurations below. This sample cannot establish prevalence across Xiaomi's product line.

## What the recordings establish

### 1. Where do the two phones differ?

The roughly 15-second [TikTok comparison “same phone, different runtime”](https://www.tiktok.com/@howtoputpictureon/video/7726163693360221492) cuts between two phones presented as Xiaomi 14Ts. Watch the **icons and widgets behind the shrinking window**. Parts of the wallpaper already look soft.

| Approximate time | Visible evidence |
| --- | --- |
| 0–4 s, first phone | As Phone and Messages shrink, individual icons, folder names and clock digits remain legible. About phone shows 4.0.2.0. |
| 5–11 s, second phone | During the Android 17 Easter egg and Weather transitions, the foreground remains distinct while the Home icon grid blurs strongly. The icons sharpen again at rest. |
| 11–15 s | About phone on the second device shows Xiaomi 14T, `4.0.2.0.XNEMIXM.D02` and Android 17. |

The edit establishes a visible difference in transition blur. The apps and Home layouts differ. The first phone's exact Launcher, V2 values and blur settings are unknown. Assigning it D = 2 or comparing frame rates from this edit would exceed the evidence. The edit also does not establish that the second phone already had the V2 values reported for the Zalith clips.

In 1383, [G043–G046](../launcher/catalog.md#g043) distinguish `persist.sys.background_blur_supported`, `secure/background_blur_enable`, three-layer eligibility and window blur. [G067–G071](../launcher/catalog.md#g067) cover material capability and `material_style`. Visible blur alone identifies neither Soft Glass nor landscape rotation eligibility.

### 2. What rotates during a landscape launch?

Both original recordings show rotation under the owner's reported configuration. Times start at the beginning of each file. There is no matched D = 2 recording in this pair.

| Source | Time | Observation |
| --- | --- | --- |
| S · `1000164960.mp4` | 2.01–2.35 s | The Zalith dialog stays inside a shrinking and turning window. The Home grid remains upright. No floating windows are present. |
| S | 2.51–3.01 s | The window expands, contracts and expands again as the gesture reverses. |
| S | 5.18–5.52 s | At 5.354 s the Z icon has reappeared and is still tilted. It settles upright in its cell. |
| L · `1000164959.mp4` | 5.95–6.45 s | At 6.202 s Zalith is near a quarter turn, the player and Instagram windows have tilted less and Home is upright. A single rigid rotation of the display cannot explain those simultaneous orientations. |
| L | 14.012 s | About phone shows Xiaomi 14T, `4.0.2.0.XNEMIXM.D02` and Android 17 `CP2A.260605.016`. |

### 3. How far was Stack verified?

Capture R shows **Arrange items in Recents** with Vertically, Horizontally and Stack. A blue border and label mark **Stack as selected**. The floating windows in L are separate from Recents cards. Neither scrolling through the stack nor a live write from 2 to 1 was captured.

## Two checks in the same APK

`OS4.0.2.0.XNEMIXM` ships [MiuiHome 8.01.03.348](../../data/roms/bundled-launchers.tsv). The reported installed version of `com.miui.home` is `RELEASE-8.01.03.1383-261207-12101349-R`, version code `801031383`. The examined 1383 APK matches the [catalog SHA-256](../../data/launcher/builds.tsv). No APK hash was collected directly from the recorded handset.

**D** denotes the device rating read at Launcher initialization from `persist.sys.computilityV2.devicelevel`. Rust reads the key at `0x26964d` in `libapp_launcher.so` and preserves only 1–4, mapping other values to −1. In `libapp.so`, `DeviceLevelV2.initialize` stores that rating at `+0x13` at `0x1f5bc8c`. The V2 runtime API result occupies `+0x1f` separately. See [G010–G011](../launcher/catalog.md#g010). The V2 version is `2026`. Neither the V1 CPU/GPU pair nor the legacy `deviceLevelList` supplies D at these checks.

| Decision in 1383 | Site in `libapp.so` | Result |
| --- | --- | --- |
| [G041 · Landscape rotation](../launcher/catalog.md#g041) | `isLandscapeAppRotationEnabled` at `0xa5b110`, `CMP X1, #3` at `0xa5b160`, `CSEL GE` at `0xa5b16c` | D = 3 or 4 passes. Home and task orientation and transition context still matter. |
| [G028 · Stack](../launcher/catalog.md#g028) | `supportsStackStyle` calls `isHighOrAbove` at `0xa7d798`, compares to 3 at `0xa7d81c` and selects on GE at `0xa7d828` | Same threshold, then phone or Q18. The 14T follows the phone path. [Lite](../launcher/catalog.md#g029) has a separate policy. |

| V2 CPU / GPU / D | Rotation rating check | Stack rating check | Basis |
| --- | --- | --- | --- |
| 2 / 2 / 2 | Fail | Fail | Apply 1383 to shipped 14T values |
| 4 / 4 / 2 | Fail | Fail | Code prediction if D stays at 2 |
| 2 / 2 / 3 | Pass | Pass | Code prediction if D stays at 3 |
| 3 / 3 / 3 | Pass | Pass | Code prediction |
| 4 / 4 / 4 | Pass | Pass | Owner-reported input, both outcomes visible |

Changing all three values together cannot isolate them experimentally. The two reads of the same field identify the deciding variable at these sites. No independent D = 3 trial on the 14T was supplied. Passing the same checks does not guarantee identical rendering at 3 and 4.

### From the device rating to the rotation angle

Four `FolmeAnimationDriver` sites call `_updateAnimationPropertiesRotationEnabled` at `0x1ba0a84`. They cover opening (`startPush`, `0x1b98b30`), returning Home (`startPop`, `0x1f880c0`), reversing an open (`reversePushToPop`, `0x1bac3cc`) and reversing a close (`reversePopToPush`, `0x1bada78`).

1. The call at `0x1ba0ac8` reaches `isHeroRotationAnimationEnabled`, which checks G041 at `0x1ba10d0` and returns early on failure. The update path stores the rotation flag at offset 115.
2. With the flag off, `_updateAnimationProperties` sets the surface and icon angles to zero at `0x1b95770` and `0x1b957ec`. With it on, calls at `0x1b95768` and `0x1b957e4` calculate the two angles separately. One pair of branches uses factors `1 − p` and `p` for a common progress input. The app can still open in landscape when the rotating icon transition is disabled.
3. `SmallWindowCropAnimation._startFollowAnim` calculates bounds and angle separately at `0x1f9fb0c` and `0x1f9fbb8`. When G041 fails, these helpers preserve the input bounds and return zero degrees. The enabled path computes a target in 90° increments. `TopWindowCropController.setTargetParams` checks G041 twice.
4. `sfRotationAnimationEnabled` calls G041 and overwrites the result with false at `0xa5b100`. The name alone does not assign the effect to SurfaceFlinger. These are static call paths. The recordings contain no per-call execution trace.

### Why can the previous Stack selection stay lost?

`task_stack_view_layout_style = 2` selects **Stack**. `devicelevel = 2` means **Mid**. In the ordinary phone path, `_normalizeTaskStackViewLayoutStyle` checks support at `0x1ccb320`. An unsupported selection of 2 can cause `Settings.putInt` at `0x1ccb37c` to write 1 (Horizontally). Read D and the selection independently to distinguish losing eligibility from losing the stored choice.

The owner describes D = 2 as looking like HyperOS 3.1. In reference APK 2408, `isSupportLandscapeBreakable` checks fold status and simple animation. `isSupportHorizontalInterrupt` also uses a separate interruption flag. The older Stack chooser tests MIUIX Computility ≥ 5 and two fold flags. See [G114](../launcher/catalog.md#g114) and [G121–G122](../launcher/catalog.md#g121). The reported visual resemblance does not establish reuse of 3.1 code in 1383.

## Compare ROMs and reproduce

| Device | ROM | V1 CPU/GPU | V2 CPU/GPU/D | Only the D check in 1383 |
| --- | --- | --- | --- | --- |
| Xiaomi 14T | `OS4.0.2.0.XNEMIXM` | 4/4 | 2/2/2 | Fail |
| Xiaomi 14T Pro | `OS4.0.2.0.XNNEUXM` | 5/5 | 3/3/3 | Pass |
| Xiaomi 17T | `OS4.0.8.0.XPTMIXM` | 4/4 | 3/3/3 | Pass |
| Xiaomi 17 | `OS4.0.6.0.XPCMIXM` | 6/6 | 4/4/4 | Pass |

The [property index](../../data/software-tier-gates/properties.tsv) covers the 14T, 14T Pro and 17. The 17T values come from archived report C, sections 02 and 05. Both the 14T and 17T have `hyper_transition=true` and `hyper_transition_v=2`. The 14T's bundled 348 compares Stack against 3 at `0xa073e0`. Report C identifies the corresponding comparison in the 17T's 9258 at `0xa33628` by code matching. The 1383 rotation addresses do not establish rotation behavior on either bundled APK.

Run from the repository root with Python 3.11 or later. The first command checks a locally supplied APK. The second reads state from an authorized ADB device.

```sh
python3 tools/check_degas_1383.py /path/to/MiuiHome-1383.apk
bash tools/collect-14t.sh
```

For each model record ROM, Launcher, V1, all three V2 fields, blur and layout before and after an update. Hold the app, Home orientation, gestures and animation speed constant. Record a complete open, a reversal, then a repeat with floating windows. Check both the chooser and actual Recents layout. In a controlled trial compare D = 2, 3 and 4 after Launcher has read the new state. Record any other values that change with D. The collector needs no root access.

[Offline verification](../../data/software-tier-gates/degas/README.md) · [Checker](../../tools/check_degas_1383.py) · [V1, V2 and Folme](../framework/device-levels.md) · [SurfaceFlinger](surfaceflinger.md#what-changes-between-releases)
