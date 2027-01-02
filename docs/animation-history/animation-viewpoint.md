# Animation Viewpoint

[Animation History](README.md) · [Tiếng Việt](animation-viewpoint.vi.md) · [95 builds](../../data/animation-history/viewpoint/roms.tsv) · [Reproduction](#reproduce-the-comparison)

[Try the modification on tapas Global 208](../../xiaomi%20modified/animation/animation%20viewpoint/README.md)

**The Redmi Note 11S changes direction.** On the sampled MIUI 13 Android 12 builds the app grows into place. Early MIUI 14 builds slide it upward and fade it in. Later MIUI 14 builds start larger than the screen and shrink toward the center. All eight sampled Global HyperOS 1 builds retain that last resource.

Here **Animation Viewpoint** is the project's name for the motion of an already open, full-screen app as Keyguard goes away. Leave an app in front, lock the phone and unlock back into that app. Returning to Home, launching from an icon, fingerprint graphics and wallpaper motion exercise other surfaces.

## The fleur exception

Of **95 stock OTA builds across 10 codenames**, 22 contain the same shrinking `res/anim/lock_screen_behind_enter_subtle.xml`. **All 22 belong to `fleur`**, the firmware family shared by Redmi Note 11S and POCO M4 Pro 4G. The unit of comparison is the codename. This result cannot establish exclusivity to a single retail model or to the entire Xiaomi catalog.

| Contents of `_subtle.xml` | Builds | What moves on this XML path |
| --- | ---: | --- |
| Centered shrink | 22 | Both axes start at 109.99755859375% and reach 100% over 300 ms. |
| Centered growth | 46 | Both axes start near 95% and reach 100% over 300 ms. |
| Slide and fade | 23 | Y starts about 5% of the parent height below the final position. Alpha rises from 0 to 1. Both start after 80 ms and run for 233 ms. |
| File absent | 4 | The four MIUI 9 and 10 samples use older selection paths. |

These are **resource counts**. A remote animation, transition flags or a runtime override can change what appears. See [the resource matrix](../../data/animation-history/viewpoint/resources.tsv) and [the SystemUI counterexample](#when-systemui-controls-the-surface).

### Where the change first appears

Three May 2023 Android 13 builds still slide. The first shrink in the sample is the Turkish build dated **2 June 2023 UTC**. It precedes the first sampled Global shrink by 40 days. Dates are OTA `post-timestamp` values, independent of publication or rollout dates.

| Region | Last sampled slide on Android 13 | Earliest sampled shrink | UTC build date | Shrink builds |
| --- | --- | --- | --- | ---: |
| Turkey | No earlier sample | `V14.0.1.0.TKETRXM` | 2023-06-02 | 2 |
| Russia | No earlier sample | `V14.0.1.0.TKERUXM` | 2023-06-06 | 2 |
| India | No earlier sample | `V14.0.3.0.TKEINXM` | 2023-06-20 | 2 |
| Indonesia | No earlier sample | `V14.0.2.0.TKEIDXM` | 2023-06-27 | 1 |
| Taiwan | No earlier sample | `V14.0.1.0.TKETWXM` | 2023-06-30 | 1 |
| EEA | `V14.0.3.0.TKEEUXM` · May 22 | `V14.0.4.0.TKEEUXM` | 2023-07-05 | 3 |
| Global | `V14.0.3.0.TKEMIXM` · May 25 | `V14.0.4.0.TKEMIXM` | 2023-07-12 | 11 |

On Global, 14.0.4, 14.0.5, 14.0.6 and eight HyperOS 1 samples through `OS1.0.9.0.TKEMIXM` (2024-12-06) share the same binary XML digest, `150613a2fb91ada55c5f0936e61383d6d446781ea317fcddbd876284750af55a`. Seven regions and about 18 months of builds establish persistence. They leave design intent and source-code ancestry unresolved.

### What changed inside the ROM

Compare Global `V14.0.3.0.TKEMIXM` with `V14.0.4.0.TKEMIXM`. Only **one of nine** inspected `lock_screen_*.xml` members changes. The two `TransitionAnimation` selectors have matching resolved instruction listings across these builds. Both request `0x010a006f` for the subtle case. The file behind that ID switches from slide and fade to centered shrink.

A second comparison holds the OS family and Android version constant across devices.

| HyperOS 1 · Android 13 Global | Redmi Note 11S · `fleur` | Redmi Note 11 · `spes` |
| --- | --- | --- |
| Build | `OS1.0.9.0.TKEMIXM` | `OS1.0.8.0.TGCMIXM` |
| Shipped `persist.wm.enable_remote_keyguard_animation` | 0 | 0 |
| `KeyguardViewMediatorInjector.doKeyguardGoingAway` · DEX code offset | `0x3b299c` | `0x3b2580` |
| `TransitionAnimation.createHiddenByKeyguardExit` · DEX code offset | `0x420534` | `0x5219c8` |
| Subtle ID at instruction `+000c` | `0x010a006f` | `0x010a006f` |
| Start → end, X and Y | 109.99755859375% → 100% | ≈95% → 100% |
| Center and XML duration | 50% / 50%, 300 ms | 50% / 50%, 300 ms |

The [18 selected SystemUI methods](../../data/animation-history/viewpoint/methods.tsv) match by descriptor and resolved-listing hash. Their containing DEX digests differ. In `services.jar` the two checked `KeyguardController` methods match. In `framework.jar` the resource selection agrees, but `spes` additionally calls `AnimationSet.setHasRoundedCorners(true)` at `+0020` after loading the set. The scale direction comes from the XML. The extra call concerns corner treatment.

On the local path, `KeyguardViewMediatorInjector` sends 8 for the foreground app and 2 for Home. In both HyperOS 1 builds `convertTransitFlags` initializes its result to `0x100` and preserves bit 8, so an input of 8 yields `0x108`. In `loadKeyguardExitAnimation` bit 2 returns null. Bit 1 selects a shade fade before bit 8 can select `_subtle`. These are masks. A literal search for 0.95 in SystemUI can find a different path.

## Reading the scale exactly

The [typed values](../../data/animation-history/viewpoint/values.tsv) come from the decompressed binary XML. The decimal output of an XML printer can differ from the fraction encoded in the file.

| Source | Attribute | Data word | Exact percentage | Androguard 4.1.3 display |
| --- | --- | --- | ---: | ---: |
| `fleur` shrinking `_subtle` | `fromXScale` and `fromYScale` | `0x008ccc20` | 109.99755859375% | 109.997568% |
| `spes` growing `_subtle` | Both start scales | `0x79999a30` | 95.00000476837158203125% | 95.000007% |
| Mi 9 `_scale` | Both start scales | `0x00999920` | 119.9981689453125% | 119.998179% |
| Mi 8 `lock_screen_behind_enter.xml` | `fromYDelta` | `0x008ccc21` | 109.99755859375%p | 109.997568%p |
| Centered XML scales | `pivotX` and `pivotY` | `0x40000030` | 50% | 50.000001% |

For Android `TYPE_FRACTION`, bits 8–31 hold a signed mantissa, bits 4–5 choose a binary divisor and the low nibble selects the unit. For `0x008ccc20` the calculation is `36044 × 100 / 32768 = 109.99755859375`. Changing the low nibble to 1 means parent-relative units. The Mi 8 example translates by a fraction of the **parent height**. It does not resize the app.

“110%” is convenient shorthand. Neither the extra decimal digits nor the printer's rounded multiplier establishes the original source literal. The Mi 9 and `fleur` starts differ by **10.0006103515625 percentage points**. The latter has about half the excursion above 100% and runs 100 ms less. Shared direction alone cannot establish inheritance.

## Before subtle

| Global build · UTC | Evidence from the older path |
| --- | --- |
| Mi 6 · `sagit` · `V9.0.1.0.NCAMIEI` · 2017-10-23 | `MiuiKeyguardViewMediator.handleHide` leads to `hide()` and `setVisibility(8)` on the host. Here 8 means `GONE`. A separate framework path can translate vertically. |
| Mi 8 · `dipper` · `V9.5.13.0.OEAMIFA` · 2018-07-13 | `KeyguardCompatibilityHelperForN.keyguardGoingAway()` sends 2. The flag survives conversion and `AppTransition` returns null for this window animation. |
| Mi 9 · `cepheus` · `V10.2.3.0.PFAMIXM` · 2019-03-09 | Earliest eligible centered shrink found in the sample. Fast in-display fingerprint unlock outside Doze can reach `_scale.xml`, about 120% → 100% over 400 ms. |
| Redmi Note 8 Pro · `begonia` · `V10.4.1.0.PGGMIXM` · 2019-09-20 | Same scale XML. The ordinary rear-fingerprint path sends 2. The inspected system and vendor properties supplied no enabling value for `gxzw_property`. |

On Mi 9, `ro.hardware.fp.fod=true` and the base `config_displayBlanksAfterDoze=false` support the fast path in `MiuiGxzwManager`. After an eligible authentication, mode 1 during Doze sends 2. Mode 2 outside Doze sends 8 through `preHideKeyguard()`. The ordinary path sends 2. Doze here refers to the code's `isDozing()` test.

Android 9 on these two devices only forwards bits 1, 2 and 4. **8 becomes 0**. If WindowManager runs the entering app transition, `PhoneWindowManager.createHiddenByKeyguardExitForAppWindow` can load `0x010a005b` and set the cubic ease-out interpolator. Both MIUI 9 samples lack `_scale`. The two MIUI 10 samples and **all 91 later builds** share the same [`_scale` hash](../../data/animation-history/viewpoint/members.tsv). It cannot identify the distinctive `fleur` effect.

## Parallel Android branches

`rosemary` (Redmi Note 10S) already carries the slide and fade on `V12.5.2.0.RKLMIXM`, 2021-04-06. The earliest sampled growth resource on Android 12 is `V13.0.2.4.SKLMIXM` on 2022-05-09, followed by `spes` `V13.0.2.0.SGCMIXM` on June 21 and `fleur` `V13.0.5.0.SKEMIXM` on July 12.

On **2022-06-21**, two `spes` Global MIUI 13 OTAs illustrate why a release label alone fails. The Android 11 build `V13.0.15.0.RGCMIXM` at 10:28 UTC slides and fades. The Android 12 build at 15:21 UTC grows from 95%. On Android 13, `rosemary` returns to the slide, `spes` keeps the growth and `fleur` eventually reverses direction.

## When SystemUI controls the surface

On POCO X5 Pro 5G (`redwood`), compare `OS1.0.15.0.UMSMIXM` and `OS2.0.3.0.UMSMIXM`. Both use Android 14, the same 95% subtle XML and the same checked framework selection logic. The local resource ID here is `0x010a006d`. The decisive change is in SystemUI.

| Remote path | HyperOS 1 | HyperOS 2 |
| --- | --- | --- |
| `KeyguardViewMediator$6.onAnimationStart` | `0x46868c` | `0x472094` |
| Completion | `+0005` finishes the callback before `+0013` starts Keyguard exit. | `+000a` checks Launcher. Only that branch finishes early at `+0010`. |
| Foreground app | No separate `doUnLockAppAnima` found. | With one eligible non-Launcher target and a callback, `onUpdate` at `0x46f738` applies the app transform. |

All **six** sampled HyperOS 1 Android 14 builds across `redwood`, `tapas` (Redmi Note 12 4G) and `degas` (Xiaomi 14T) finish early. Both the legacy and Shell registrations refer to the exit runner. This agrees with reports of a missing app transition while Keyguard itself still exits. Coverage is limited to those builds.

HyperOS 2 on Android 14 and 15 uses Folme to drive scale and alpha separately. The update computes approximately `0.95 + 0.05 × windowScaleAnim` around the center and applies a matrix and alpha to the surface. XML duration cannot time this path. On `degas` `OS3.0.3.0.WNEMIXM` and `OS4.0.2.0.XNEMIXM` the update lives in `KeyguardUnlockAnimationControllerExtKt`. The analyzed app branch starts near 95% when `mBiometricUnlockInScreenOff && !mBiometricFullAodUnlockInScreenOff`, otherwise near 97%, and ends at 100%.

## Reproduce the comparison

Run from the project root with Python 3.11 or later. The first command checks the tables offline. The second compares all matching XML names and full SHA-256 digests against a local, unmodified `framework-res.apk`. The optional third command also reads Android typed values with Androguard 4.1.3 installed.

```sh
python3 tools/viewpoint.py
python3 tools/viewpoint.py /path/to/framework-res.apk --build OS1.0.9.0.TKEMIXM
python3 tools/viewpoint.py /path/to/framework-res.apk --build OS1.0.9.0.TKEMIXM --decode
```

Omit `--build` to inspect a new sample. A match identifies the XML set shared by multiple builds. Verify the OTA fingerprint independently. For binary locations, digest scopes and acquisition methods see the [data guide](../../data/animation-history/viewpoint/README.md).

For a live test record the full build fingerprint, unlock method, AOD and screen state, animation settings and active overlays. Read `adb shell getprop persist.wm.enable_remote_keyguard_animation` separately from [shipped declarations](../../data/animation-history/viewpoint/properties.tsv). An empty result differs from 0. Repeat the unlock with a stationary full-screen app, then with Home as a control. Compare a fixed pair of landmarks inside the app. Their separation increases during growth, decreases during shrink and stays constant during pure translation. A layer trace can distinguish the app surface from wallpaper and Keyguard. The published results are static and contain no frame measurements.
