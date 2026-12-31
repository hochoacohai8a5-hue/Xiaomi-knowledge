# Redmi Note 7 Global · Restore Control Center blur on MIUI 12.5

[Tiếng Việt](redmi-note-7-blur.vi.md) · [SystemUI analysis](../devices/redmi-note-7.md) · [Blur overview](../software-tier-gates/blur.md)

This guide covers the **Redmi Note 7 Global (`lavender`), MIUI `V12.5.1.0.QFGMIXM`, Android 10**. Use it when the fully expanded Control Center covers the screen with solid gray. The notification shade can show the same symptom.

**Try changing `v:1,c:2,g:1` to `v:1,c:2,g:2`.** Keeping the CPU rating at 2 and raising the GPU rating from 1 to 2 makes both SystemUI windows request blur in the stock code. This result comes from firmware analysis and limited Dalvik replay. Write access and visible results have yet to be tested on a physical handset.

## Before editing

- Check **Settings → About phone** for **12.5.1.0 (QFGMIXM)** and **Android 10**. Use the owner account in the main space. Stop for a different build, custom ROM, Second Space or modified SystemUI. Android 11 and other MIUI versions are outside this sample.
- Open a colorful photo with sharp edges. Keep the photo, theme and Control Center style fixed. With the new style, pull down from the top right, then separately from the top left. Record the fully open background of each panel. Blur preserves broad patches of color and softens edges. Solid gray hides the picture. A transparent panel with sharp details is a different result.
- Choose **one** method. No ROM download, flashing, root or bootloader unlock is required. Other components use the same setting, so the GPU change may affect other effects.

### Check the entire value

Both methods edit `deviceLevelList` in the **System** table. Save the firmware version and **the entire original value** privately. A write replaces the whole list.

| Current value | Action |
| --- | --- |
| Exactly `v:1,c:2,g:1` | Continue after saving the original and confirming the gray background. |
| `v:1,c:2,g:2` or `v:1,c:3,g:3` | Stop. The GPU rating already passes this check. If gray persists after a reboot, investigate the installed SystemUI and rendering path. |
| `null`, blank, error, multiple records separated by semicolons or any other value | Stop and preserve the setting. The default reconstructed from the ROM cannot tell you what the phone currently stores. |

## Method A · ADB on a computer

### 1. Connect and save the original

Download [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Tap **MIUI version** seven times under the phone information, then enable **Additional settings → Developer options → USB debugging**. See [Xiaomi's instructions](https://www.mi.com/global/support/article/KA-06515/).

Connect with a data cable and authorize only a trusted computer. Open a terminal in the Platform-Tools folder. When `adb` is outside PATH, use `.\adb.exe` in Windows PowerShell or `./adb` on macOS and Linux.

```sh
adb devices
```

Proceed only with one phone listed as `device`. For `unauthorized`, unlock it and check the authorization prompt. Keep the serial number private.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell getprop ro.build.version.sdk
adb shell am get-current-user
adb shell "settings --user 0 get system deviceLevelList"
```

Save the five results. Expect `lavender`, `V12.5.1.0.QFGMIXM`, `29`, `0` and `v:1,c:2,g:1` in order. **Stop if any line differs.** User `0` is the primary Android user on this phone.

### 2. Change only the GPU rating

Run this block once. Keep the double quotes.

```sh
adb shell "settings --user 0 put system deviceLevelList v:1,c:2,g:2"
adb shell "settings --user 0 get system deviceLevelList"
```

The last line should return `v:1,c:2,g:2`. On `SecurityException`, `Permission denial` or an unexpected result, stop and read the key again. Avoid forcing writes, deleting the key or granting extra permissions to unknown apps.

### 3. Reboot and compare

Save your work, restart the phone normally and unlock it. SystemUI caches the GPU rating in `sGpu` during class initialization, so a live edit may leave the current process using the previous value. Read the setting again after startup.

```sh
adb shell am get-current-user
adb shell "settings --user 0 get system deviceLevelList"
```

Confirm `0` and `v:1,c:2,g:2`. Open each panel over the same photo and use the table at the end of this guide.

### 4. Undo the ADB edit

Use this step only if you made the change in step 2. Repeat the five reads in step 1. Confirm the same phone, firmware and user, a backup of `v:1,c:2,g:1` and a current value that exactly matches your edit. Skip this step if the phone already returned to `2/1`. Stop for any other value.

```sh
adb shell "settings --user 0 put system deviceLevelList v:1,c:2,g:1"
adb shell "settings --user 0 get system deviceLevelList"
```

Confirm `v:1,c:2,g:1` immediately and after another reboot. Compare both panels again. Disable USB debugging and revoke debugging authorizations when finished.

## Method B · SetEdit on the phone

Use this method when you already have a trusted copy with permission to edit the System table. The [2021 community guide](https://xiaomiui.net/miui-12-miui-12-5-missing-gaussian-blur-on-control-center-290/) used `3/3`. These steps isolate the GPU change.

1. Select **System Table**. Find `deviceLevelList`, save its entire value and check the first table above. Stop if the key is missing. Do not create it.
2. Only for an original of exactly `v:1,c:2,g:1`, choose **Edit Value**, enter `v:1,c:2,g:2` and tap **Save Changes**. Stop on a permission error.
3. Reopen the entry to confirm it, reboot and check again. Test both panels over the same image.
4. **Undo** on the same phone, firmware and user. When the entry still matches your edit, use **Edit Value** to restore the saved `v:1,c:2,g:1`, save, reboot and verify.

## Interpret the result

| After reboot | Interpretation |
| --- | --- |
| Still `2/2` with visible blur | Record each panel separately. Restoring `2/1` and repeating the test helps isolate the effect. |
| Still `2/2` with one or both panels gray | The edit persisted. Check the installed SystemUI, theme and panel style. Raising to `3/3` would select the same branch in these two methods. |
| Back to `2/1` | The edit did not persist. Two reads cannot identify the writer. |
| Error, different string or different user | Stop and compare against the backup before making any further change. |

**Why did the `3/3` workaround affect blur?** In `v:1,c:3,g:3`, `v` selects a record version, `c` is the CPU rating and `g` is the GPU rating. Both `g:2` and `g:3` pass this GPU check. `v:1,c:3,g:1` still produces gray. The literal string `v1;c3;g3` fails validation and led to a reconstructed `2/1` in the replay. [Compare the recorded calls for both panels](../../data/software-tier-gates/lavender/branches.tsv).
