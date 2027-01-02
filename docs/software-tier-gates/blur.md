# Blur in SystemUI, Launcher and the framework

[Software Tier Gates](README.md) · [Animations](animation.md) · [Advanced textures](advanced-textures.md) · [SurfaceFlinger](surfaceflinger.md)

Start with the surface that changed. The Control Center, Launcher dock and Advanced textures switch have different owners and different requirements.

On [Redmi Note 12 4G with Screenshot Blur enabled](tapas.md#what-the-phone-reported), the background remained blurred while the dark fill behind individual tiles and notifications disappeared. The task bitmap used during app switching belongs to a separate Launcher path.

## MIUI 12.5 Control Center

[Restore blur and undo the edit](../guides/redmi-note-7-blur.md) · [Hướng dẫn khôi phục tiếng Việt](../guides/redmi-note-7-blur.vi.md) · [ROM and DEX evidence](../devices/redmi-note-7.md)

On **Redmi Note 7 Global `V12.5.1.0.QFGMIXM` (Android 10)**, the legacy `Settings.System.deviceLevelList` affects more than Launcher animation. SystemUI caches the GPU rating from `getDeviceLevel(1, 3)`. Both the Control Center and the notification shade call `isLowGpuDevice()` when applying their blur ratio. The ROM declares `ro.miui.has_real_blur=1`, yet a GPU rating of 1 still selects a solid gray fill at full expansion.

| Version 1 CPU/GPU | Both panels fully open in the replay | What changed |
| --- | --- | --- |
| `2/1` | Opaque `#FF6E6E6E` | Reconstructed default for `sdm660` |
| `3/1` | Opaque `#FF6E6E6E` | Higher CPU alone |
| `2/2` | `SurfaceControlCompat.setBlur` | Higher GPU alone |
| `3/3` | Same blur request | Community workaround changes both fields |

The smallest change from the reconstructed default is **`v:1,c:2,g:1` → `v:1,c:2,g:2`**. Check the actual stored value before editing. The [528 traces](../../data/software-tier-gates/lavender/branches.tsv) establish the branch taken with mocked Android calls. Visible blur on hardware, Android 11 and other ROMs require separate checks.

## Which part of the UI changed?

The following Launcher rules come from standalone build **8.01.03.1383**. The framework examples come from the separate [HyperOS 4 firmware study](advanced-textures.md).

| Surface or decision | Relevant branch in 1383 |
| --- | --- |
| Background blur | [G043](../launcher/catalog.md#g043) tests `persist.sys.background_blur_supported` and requires Secure `background_blur_enable` to be 1. The HyperOS 4 path also reads style. |
| Recents | [G044–G046](../launcher/catalog.md#g044) add three-layer exclusions, a simple-animation path and a separate window-blur helper. A phone can pass the first test and fail the next. |
| Dock | [G047–G048](../launcher/catalog.md#g047) select `glassOs4` for enabled background blur with HyperOS 4 or later and style 1. Other enabled cases use `miuiXOs3Blur`. With background blur off, the code can still try basic blur before falling back to normal. |
| Folders | [G050](../launcher/catalog.md#g050) checks animation policy on one rate path and V2 on another. The values in those helpers do not measure the display refresh rate. |
| Widget background | [G072](../launcher/catalog.md#g072) tests blur and OS conditions. [Opening the widget picker](app-vault.md#why-home-can-still-add-widgets) uses a separate package and metadata check. |

**Worked example.** A user reports that the dock is blurred but Recents lacks three layers. Check the basic dock fallback and the [G138 exclusions](../launcher/catalog.md#g138) before inferring a changed device level. On `peridot` the exclusion applies even though a separate [animation exception](animation.md#three-independent-checks-in-1383) exists.

## From the user switch to a rendered surface

1. Check [support and visibility](advanced-textures.md#switch-visibility) and any [native startup requests](surfaceflinger.md#native-writer). An absent line in a property file leaves other writers possible.
2. Compare the active user's Secure setting with [WindowManager's computed configuration](advanced-textures.md#user-state). Explicit off is Secure 0 and computed blur 2 in the sampled implementation.
3. Identify the rendering package and complete [material mask](advanced-textures.md#package-policy). The embedded entries for `com.android.systemui` and `miui.systemui.plugin` differ in the glass bit.
4. Check the specific Launcher or framework consumer. Permission to use a material alone cannot establish that a particular View drew it.

Use the [read-only graphics collector](../../tools/collect-14t.sh) for the firmware study. The RSA search and ad tiers do not supply these blur decisions.
