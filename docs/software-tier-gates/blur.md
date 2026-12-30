# Blur in Launcher and the framework

[Software Tier Gates](README.md) · [Animations](animation.md) · [Advanced textures](advanced-textures.md) · [SurfaceFlinger](surfaceflinger.md)

A blurred dock, three-layer Recents blur and the Advanced textures switch have different requirements. Record the surface first. The Launcher rules below come from standalone build **8.01.03.1383**. The framework examples come from the separate [HyperOS 4 firmware study](advanced-textures.md).

## Which part of the UI changed?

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
