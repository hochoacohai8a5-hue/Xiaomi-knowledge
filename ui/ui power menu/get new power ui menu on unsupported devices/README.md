# Get the new power menu on unsupported devices

[Power menu](../README.md) · **English** / [Tiếng Việt](README.vi.md) · [UI history](../ui%20history/README.md) · [Buildable source](../../../tools/power-menu/README.md) · [Recovery](#recovery)

> [!WARNING]
> **Version 0.1.0 has not been tested on a physical device.** This is an experiment for 11 exact Global builds. A failed hook can remove the power menu, restart SystemUI or put Android 11 into a `system_server` boot loop. Read [Recovery](#recovery) before installing anything. Use a spare phone with a backup and a verified way to disable modules outside Android. The one-boot setting cannot guarantee recovery.

“Unsupported” here means the ROM carries Xiaomi's own slider and the examined code still selects the grid. If your phone already shows the slider, stop here. A missing plugin, a disabled provider or an unknown firmware needs separate investigation. This guide does not downgrade the OS or unlock the bootloader.

## Terminal checklist

Work from a Linux x86-64 PC in Bash. Use one authorized ADB device. Each numbered section has a separate checkpoint. **Do not paste all sections into one script.** The code ships as source. You build and sign the LSPosed APK locally and package a separate root module.

| Step | Where | Check before moving on |
| --- | --- | --- |
| 1 | PC terminal | `python3 tools/verify.py` passes and Java 21 is available |
| 2 | PC → Android via ADB | `control.sh check` prints matching SHA-256 checks and `PROFILE=…` |
| 3 | Editor and terminal | Choose the implementation and the single LSPosed scope |
| 4 | PC terminal | Build both files, check APK signature, ZIP layout and test output |
| 5 | ADB, LSPosed and root manager | Install APK and controller, reboot, verify `off` |
| 6 | ADB | Observe one boot. Compare `XKMenu` logs with the baseline |
| 7 | ADB and phone | Trial only after the baseline matches. Check the screen twice |
| 8 | ADB or recovery | Restore, disable, uninstall and verify the stock route |

## 1. Prepare the PC and phone

A Debian or Ubuntu example follows. Use the distribution's equivalent packages if names differ. Keep the printed commit ID with your measurements.

```bash
sudo apt update
sudo apt install git curl zip unzip python3 openjdk-21-jdk-headless adb
git clone https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge.git
cd Xiaomi-knowledge
git rev-parse HEAD
python3 tools/verify.py
cd tools/power-menu
java -version
adb version
```

The phone needs working root and [LSPosed](https://github.com/LSPosed/LSPosed) with the legacy Xposed API. Magisk users need Zygisk enabled. On KernelSU use a compatible Zygisk implementation and a working mount provider for `system/` on [metamodule-based versions](https://kernelsu.org/guide/module.html). Use a normal full boot. Avoid late-load mode, hidden mounts for the selected process and competing power-menu hooks.

Confirm `su -M` support and authorize ADB shell in the root manager. It runs in the global mount namespace on [Magisk](https://topjohnwu.github.io/Magisk/tools.html). Stop if root or recovery access is missing. Recovery ADB uses a different command below.

## 2. Match the installed firmware

Leave the terminal in `tools/power-menu`. The preflight copies two text files to a dedicated temporary directory and runs a read-only check as the ordinary ADB shell.

```bash
adb devices -l
adb shell 'getprop ro.build.version.incremental; getprop ro.build.version.sdk; getprop ro.product.mod_device'
adb shell 'pm path --user 0 com.android.systemui; pm path --user 0 miui.systemui.plugin'
adb shell "su -M -c 'id'"
adb shell 'mkdir -p /data/local/tmp/xk_menu_preflight'
adb push module/control.sh module/profiles.txt /data/local/tmp/xk_menu_preflight/
adb shell 'sh /data/local/tmp/xk_menu_preflight/control.sh check'
```

The `id` command should report `uid=0`. The preflight needs two `MATCH` lines, plus one for `services.jar` on Android 11, followed by `PROFILE=…`. Compare against [profiles.txt](../../../tools/power-menu/module/profiles.txt) and [the full audit](../../../data/power-menu/roms.tsv). A permission error means the file was not verified. A `STOP` result, extra split APK or updated plugin under `/data/app` means stop. Do not edit the hashes to force a match.

| Route | ROMs accepted by the reference controller | Only scope to enable |
| --- | --- | --- |
| `direct11` | `mojito V12.5.5.0.RKGMIXM` | System Framework (`android`, system_server) |
| `policy11` | `venus V12.5.11.0.RKBMIXM`, `spes V13.0.16.0.RGCMIXM` | System Framework |
| `loader12` | `spes V13.0.12.0.SGCMIXM`, `mojito V14.0.9.0.SKGMIXM`, `fleur V13.0.9.0.SKEMIXM`, `fog V13.0.8.0.SGEMIXM` | System UI (`com.android.systemui`) |
| `loader13` | `fleur V14.0.3.0.TKEMIXM`, `spes V14.0.2.0.TGCMIXM`, `tapas V14.0.7.0.TMTMIXM` and `V14.0.14.0.TMTMIXM` | System UI |

Android 12L, HyperOS and all other firmware versions are outside these profiles. Do not select `miui.systemui.plugin` as the hook scope. The host makes the decision.

## 3. Design the hook APK

Here “vector” means the method where the module intervenes. The APK does not draw a look-alike menu. It tries to reach Xiaomi's bundled implementation. Start by reading the source in execution order.

```bash
cat app/AndroidManifest.xml app/assets/xposed_init
cat app/src/Entry.java app/src/Profiles.java
cat app/src/Policy.java app/src/Loader.java
cat module/module.prop module/control.sh module/post-fs-data.sh
cut -d' ' -f1-4 module/profiles.txt
```

1. **Declare the entry.** [AndroidManifest.xml](../../../tools/power-menu/app/AndroidManifest.xml) declares a standalone, launcher-free package `dev.xk.miuimenu` with Xposed metadata. [assets/xposed_init](../../../tools/power-menu/app/assets/xposed_init) names the class implementing `IXposedHookLoadPackage`. Keep those names consistent when forking.
2. **Filter before registering hooks.** [Entry.java](../../../tools/power-menu/app/src/Entry.java) matches the SDK, package, process, config and [compiled ROM list](../../../tools/power-menu/app/src/Profiles.java). Log the route first. Reject unknown combinations. The controller handles file hashes separately.
3. **Work on one path at a time.** Build the appropriate callback from the table below. Preserve the original method if state or reflection checks fail. Never discard the original result merely because a hook fired.
4. **Limit the lifetime.** Keep request state per thread, clear it on exit and release temporary hooks. Record the selected extension independently of plugin loading.
5. **Keep the boot controller separate.** [control.sh](../../../tools/power-menu/module/control.sh) checks the active files at installation and when arming a boot. [post-fs-data.sh](../../../tools/power-menu/module/post-fs-data.sh) writes `off`, consumes one ticket, rechecks the ROM, SDK and device property, then prepares `/system/etc/xk_miui_menu_v1` before mount. It does not hash the files again. Do not change the ROM or plugin after arming.

| Path | What the trial attempts | Fallback or failure |
| --- | --- | --- |
| [direct11](../../../tools/power-menu/app/src/Policy.java) | Trace the synchronous `PhoneWindowManager` request. Inside `MiuiGlobalActions.showDialog` require an unlocked, provisioned device, allowed provider, live status bar and free listener slot. Create the existing `GlobalActions` coordinator once and call its dialog. | Highest risk. The registered listener can live for the rest of the boot. Its timeout can open Android `LegacyGlobalActions` instead of the original MIUI grid. |
| [policy11](../../../tools/power-menu/app/src/Policy.java) | Wait for `GlobalActions` to set its state, then intercept the synchronous legacy call. Check device lock and policy, preserve the Find Device notification, schedule the native five-second timeout and ask the existing provider to show SystemUI. | A subsequent timeout runs outside the initial request and may show the MIUI grid. An ACK cancels the timeout but does not identify the view. |
| [loader12](../../../tools/power-menu/app/src/Loader.java) | In `PluginInstanceManager$PluginHandler.handleLoadPlugin`, track the exact Xiaomi component and thread. After `isEnabled` succeeds and the international flag is true, change the first matching `getClassName()` result. Preserve the next read at `0x0054` for the actual class loader. | If loading fails, the host retains its default. A misdirected name substitution can break loading. |
| [loader13](../../../tools/power-menu/app/src/Loader.java) | Apply the same narrow rule inside `PluginActionManager.loadPluginComponent` on the four filtered builds. Remove the getter hook when the loader exits. | The method must return a genuine `PluginInstance`. A successful load still needs to win extension selection. |

The temporary value `miui.systemui.globalactions.MenuPlugin` is only a string for the regional test. No class with that name is installed. Version 0.1.0 matches the **first eligible read**, not a specific instruction address. Inlining, a changed call order or another module reading the same object can produce a miss or consume the substitution early. Normal package permission and compatibility checks remain in place. The Android 11 unlocked-device guard does not apply to Android 12/13, where plugin selection occurs during loading and can affect the lock screen for that boot.

### Optional observer-only fork

To make an APK that refuses every trial request, run this edit once in a **separate clean checkout** before building. It leaves the normal observe path available and returns before registering trial hooks. Check the diff. Skip this edit for the reference build.

```bash
python3 - <<'PY'
from pathlib import Path
p = Path('app/src/Entry.java')
s = p.read_text()
mark = 'if (!trial && !"observe".equals(x[0])) return;'
assert s.count(mark) == 1
p.write_text(s.replace(mark, mark + '\n            if (trial) { info("LOCAL observe-only build"); return; }'))
PY
git diff -- app/src/Entry.java
```

Use this fork only through step 6, then remove it using step 8. For a trial, build the unmodified reference in a separate checkout and repeat installation and observation. Every local build uses a fresh key.

For a different ROM, first locate the caller and plugin with a local DEX reader, compare [the decision sites](../../../data/power-menu/routes.tsv), confirm the permission checks and timeout target, and test a new profile with mocks. Both profile tables, tests and the route implementation must agree. Adding a version string alone establishes no compatibility.

## 4. Build and inspect both outputs

Read [fetch-tools.sh](../../../tools/power-menu/fetch-tools.sh) and [build.sh](../../../tools/power-menu/build.sh) first. The download script checks pinned hashes for Android Build Tools 34, API 33, ECJ and Xposed API 82. The build compiles Java, converts it with D8, packages the manifest and assets with aapt and signs locally with apksigner.

```bash
bash fetch-tools.sh
python3 tests/control_test.py
python3 tests/java_test.py
bash build.sh
(cd out && sha256sum -c SHA256SUMS)
java -jar .tool/android-14/lib/apksigner.jar verify --verbose --print-certs out/XKMenu.apk
unzip -p out/XKMenu.apk assets/xposed_init
unzip -Z1 out/XKMenu-Control.zip
```

Expect 11 fixture profiles, 48 simulated callback scenarios, a verified APK, entry `dev.xk.miuimenu.Entry` and `module.prop` at the root of the ZIP. These checks use mocked Android services on the host. They cannot reproduce ART optimization, SELinux, framework startup or the screen. The build deletes its temporary signing key. A different signature requires uninstalling the previous test APK before reinstalling.

## 5. Install with the experiment off

```bash
adb install out/XKMenu.apk
adb shell 'pm path dev.xk.miuimenu'
adb push out/XKMenu-Control.zip /sdcard/Download/XKMenu-Control.zip
```

Enable **XK MIUI Menu Trial** in LSPosed and select only the scope from step 2. There is no launcher icon. Install **only** `XKMenu-Control.zip` from Download using Magisk or KernelSU Manager. Do not flash the source archive, the APK or this controller in recovery.

Magisk users can alternatively install the controller from the terminal **instead of** using the manager.

```bash
adb shell "su -M -c 'magisk --install-module /sdcard/Download/XKMenu-Control.zip'"
```

After a successful installation, reboot once.

```bash
adb reboot
```

Wait until Android is running and unlock the phone. Confirm `off` and a matching profile.

```bash
adb shell "su -M -c 'cat /system/etc/xk_miui_menu_v1'"
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh check'"
```

A missing file indicates a mount problem. Seeing the file in a root shell does not prove the target process can see it. Check LSPosed logs and the process namespace before proceeding.

## 6. Observe one full boot

```bash
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh observe'" && adb reboot
```

After unlocking, open the normal power menu, close it and collect logs promptly. Plugin loading can happen early in boot.

```bash
adb shell "su -M -c 'cat /system/etc/xk_miui_menu_v1'"
adb logcat -b all -d -v threadtime -s XKMenu:I
```

| Branch | Required baseline before a trial |
| --- | --- |
| Android 11 | `INIT observe`, corresponding `READY policy` and `ELIGIBLE direct11` or `ELIGIBLE policy11` with the original grid still present. |
| Android 12/13 | `ELIGIBLE enabled=true international=true`, `LOADER end checked=true read=false result=null` and `SELECTED` ending in `GlobalActionsImpl` when opening the grid. |

Observation still installs callbacks. A missing `INIT`, `STOCK`, `SKIP`, `SELECTED unavailable`, crash or unexpected route means stop. Check the scope, unmodified APKs, mount visibility and hook conflicts. Do not treat a null return by itself as proof of the regional check.

## 7. Try the native slider once

Use the reference build only. Keep the phone unlocked and save any work first.

```bash
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh trial'" && adb reboot
```

Open the menu, dismiss it without dragging the handle to either end and repeat. A full drag can actually shut down or restart the phone. Wait more than five seconds to catch a second dialog.

```bash
adb shell "su -M -c 'cat /system/etc/xk_miui_menu_v1'"
adb logcat -b all -d -v threadtime -s XKMenu:I
```

On Android 12/13 look for `read=true`, a non-null loader result and `SELECTED miui.systemui.globalactions.GlobalActionsPlugin`. On Android 11 look for `FORWARDED` and `ACK`. Confirm the visible slider, repeated opening, dismissal and absence of crashes. Treat a second menu, an unexpected default, a SystemUI restart or a missing callback as a failed experiment. Save only redacted findings.

## Recovery

### 8. Return to stock and remove

**Pending request only.** Cancel before reboot. This does not undo callbacks in the current process.

```bash
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh cancel'"
```

**Normal return.** With no new ticket, reboot fully and check for `off` and the original menu. Restarting SystemUI or userspace alone is insufficient.

```bash
adb reboot
```

Wait for Android to finish starting, then run the two checks in step 5. A boot that never executes the controller may not clear a stale setting.

**Disable and remove.** Turn off the APK in LSPosed. Disable the controller and reboot before uninstalling.

```bash
adb shell "su -M -c 'touch /data/adb/modules/xk_miui_menu/disable'" && adb reboot
```

After a stable boot, remove the controller in Magisk or KernelSU Manager. Uninstall the test APK and remove the temporary files you copied.

```bash
adb uninstall dev.xk.miuimenu
adb shell 'rm -f /data/local/tmp/xk_menu_preflight/control.sh /data/local/tmp/xk_menu_preflight/profiles.txt /sdcard/Download/XKMenu-Control.zip'
```

Reboot again after removal and run the checks below. Expect `1` for boot completion, no APK path and both paths absent. Confirm the stock UI. The final `ls` should report missing files after complete removal.

```bash
adb shell 'getprop sys.boot_completed; pm path dev.xk.miuimenu'
adb shell "su -M -c 'ls -ld /data/adb/modules/xk_miui_menu /system/etc/xk_miui_menu_v1'"
```

**Android cannot start.** If a full boot fails, use a recovery that already provides root ADB and can decrypt and mount `/data`. Confirm root and the exact directory on the first line before using the second. Do not run `su` in recovery or create a missing directory.

```bash
adb shell 'id; ls -ld /data/adb/modules/xk_miui_menu'
adb shell 'test -d /data/adb/modules/xk_miui_menu && touch /data/adb/modules/xk_miui_menu/disable' && adb reboot
```

If recovery cannot access the directory, use the root implementation's documented rescue procedure, such as [KernelSU Safe Mode](https://kernelsu.org/guide/rescue-from-bootloop.html). Avoid wiping data or removing unrelated modules to troubleshoot this package.

## Other approaches and their risks

| Approach | When it helps or why to avoid it |
| --- | --- |
| Official OTA for the exact model and region | Preferred when a supported update removes the filter, as on `fleur`. Check the actual build. |
| Compatible plugin update | Can fix a plugin defect after the host allows loading. The matching `spes` and `tapas` APKs show why it cannot remove a host rejection. Updated APKs are outside this experiment. |
| MAML theme or replacement dialog | Can change the look of a legacy surface. Visual similarity does not establish that Xiaomi's plugin ran. |
| Settings region, language, SetEdit | The audited condition reads a ROM property and a class name. No equivalent Settings toggle was found on these paths. |
| Device-wide property spoofing or process-wide flag changes | Different services can consume the same flags. Concurrent code can see even a temporary change. Avoid changing the entire build identity. |
| Blindly copying SystemUI or services.jar, patching fixed offsets, disabling signature checks or SELinux | Resource IDs, APIs, class layouts and platform signing can differ. Failures can affect boot or system security. Do not use these shortcuts. |

[Source and tests](../../../tools/power-menu/README.md) · [Firmware evidence](../../../data/power-menu/README.md) · [Upstream references](../../../docs/sources.md#power-menu)
