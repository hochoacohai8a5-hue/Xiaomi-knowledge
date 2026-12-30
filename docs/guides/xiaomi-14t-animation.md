# Xiaomi 14T · restore the legacy animation rating with ADB

[Tiếng Việt](xiaomi-14t-animation.vi.md) · [14T firmware comparison](../devices/xiaomi-14t.md) · [Device levels](../framework/device-levels.md)

Use this when your Xiaomi 14T (`degas`) has simplified transitions and **the entire value of `Settings.System.deviceLevelList` is `v:1,c:2,g:2`**. The procedure restores the `3/3` CPU/GPU rating found in the five sampled Global HyperOS 1 builds. It changes a per-user setting shared by multiple consumers. The ROM's reconstruction rules stay in place.

**Expected result** — `v:1,c:3,g:3` survives a restart. Whether the Launcher changes its animations is a separate test. We have no controlled on-device result for Global `OS4.0.2.0.XNEMIXM` with Launcher `8.01.03.348`. This is a community workaround. It needs an authorized ADB shell that the firmware allows to write the key. No root, bootloader unlock, reset or APK installation is part of the procedure.

## Connect one phone

1. Download [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Open a terminal on a trusted computer. Use `adb` on your PATH, `.\adb.exe` in the extracted folder in Windows PowerShell, or `./adb` there on macOS or Linux.
2. On the 14T open **Settings → About phone**. Tap **OS version** seven times. Open **Additional settings → Developer options** and enable **USB debugging**. See [Xiaomi's instructions](https://www.mi.com/global/support/faq/details/KA-503361/) and [Android's ADB guide](https://developer.android.com/tools/adb).
3. Connect by USB, unlock the phone and approve this computer's key. Run the following on the computer.

```sh
adb devices
```

Proceed with exactly one phone listed as `device`. For `unauthorized`, check the prompt on the phone. For `offline` or an empty list, check the data cable and USB connection. Keep device identifiers private.

Choose **either** the manual steps below **or** the [Python helper](#python-helper). Run one block at a time. The helper performs its own backup before writing.

## 1. Read and save the original

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell am get-current-user
adb shell "settings --user current get system deviceLevelList"
```

Copy all four output lines into a private note before writing. Keep the same phone and Android user active throughout. Record the installed System Launcher version from App info. Open two apps from the Home screen to establish a baseline, as described in step 3.

| Result | Action |
| --- | --- |
| Product different from `degas`, including 14T Pro (`rothko`), or user/build unknown | Stop. This guide only covers the 14T. |
| Exactly `v:1,c:2,g:2` | Save the original and continue. |
| Exactly `v:1,c:3,g:3` | Stop. The legacy rating is already high. Skip the rollback too. |
| `null`, blank, error, different levels or multiple entries | Stop. Keep the full output intact. |

**Why stop?** `put` replaces the entire string. Writing one entry over `v:1,c:2,g:2;v:2,c:3,g:3` would erase version 2. In `v:1,c:3,g:3`, `v` selects the version, `c` is CPU and `g` is GPU. Use commas between fields. `v` does not encode RAM. The [ten validators](../../data/roms/locations.tsv) accept component levels from 1 through 3.

## 2. Set 3/3 and read it back

Only run this after confirming the single `2/2` entry. The quotes keep commas inside the remote command in PowerShell. The target is the **System** table of the current user. Leave Global, Secure, animation scales and system properties alone.

```sh
adb shell "settings --user current put system deviceLevelList v:1,c:3,g:3"
adb shell "settings --user current get system deviceLevelList"
```

The last line must return **`v:1,c:3,g:3`**. Silence from `put` alone proves nothing. On `SecurityException`, `Permission denial`, a write-permission error or unexpected output, stop and read the value again. Do not grant permissions to unrelated apps, clear Launcher data or force a write at boot.

**Connected but denied?** ADB can list a phone even when the ROM blocks a System write. A [Redmi Note 9 report](https://github.com/shamanec/GADS/issues/284) mentions a separate **USB debugging (Security settings)** switch for a rotation setting. That report leaves the 14T and this key untested. Keep additional permissions off by default. If the write is denied, record the exact error and build.

## 3. Restart and compare

Save open work. Restart the phone normally, unlock it, reconnect ADB and check the same user again.

```sh
adb shell am get-current-user
adb shell "settings --user current get system deviceLevelList"
```

Repeat the same sequence before and after the change. Warm up both apps once, open app A from its icon, swipe Home, then open app B while A is closing. Repeat five times. Keep navigation mode, animation speed, refresh rate, battery saver and Launcher version fixed. Score **return to icon** and **opening B during the transition** separately.

| After restart | Interpretation |
| --- | --- |
| `3/3` and a repeatable improvement | The value persisted. Check whether the improvement disappears after restoring `2/2` for a stronger comparison. |
| `3/3` and no visible change | The write persisted. Another condition can still select the same animation. Check [the Launcher gates](../launcher/catalog.md). |
| Same user, back to `2/2` | The new value did not persist. Record the firmware and both reads. These readings alone cannot identify a writer. |
| Other user, error or unfamiliar list | Stop and recheck the original profile and backups. |

For a persistent `3/3` with no change on OS4, these optional reads check two possible overrides.

```sh
adb shell getprop ro.product.cpulevel
adb shell getprop ro.product.gpulevel
```

In the [OS4 MiuiBooster getters](../framework/device-levels.md), a nonnegative value takes priority for that component. A blank line gives no explicit override here. Other Launcher conditions still apply.

## 4. Undo the manual change

Use this **only** when your own note shows `v:1,c:2,g:2`, you applied step 2 and the same phone, build and user still read exactly `v:1,c:3,g:3`. Rerun step 1 to check. Skip this block when already back at `2/2`. Deleting the key would trigger a different initialization path.

```sh
adb shell "settings --user current put system deviceLevelList v:1,c:2,g:2"
adb shell "settings --user current get system deviceLevelList"
```

Confirm `v:1,c:2,g:2` immediately and again after a normal restart. When finished, disable USB debugging and revoke debugging authorizations if you no longer need them.

## Python helper

This alternative uses [degas_level.py](../../tools/degas_level.py), Python 3.11+ and `adb` on PATH. Run from the repository root. With no action it only reads. Use the same USB connection method for all steps.

```sh
python3 tools/degas_level.py status
```

For the exact starting value in step 1, apply once. The helper saves the original in `work/degas-before.json` and checks it before the write. It binds the file to a hash of the ADB serial, the user and the build. Keep the file private. A mismatched file stops the operation. Use `--backup work/another-14t.json` consistently for a different phone.

```sh
python3 tools/degas_level.py apply
```

After restarting manually, check the saved rating and perform the UI test in step 3.

```sh
python3 tools/degas_level.py verify
```

To undo a helper change with the matching backup, run the following separately. Then restart and use `status` to confirm `2/2`.

```sh
python3 tools/degas_level.py restore
```

The helper never reboots the phone. On an error, check `status` before deciding what to do. Its [offline tests](../../tests/test_degas_level.py) simulate ADB. They cannot confirm write access or animation behavior on your build.

## Why this can help only some transitions

- In the [14T Global ROM comparison](../devices/xiaomi-14t.md), the `degas` exception disappears between `OS1.0.8.0.UNEMIXM` and `OS2.0.2.0.VNEMIXM`. Later samples reconstruct a missing key as `2/2`. A valid saved `3/3` can survive initialization. Check again after an OTA or reset.
- On bundled Launcher `5.39.31.10335`, changing both components moves the mapped minimum from 1 to 2. In the traced branch that switches `isUseSimpleAnim()` from true to false when no other override applies.
- Global OS4 still reads the legacy path. MiuiBooster also checks `ro.product.cpulevel` and `ro.product.gpulevel`. This edit leaves Computility V1 at the sampled `4/4` and V2 device level at `2`. The stacked Recents check in Launcher 348 needs V2 ≥ 3. The command does not enable [Advanced textures](../devices/advanced-textures.md) or Soft Glass.
- [One 14T owner](https://www.reddit.com/r/HyperOS/comments/1q8g0v3/) reported improvement after editing System following an ineffective Global edit. [Another](https://www.reddit.com/r/Xiaomi/comments/1rgmfsp/) reported smoother rapid launches while icon animation remained missing. These are reports, without controlled before/after captures. See the [command and source notes](../sources.md#adb-and-the-14t-workaround).
