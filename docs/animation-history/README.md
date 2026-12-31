# Animation History

[Project](../../README.md) · [Animation Viewpoint](animation-viewpoint.md) · [Tiếng Việt](animation-viewpoint.vi.md) · [Evidence](../../data/animation-history/viewpoint/roms.tsv)

A phone can use one transition when opening an app from an icon and a different one when unlocking back into that same app. This history follows the window that moves, the component that moves it and the firmware in which the behavior changes.

## Animation Viewpoint

**Why does the foreground app shrink on a Redmi Note 11S while it grows on a Redmi Note 11?** Both HyperOS 1 Android 13 samples select the same resource name. Their starting scales sit on opposite sides of 100%. The [Redmi Note 11S case](animation-viewpoint.md#the-fleur-exception) traces the change to two successive sampled MIUI 14 Global builds and follows it into HyperOS.

| Period in this sample | What the firmware establishes |
| --- | --- |
| [MIUI 9 and 10](animation-viewpoint.md#before-subtle) | A vertical offset on Mi 8, an eligible 400 ms scale on Mi 9, and the same scale file behind a different fingerprint path on Redmi Note 8 Pro. |
| [MIUI 12.5 and 13](animation-viewpoint.md#parallel-android-branches) | A slide with fade and a centered expansion coexist across Android versions. Two Global Redmi Note 11 builds on the same day differ. |
| [MIUI 14 and HyperOS 1 on Android 13](animation-viewpoint.md#the-fleur-exception) | Only `fleur` carries the centered 109.99755859375% → 100% variant of `_subtle.xml` in 95 builds. |
| [HyperOS 1 to 4](animation-viewpoint.md#when-systemui-controls-the-surface) | On Android 14 the same XML survives a change to the remote completion callback. Later SystemUI code animates the app surface directly. |

These periods overlap. The dates come from OTA build metadata. The earliest observation in a sample is an upper bound on when the implementation existed.

## Related transitions

For a tap on an icon, a Home gesture or a Recents transition, see [Animation and gesture gates](../software-tier-gates/animation.md) and [Launcher history](../launcher/README.md). For the unlock case, [check a local framework-res.apk](animation-viewpoint.md#reproduce-the-comparison) and then establish which path ran.
