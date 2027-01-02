# Redmi Note 12 4G • Why an app can open from its icon and close somewhere else

[Tiếng Việt](tapas.vi.md) · [Software Tier Gates](README.md) · [Evidence and reproduction](../../data/software-tier-gates/tapas/README.md) · [Animation](animation.md)

**2 January 2027 · One physical Redmi Note 12 4G (tapas), 4 GB RAM, 128 GB storage, Snapdragon 685, Global OS2.0.208.0.VMTMIXM, Android 15 / API 35.** The owner used HyperUnlocked, gesture navigation and the system Home for user 0. Phone observations below all come from this Redmi, including the runs with the Xiaomi 14T Launcher. The other phones are firmware references.

**What worked.** Home icons flew into place on unlock after a scoped change on 11727. On 11770, a separate intervention restored opening from an icon. **What failed.** Four later Home gestures in the `pace` run lost their target. A separate experiment with `multi` sometimes left the owner unable to exit an app after rapid A → B → C. Treat that configuration as unsafe for daily use. No trial APKs are distributed. [Build and deploy Tapas Kitchen](../../tools/tapas-kitchen/README.md) for four reduced profiles. The new source revision has not run on a physical phone.

## What the phone reported

The owner enabled **Screenshot Blur**. The notification shade and Control Center had a blurred backdrop, missing dark backgrounds behind notifications and inactive tiles, and visible text and controls. Blue active tiles remained. The owner described the background as static. A still image cannot establish its refresh behavior, nor whether the missing backgrounds have the same cause. A controlled comparison with the option off is missing. This SystemUI setting is separate from the task screenshot used by some Launcher transitions.

| Input | Shipped in tapas 208 | Phone with HyperUnlocked |
| --- | --- | --- |
| `ro.config.low_ram.threshold_gb` | 8 | 0 |
| `ro.config.low_ram.middle.threshold_gb` | Not found in the inspected props | 0 |
| `persist.sys.hyper_transition` / `_v` | true / 2 | true / 3 |
| Computility CPU / GPU properties | 1 / 1 | 6 / 6 |
| Launcher observations | See [the ROM table](../../data/software-tier-gates/tapas/roms.json) | `sDeviceLevel=1`, CPU/GPU 2/2, Folme 2, Computility 6 (2025) |

The [live readings](../../data/software-tier-gates/tapas/inputs.tsv) also show `animate_settings_status=null` and `miui_home_animation_rate=0`. An absent setting does not establish a disabled effect. The installed HyperUnlocked version was not recorded. Its [reference configuration](https://github.com/ukriu/HyperUnlocked/blob/cec73a281ebca9b52badbbe15f8847b240e725b5/module/all.prop) is a comparison point.

In the three sampled `miui-framework.jar` files (tapas 208, degas 208 and houji 205), `miui.os.Build.getDeviceLevelForAnimation` compares `TOTAL_RAM` to 4 and 8. At most 4 gives 1, over 4 through 8 gives 2, above 8 gives 3. The test uses neither free RAM nor storage capacity. Launcher also checks a device list. Low, Lite and Middle are separate reasons to reject a path. On this handset the RAM threshold alone suffices for Low. The traces do not show an out-of-memory failure.

## From the bundled Launcher to the first experiment

Read the [selected trace](../../data/software-tier-gates/tapas/trace.tsv) in stage order. Times are local device markers. The first block comes from a translating filter. Later blocks retain the selected log messages with process IDs.

1. **Unlock, 00:41.** `UnlockAnimationStateMachine.setPrepare` reached the preparation check twice. The individual show flag was true but the combined predicate failed. `onUserPresent` arrived later. In `Launcher.shouldShowUserPresentAnimation`, +0x04 checks Low/Lite/Special and +0x0a checks the rate. Rate 2 blocks the effect. Normal Home state, workspace readiness, editing and window state also matter. `prepairUserPersentAnimation` and `showPresent` both consult the predicate. The phone implementation exists. This is the Home icon fly-in, distinct from the [Keyguard viewpoint](../animation-history/animation-viewpoint.md).
2. **Tap B while A closes.** At 00:41:26.840 the translated trace records `Icon click another App.`, spring cancel and direct end. Fast Launch is rejected at .898 and a regular `WindowElement` is created at .932. On 11727, `HomeState.onIconClick` can reverse a reusable animation when the same View is tapped. For another icon, `launchIconView` checks a finish callback at +0x28, requests cancellation at +0x4d or +0x61 and can start B directly at +0x72. Only afterwards does `onLauncherStartActivity` test Fast Launch. B opening immediately does not identify the fast path.
3. **Vector scope, 09:37.** The manager did not list Home. The module `dev.xk.tapasmotion` was enabled with no scope records. The operator added `com.miui.home/0` through Vector CLI, verified the row and restarted Home. PID 17475 logged `FAST allowed=true` and `FLY allowed=true` in the lab's `native` mode. The owner saw the fly-in. This mode already had hooks. It is distinct from the pre-hook baseline.
4. **Parallel experiment, 09:40–09:43.** The operator enabled `parallel` in Tapas Motion 1.0.0-lab. The experiment detached the current element from its slot while retaining A for observation. All [nine trials](../../data/software-tier-gates/tapas/parallel.tsv) sampled two running animator objects, first observed 51–182 ms after the probe. Those numbers describe sample timing, not the duration of visual overlap. In the private recording an old icon remained above the next window at 3.011 and 9.248 seconds. The 6.354-second sample is from the same experiment. The owner manually force-stopped Home. PID 4436 restarted in `native` with two optional caller warnings and its hooks ready. The PID change is not evidence of a spontaneous crash.

## Six Global packages, two ways to hand off a window

| Device | Global build | Build date (UTC) | MiuiHome 5.39.40 | Old-element path |
| --- | --- | --- | --- | --- |
| Xiaomi 14 · houji | OS2.0.205.0.VNCMIXM | 2025-10-16 | 11674 | Present |
| Redmi Note 12 4G · tapas | OS2.0.203.0.VMTMIXM | 2025-11-06 | 11707 | Absent |
| tapas | OS2.0.204.0.VMTMIXM | 2025-12-17 | 11718 | Absent |
| Xiaomi 14T · degas | OS2.0.208.0.VNEMIXM | 2025-12-17 | 11770 | Present |
| tapas | OS2.0.208.0.VMTMIXM | 2026-07-20 | 11727 | Absent |
| tapas | OS2.0.210.0.VMTMIXM | 2026-10-22 | 11727 | Absent |

The two 17 December builds expose different implementations on the same Android API. The two 11727 APKs match byte for byte. That result only covers the bundled APK. The lab's 208 build check still excludes 210. All six product files ship transition version 2. Both 2 and 3 satisfy the ≥2 comparison in `WindowTransitionCallbackHelper.isHyperTransitionSupport`.

The [declaration inventory](../../data/software-tier-gates/tapas/roms.json) and [handoff references](../../data/software-tier-gates/tapas/handoff.tsv) show why an eligibility hook alone was insufficient.

- On the two reference Launchers, `StateManager.<clinit>` calculates `ENABLE_MUTI_WINDOWELEMENT` once, using `!isUseSimpleAnim() && !isLowLevelOrLiteDevice()`. The unusual spelling is Xiaomi's. Each gesture still faces additional checks.
- For eligible changes of icon, `launchIconView` queues B and `StateManager.cancelAnim` decides whether A needs full cancellation. `cancelSurfaceAnimOnly` can disable the old listener, transfer a task bitmap to the floating icon and arrange surface completion after a view transaction, with timeout handling.
- `setToOld` tracks the previous element in `windowElementOldList`. The code can reuse a matching element and adjust layer order. A shrinking image can remain visible after the live surface is finished. Two running springs do not prove correct buffer ownership, draw order or cleanup.
- The four Redmi APKs lack this group of declarations. The 11727 experiment skipped cancellation without reproducing the full handoff. The artifacts fit that limitation. A layer trace would be needed to attribute an individual bad frame.

## The 14T Launcher on Redmi firmware

Two early backup attempts failed before replacement. One archive failed validation. Another assumed a `databases` directory existed. Home still reported 11727. The revised procedure enumerated existing paths, staged an archive and checked the pulled copy. The owner later confirmed 11770 was installed as an app update. No complete restore test was recorded. The Redmi framework remained in use.

Without the donor hook the observed window zoomed or faded around the center. The [ten DEX call sites per APK](../../data/software-tier-gates/tapas/geometry.tsv) explain why. All offsets are hexadecimal 16-bit code units from each method's first instruction.

| Method | 11727 | 11770 |
| --- | --- | --- |
| `getOpeningWindowsAnimParams` | 74, 98, 140 | 85, A9, 151 |
| `getQuickOpeningWindowsAnimParams` | 68, 7A, FC | 54, 66, EB |
| `getOpeningWindowsFromElementAnimParams` | 6B, 86 | 6B, 86 |
| `getClosingShortcutIcon` | 1D | 1D |
| `NavStubView.findClosingShortcutIcon` | 0B | 0B |

The first four belong to `WindowAnimParamsProvider`. 11727 calls `isUseSimpleOpenCloseAnim` at all ten sites. Its Computility strategy selects the simpler path at level 1 or for spring, breeze, sky and light. Tapas at 6 passes. 11770 calls `isLowLevelOrLiteDevice` at nine sites and the Special variant at the last. A Low result can produce a centered 92% opening or skip the icon lookup on close. The independent Folme-based `simple=false` can coexist with `low=true`.

| Run on 11770 | Result and limit |
| --- | --- |
| 12:03 · PID 17187 | Six openings had a 172 × 172 start, a target View and `ignoreIcon=false`. Fly checks passed. The excerpt lacks a READY line identifying the exact profile. |
| 12:04 · PID 21222 · v1.1 multi | Initialization hit once, multi and Fast hooks enabled. The owner reported excessive speed only here and inability to exit after rapid A → B → C. The log ends at READY. No failure-time trace identifies which component held the transition. |
| 12:21 · PID 13192 · v1.2 pace | Fast override and multi disabled. Spring setup adjusted for normal open/close. Four missing targets persisted. |
| 12:31 · PID 23052 · v1.2 pair | Multi armed, no Fast override. Low/Lite rejections still appeared. Two dock closes succeeded. B's next Fast check came 1,059 ms after A's close lookup. No evidence of parallel display. The 25-second controller started returning to icon, but the excerpt ends before a fresh READY. |

The v1.1 multi experiment changed Fast Launch, activity options, translucency and multi handling together. In 11770 the fast element can skip a surface check that ordinary elements face. This is a lead for the lockup. The only evidence at failure time is the owner's description. Restarting SystemUI to recover cannot establish it caused the stall.

## Why the destination changes

`ICON_CLOSE_NAV target=false` records a null return from `NavStubView.findClosingShortcutIcon` **before spring tuning**. Both outcomes had `bypass=1`. The hook intercepted the Low/Lite call once. The static Special flag cannot by itself explain alternating results in the same PID.

1. In both APKs, `StateManager.notHasHome` depends on a reusable opening when Fast Launch is inactive. That includes a recent transition, a running animation and an opening type. `getRunningTaskForGesture(!notHasHome(), true)` can exclude Home while opening and allow it later. Allowing Home does not prove Home was selected.
2. On 11770, `startRecentsAnimationPre` exits early when a window element exists. Otherwise it can save a task and set `isPre`. `checkRunningTaskValidity` can then skip a fresh read. The failing traces lack these fields. On the ordinary path both versions use `baseActivity`. If this points to Home, the previous launch component may be used.
3. The normal 11770 gesture calls `performAppToHome()` with a null target forwarded to `findBackAnimTarget`. It reaches the same `findClosingAnimTarget(false)` as 11727. Both successful and failed traces reached the shortcut function. At +0x43 it can call `CloseShortcutIconUtils`. A valid target supplies its bounds at +0x59. A miss uses the default at +0x4f, or +0x6d after an internal location error.
4. The common lookup checks component and user, retries by package and can fall back to the last app outside drawer mode. Multiple candidates are ranked by last launch time before checking visibility. Workspace (`-100`) requires the current page at +0x14c. Dock (`-101`, editing state 7) can take the buddy icon directly at +0x13d. Attachment, layout consistency and auto-layout animation also matter. The current trace cannot select a single failed test.
5. Only then does 11770 update the running spring or reset one. 11727 delegates local updates to `LocalWindowAnimImplementor` via a dispatcher. `id` is the spring object's identity hash within one PID. It does not identify a task or a View.

### Geometry check

[18 recorded closes](../../data/software-tier-gates/tapas/events.tsv) form eight opening series. Δ measures the time between `PACE OPEN_FROM_HOME` and `ICON_CLOSE_NAV`. It does not time the finger or the final frame.

| Run | Δ (ms) | Spring identity | Target | Inferred Y |
| --- | --- | --- | --- | --- |
| pace, two reversal series | 257–553 | Same within series | 12 true | 1641 or 1387 |
| pace, four later closes | 1179, 1295, 1347, 1611 | Changed | 4 false | 800 |
| pair, first dock icon | 424 | Same | true | 2122 |
| pair, second dock icon | **1653** | **Changed** | **true** | **2122** |

The dock apps were Google Phone and Google Messages. Their order and the workspace app names are unconfirmed. At 12:03 an earlier excerpt also shows a successful close lookup 7.467 s after an opening in the same PID. Neither sequence identifies every task. There is no demonstrated one-second timeout. App, position, profile and process changed together.

For portrait 1080 × 2400, `DeviceConfig.getClosingAppDefaultDisappearRect` uses width/15 and center (width/2, height/3), giving **Rect(504, 764 – 576, 836)**. On the full 11770 close branch, the first response depends on the target center.

```text
firstInput = magicSpeed × (0.45 + 0.05 × clamp(targetCenterY / height, 0, 1))
```

At speed 1, the four misses give `0.46666667` → Y=800. The successful values give the icon centers within 3 px. The pair log prints speed 1. Pace uses that assumption, checked against two independent positions. Only Y is inferred. X and size come from the default rectangle code.

Two independent checks affect spring parameters. The Low opening and close responses are 0.18 and 0.405. The full opening response at speed 1 is 0.32. The device ratio is then applied. The observed pace opening was `0.32 → 0.256 → 0.32`. The middle number is the uncorrected result **inside this run**. These are spring coefficients, not wall-clock durations. Changing the ratio cannot supply a missing target.

## What the two frameworks establish

The [22 extracted files](../../data/software-tier-gates/tapas/files.tsv) and [100 selected signatures](../../data/software-tier-gates/tapas/methods.tsv) cover both 208 builds. `ActivityTaskSupervisor$TaskInfoHelper.accept` skips finishing records, writes each remaining activity's component to `baseActivity` at +0x1c and keeps the first for top. Both builds share these instructions, the selected task cache routines, and TaskInfo parcel reads and writes. The Binder proxy transaction number differs (135 on tapas, 134 on degas). Updating Home leaves the Redmi proxy and service paired.

The longer `Task.fillTaskInfo` differs in size compatibility handling. The selected SystemUI Recents queries match. `Transitions.onTransitionReady` references different generated ProtoLog names. None of these static results establishes the live task order during a failed gesture.

## Next observation

Stay on a stable single-window profile. Alternate an early and a settled swipe from the **same warmed app, same icon, same page, same PID and profile**. Wait for Home to settle between trials. Compare preloading, task ID, component, user and the closing lookup. If they match, inspect shortcut candidate count, container, page, buddy View, attachment and auto-layout. Test location separately without duplicating an icon. Avoid repeating the multi-window lockup.

See the [read-only collection instructions](../../data/software-tier-gates/tapas/README.md) and [public reports](../sources.md#redmi-note-12-4g). The reviewed sources do not establish a complete public fix for this setup. A single phone cannot establish prevalence across the 4 GB model or rule out the same behavior on other variants.
