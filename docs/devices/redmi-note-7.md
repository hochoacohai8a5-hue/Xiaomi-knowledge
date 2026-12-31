# Redmi Note 7 Global · The gray Control Center in MIUI 12.5

[Blur](../software-tier-gates/blur.md) · [Device levels](../framework/device-levels.md) · [Restore and undo](../guides/redmi-note-7-blur.md) · [Hướng dẫn tiếng Việt](../guides/redmi-note-7-blur.vi.md)

**Redmi Note 7 · Global V12.5.1.0.QFGMIXM · Android 10 / API 29 · `lavender` · `sdm660`**

The [Global release thread](https://forum.miuiturkiye.net/konu/redmi-note-7-global-kararli-v12-5-1-0-qfgmixm-indirme-linkleri.114826/) describes a Control Center that turned solid gray. A community workaround changed both CPU and GPU ratings to `3/3`. Which change actually matters here?

The stock SystemUI checks a cached GPU rating. With successful framework initialization and a valid version-1 entry, **GPU level 1 selects gray. GPU levels 2 and 3 request blur at full expansion.** Changing only the stored CPU value leaves the two panel branches unchanged. The smallest one-field change from the reconstructed SDM660 default is `v:1,c:2,g:1` → `v:1,c:2,g:2`.

This is a build-specific static analysis and limited Dalvik replay. There was no physical handset test or measurement of rendered pixels, performance or battery use. This sample covers one Android 10 build. Android 11, other regions, other releases, updates to individual APKs and live resource overlays need separate evidence.

[Open the Vietnamese offline explorer](../../reports/vi/Redmi-Note-7-Global-Control-Center.html) to compare 216 combinations of valid ratings, RAM inputs, panels and blur ratios. Download the HTML file and open it locally.

## What selected the gray background?

1. **Device configuration.** Vendor `build.prop` supplies `ro.board.platform=sdm660`. System `build.prop` sets `ro.miui.has_real_blur=1` and `ro.config.low_ram.threshold_gb=4`. The device XML has `enable_miui_lite=false`. These are different inputs. In framework.jar, classes4.dex, `miui.util.ScreenshotDrawable` reads the blur property. The two panel decisions mapped below do not query it directly.
2. **Default reconstruction.** In the base `android.miui` package of framework-ext-res.apk, SDM660 is item 7 of `middle_device_cpu_list` (0x11020027) and item 2 of `low_device_gpu_list` (0x11020025), counting from one. Neither paired whitelist array resolves in this package. MiuiBooster checks the two IDs and retains the platform result if they are absent. See [arrays.txt](../../data/software-tier-gates/lavender/arrays.txt).
3. **Settings.** `com.miui.performance.DeviceLevelUtils.initDeviceLevel` reads `Settings.System.deviceLevelList`. An absent or invalid value triggers reconstruction, write and readback. A valid existing value is parsed directly. The semicolon separates version records, commas separate fields and colons separate names and values. Literal `v1;c3;g3` fails validation. A saved value can differ from the reconstructed default.
4. **SystemUI.** In `MiuiSystemUI.apk` (`com.android.systemui` 20191213.0, code 201912130), `com.android.keyguard.utils.DeviceLevelUtils` loads `/system/framework/MiuiBooster.jar` through a PathClassLoader. Its class initializer reflects the two-integer overload of `getDeviceLevel`, supplies `DEV_STANDARD_VER=1` and `DEVICE_LEVEL_FOR_GPU=3`, and stores the result in `sGpu`. In `getDeviceLevel(1, 3)`, the second argument selects the GPU field. The returned rating can be 1, 2 or 3. The comparison is equality to `LOW_DEVICE=1`. The separate `isLowEndDevice()` checks a Lite flag and an animation classification. Neither panel uses that helper for this decision.
5. **Caching.** The DEX scan found the initialization writes to `sGpu` in the static initializer. A live setting change alone need not refresh the loaded class. A reboot ensures a fresh class initialization. The branch table assumes successful reflection and a valid requested version. An unknown result or an exception is outside the 1–3 table.

## DEX locations

All offsets below refer to the start of a `code_item` in each artifact’s uncompressed `classes.dex`. The positions after a plus sign count 16-bit code units from the start of that method’s instructions. [Method index](../../data/software-tier-gates/lavender/methods.tsv) · [Direct calls to isLowGpuDevice](../../data/software-tier-gates/lavender/callsites.tsv)

| Artifact | Method | Offset | Decision |
| --- | --- | --- | --- |
| MiuiBooster.jar | `initDeviceLevel` → `parseDefaultPlatformList` | `0x1828` → `0x18b4` | Rebuild only when necessary |
| MiuiBooster.jar | `getDeviceLevel(int, int)` | `0x1504` | Select the component for a version |
| MiuiBooster.jar | `getDeviceLevel(int)` | `0x14a8` | Take the lowest of RAM, CPU and GPU |
| MiuiSystemUI.apk | `DeviceLevelUtils.<clinit>` | `0x2a4150 + 0x1e2` | Cache the GPU result on successful reflection |
| MiuiSystemUI.apk | `isLowGpuDevice()` | `0x2a40a4` | Compare `sGpu` with 1 |
| MiuiSystemUI.apk | `ControlPanelWindowManager.applyBlurRatio(float)` | `0x32a978 + 0x24` | Control Center |
| MiuiSystemUI.apk | `StatusBarWindowManager.applyBlurRatio(State)` | `0x417d64 + 0x0a` | Notification panel |
| MiuiSystemUI.apk | `SurfaceControlCompat.setBlur` | `0x181a70` | Route the request by ratio |

## Two independent windows

| Input or method | Behavior on this build |
| --- | --- |
| ControlPanelWindowView.updateExpandHeight | Clamps the target ratio to [0,1] using height / 80.0. It can hand off to a Folme animation. Its listener also calls setBlurRatio. |
| ControlPanelWindowManager.applyBlurRatio | Returns when unattached or ratio > 1. For low GPU it sets the color on mControlPanel and returns. Otherwise it calls SurfaceControlCompat.setBlur with mode 0, then apply. |
| NotificationPanelView.updateStatusBarWindowBlur | Calls the separate StatusBarWindowManager setter on its update paths. |
| StatusBarWindowManager.applyBlurRatio | Returns for ratio > 1. Low GPU sets the color on mNotificationPanel. The other path requests blur with mode 0. Both continue to notify registered listeners. |

For normal ratios, the gray branch computes `(int(255 × ratio) << 24) + 0x006E6E6E`. The same RGB is used throughout the gesture. At 0.5 this produces **#7F6E6E6E** in ARGB order. At 1.0 it produces fully opaque **#FF6E6E6E**.

Inside the APK's `android.view.SurfaceControlCompat`, positive fractional ratios use a SurfaceControl transaction on a valid surface. Ratio 1 writes blurRatio and blurMode to the window parameters and sets flag 0x4. Ratio 0 requests a clear through both paths. A call into this helper is evidence of the selected rendering path. The compositor's actual output was not sampled.

| Version 1 input | Control Center and notification panel at ratio 1 | Interpretation |
| --- | --- | --- |
| missing or invalid | gray | SDM660 reconstructs 2/1 under the tested conditions |
| 2/1 | gray | default |
| 3/1 | gray | CPU-only increase |
| 2/2 | blur requested | sufficient one-field change |
| 1/2 | blur requested | low CPU alone does not block this path |
| 2/3 or 3/3 | blur requested | same branch as 2/2 |

For simulated RAM inputs of 3 and 4 GiB the **one-argument** MiuiBooster overall rating stays at 1 even with 3/3. The bundled MiuiHome RELEASE-4.21.15.3113-06302141 has another helper, `getDeviceLevelOfCpuAndGpu`, that takes the minimum of two MIUIX results. These distinctions explain why a Launcher observation alone cannot diagnose the two SystemUI panels.

## Other consumers and limits

Nine direct calls to `isLowGpuDevice()` occur across eight methods in this single SystemUI DEX. Two calls are the panel decisions, four are in QSControlDetail and its runnables, and three are in the lock-screen camera gesture classes. For example, `handleMoveDistanceChanged` chooses `updateScrimAlpha` or `updateBlurRatio`. The evidence for these additional callers comes from disassembly alone. See [callsites.tsv](../../data/software-tier-gates/lavender/callsites.tsv) for the exact sites.

## Reproduce offline

From the repository root, run `python3 tools/verify.py` with Python 3.11 or later to check the complete saved input grids, expected calls, cross-references and hashes. This needs no ROM or third-party modules.

To repeat the DEX analysis, obtain the [full recovery ROM](https://bn.d.miui.com/V12.5.1.0.QFGMIXM/miui_LAVENDERGlobal_V12.5.1.0.QFGMIXM_6b7c4f76f0_10.0.zip) from Xiaomi. [XM Firmware Updater](https://xmfirmwareupdater.com/miui/lavender/stable/V12.5.1.0.QFGMIXM/) lists the package, date and MD5. The security patch is 2021-06-01, the build date is 2021-07-11 and recovery publication was 2021-07-20. The evidence pack omits the firmware and all proprietary binaries. See [rom.txt](../../data/software-tier-gates/lavender/rom.txt) and [files.tsv](../../data/software-tier-gates/lavender/files.tsv) for exact identities.

Use Python 3.12 in an isolated environment with assertions enabled. Run from the repository root on a POSIX shell. Put the ZIP in the ignored `input/` directory. The output directory `work/lavender` must be new. No ADB connection, bootloader unlock, mount or flash is involved.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tools/lavender/requirements.txt
rom=input/miui_LAVENDERGlobal_V12.5.1.0.QFGMIXM_6b7c4f76f0_10.0.zip
out=work/lavender
data=data/software-tier-gates/lavender
python tools/lavender/extract.py "$rom" "$out"
python tools/lavender/verify_blur.py "$out"
python tools/lavender/arrays.py "$out/2447_framework-ext-res.apk" > "$out/arrays.txt"
python tools/lavender/replay.py "$out" > "$out/levels.tsv"
python tools/lavender/panels.py "$out" > "$out/branches.tsv"
cmp "$data/arrays.txt" "$out/arrays.txt"
cmp "$data/levels.tsv" "$out/levels.tsv"
cmp "$data/branches.tsv" "$out/branches.tsv"
python tools/lavender/dexinspect.py "$out/4784_MiuiSystemUI.apk" --classes 'ControlPanelWindowManager;|StatusBarWindowManager;|/DeviceLevelUtils;|/SurfaceControlCompat;' --methods '^applyBlurRatio$|^isLowGpuDevice$|^setBlur$|^<clinit>$'
python tools/lavender/dexinspect.py "$out/4784_MiuiSystemUI.apk" --summary --lines 'invoke-static .*->isLowGpuDevice'
```

The [extractor](../../tools/lavender/extract.py) checks the full ZIP SHA-256 before decoding the block OTA. It maps the two block-OTA transfer lists to ext4 blocks, reads the verified inode numbers for this build and checks each output digest. Logical holes in MiuiSystemUI.apk matter for the file hash. The [MiuiBooster replay](../../tools/lavender/replay.py) and [SystemUI replay](../../tools/lavender/panels.py) use a limited Python interpreter for selected original Dalvik instructions. The [optional binary check](../../tools/lavender/verify_blur.py) verifies nine file digests, 68 method offsets and nine call instructions. Android resources come from the extracted base package. Settings, framework calls, reflection success, application context, attached views, a valid surface, zero initial window flags, empty listener lists and animation inputs are supplied by the harness. The RAM input stands in for the rounded result of obtainRam(). The UI trace ends at mocked platform operations. No exceptions, native rendering, persistent state across boots or thermal behavior are simulated.

* [levels.tsv](../../data/software-tier-gates/lavender/levels.tsv) has 33 classifier runs, combining 3 RAM values with 9 valid settings, one missing key and one malformed string.
* [branches.tsv](../../data/software-tier-gates/lavender/branches.tsv) has 528 panel runs, combining those 33 inputs with two animation stubs, two panels and four ratio inputs. There are 66 additional detached-window checks. `setBlur` denotes entry into the compatibility helper, `WM` records the final layout parameters, and `tx.apply` records a requested transaction. `skip` means an early return.

## What people reported in 2021

* [Redmi Note 7, MIUI 12.0.3](https://forum.miuiturkiye.net/konu/miui-12-0-3-bildirim-paneli.105166/) describes both panels turning gray. [A separate Global report](https://www.reddit.com/r/Xiaomi/comments/l89dua/) describes the notification shade.
* [The QFGMIXM 12.5.1.0 release thread](https://forum.miuiturkiye.net/konu/redmi-note-7-global-kararli-v12-5-1-0-qfgmixm-indirme-linkleri.114826/) includes a Control Center report on July 21. [Posts 536–537](https://forum.miuiturkiye.net/konu/redmi-note-7-kullanici-yorumlari.39551/page-54) discuss the gray background and 2/1 → 3/3 on August 8.
* [The August Reddit workaround](https://www.reddit.com/r/Xiaomi/comments/ox903k/gray_control_center_temporary_fix/) includes a Note 7 success report labeled EU 12.0.3.0. Its regional label is distinct from this sample. [Xiaomiui's November article](https://xiaomiui.net/miui-12-miui-12-5-missing-gaussian-blur-on-control-center-290/) describes 3/3 and generalizes about restoration. Those reports cannot establish the specific branch threshold.
* [A contemporary SystemUI modification guide](https://gist.github.com/eromatiya/dd511b2299044922c9dda7e3b38a8a47) identifies the two window methods. This investigation used the unmodified files.
