# Animation Viewpoint · XK Viewpoint 0.2.0

[GitHub Release](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/tag/xk-viewpoint-tapas208-v0.2.0) · Choose the named XKViewpoint ZIP to install. GitHub’s automatic source archives require a build.

[Xiaomi Modified](../../README.md) · [Tiếng Việt](README.vi.md) · [Build in your kitchen](KITCHEN.md) · [Viewpoint history](../../../docs/animation-history/animation-viewpoint.md)

**Change the zoom when unlocking back into a full-screen app.** Leave Settings open, lock the phone and unlock it again. Stock grows from 95%. Mi 9 shrinks from about 120%. A live profile change takes effect at the next eligible unlock without restarting SystemUI.

**Experimental build · 2 January 2027.** The device owner confirmed Stock, Fleur and Mi 9 on 0.1.0. Version 0.2.0 adds a DEX reader, a settings panel and Custom. This version has passed offline tests. Physical-device confirmation is pending.

| Choose a route | Start here |
| --- | --- |
| Checked installation and recovery | **[Full ZIP kit](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.zip)** |
| Experienced Vector users | [Signed APK](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.apk) · [Manual scope](KITCHEN.md#vector-cli) |
| Inspect or modify | [Local kitchen](KITCHEN.md) · [Java](source/src/dev/xk/viewpoint) · [SHA-256](RELEASE.sha256) · [Distribution directory](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/tree/7ae88f04d99f444b440fa8495e9f9beada2e2d0a/releases/xk-viewpoint-tapas208-v0.2.0) |

## 1. Check your device

Use only on **Redmi Note 12 4G, `tapas` Global `OS2.0.208.0.VMTMIXM`, Android 15 API 35, user 0** with root and Vector. Use a Linux host with Bash, ADB, unzip and sha256sum. Authorize USB ADB and test root first so recovery remains possible if the UI fails. Select `ANDROID_SERIAL` when several phones are connected. There is no RAM check.

~~~bash
adb devices
adb shell "su -M -c 'id -u'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'"
~~~

Root must return `0`. The installer checks the active SystemUI APK digest. Stop on a mismatch and see the porting section in the [kitchen guide](KITCHEN.md).

## 2. Install from the ZIP

Start in your download directory. Extract into a fresh directory. The first line must report `OK`. This block only extracts files and checks compatibility.

~~~bash
echo 'a47db40c9983cc18fa68672d85db9ce283d1a242ab0c5217fe134dc27115dcc0  XKViewpoint-tapas208-v0.2.0.zip' | sha256sum -c - &&
unzip XKViewpoint-tapas208-v0.2.0.zip -d "$HOME" &&
cd "$HOME/XKViewpoint-tapas208-v0.2.0" &&
bash vp.sh check
~~~

After the checks pass, run the same command for a fresh install or an upgrade.

~~~bash
bash vp.sh upgrade
~~~

This installs `dev.xk.viewpoint.tapas`, initializes its key to Stock, disables the original `dev.xk.viewpoint` if active, enables the new module and verifies the sole scope `com.android.systemui/0`. The packages have different certificates. The old APK and its key remain available for rollback. If interrupted, check the state of both modules before rebooting.

**Wait for `Scope OK`**, save your work and run `adb reboot` once to load the new code. Unlock the phone and reconnect ADB. From the extracted directory run these commands.

~~~bash
bash vp.sh status
bash vp.sh panel
~~~

## 3. Pick a profile

Open XK Viewpoint, choose a preset or Custom, tap the preview and press **Áp dụng** (Apply). Wait for the active profile and PID. The Vietnamese panel previews geometry. Folme and screen wake timing determine the actual motion. Alternatively, try one command at a time and unlock into the same full-screen Settings page after each command.

| Command | Result |
| --- | --- |
| `bash vp.sh rom` | Read the installed APK constants using Python 3 on the host, without changing the profile |
| `bash vp.sh stock` | Keep the original Matrix. The 208 build uses 95% → 100% |
| `bash vp.sh rn11s4g` | 109.9976% → 100%. The old `fleur` command remains an alias |
| `bash vp.sh mi9` | 119.9982% → 100% |
| `bash vp.sh custom 100` | Hold scale at 100% to isolate fading |
| `bash vp.sh custom 90 50 100` | Grow from the bottom center |
| `bash vp.sh custom 125 50 35 1.5` | Shrink above center and approach the final size earlier |

Use `bash vp.sh custom SCALE [X Y [POWER]]`. Supply plain numbers with a decimal point. Start scale ranges from 70 to 150%. X and Y range from 0 to 100%, measured from the left and top. Both default to 50. Power ranges from 0.5 to 3 and defaults to 1. Higher values reduce the remaining scale offset sooner at the same ROM progress. The endpoint stays at 100%. Small scales and off-center pivots can expose the area outside the window. The presets borrow the reference starting scales. Timing, spring, alpha, crop and corners stay with tapas.

## 4. Check the result

Run `bash vp.sh log` in a second terminal in the same directory. Stop with Ctrl+C. Try Stock → RN11S 4G → Mi 9 → Custom 100 → Stock with the same app, screen state and unlock method. Also lock again during a transition. Check geometry, opacity and touch after completion or cancellation.

| Signal | Meaning |
| --- | --- |
| `ROM` and `READY` | DEX read and hooks registered. Early logs can roll out of the buffer |
| `CONFIG` and `ACK` | Command token matched in the same PID. Compare PIDs across trials too |
| `BEGIN` followed by `SCALE` with that token | A listener selected the profile and processed a scale. Stock emits only `BEGIN … original` |
| ACK without BEGIN | Check for Home, floating windows, multiple targets or an `AnimUtils` skip |
| Panel lacks confirmation | Inspect `PANEL`, `ERROR` and `SKIP` with `bash vp.sh status`. Try the CLI separately |

Matrix logs do not measure displayed frames. For a report, include the build, module version, command, PID, filtered lines and visible result. Follow [the privacy checklist](../../../CONTRIBUTING.md).

## 5. Recover

- Use `bash vp.sh stock` for original geometry on the next unlock.
- Use `bash vp.sh off` to disable the new module and delete its key. Reboot when convenient to unload existing hooks.
- Use `bash vp.sh rollback` to re-enable 0.1.0 if its APK and original scope remain. Reboot after confirmation.
- Stop on a black screen, stuck frame or repeated PID changes. From the authorized ADB host, disable the new module even if SystemUI has no stable PID.

~~~bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.viewpoint.tapas'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'" | grep dev.xk.viewpoint
~~~

Confirm `disabled` before rebooting. To remove the new package afterward, use `adb uninstall dev.xk.viewpoint.tapas`. This also removes panel preferences.
