# Advanced textures on Xiaomi 14T and 14T Pro

[Project](../../README.md) · [14T timeline](xiaomi-14t.md) · [Source register](../sources.md)

**The FAQ cannot establish availability on a given build.** Xiaomi's Vietnamese and Global support pages instruct owners of both models to enable Advanced textures. The paired firmware files differ, and the Settings app examined on 14T Global explicitly removes the preference when the support flag resolves to false.

## What the product files cannot tell us

The [Software Tier Gates study](../software-tier-gates/README.md) extends this comparison to the component that can write the properties. On 14T Pro EEA `OS4.0.2.0.XNNEUXM`, the product file starts at release 2. Running `initAdvancedTextureProps` in isolation with those inputs requests release 6 and bionic support while leaving the default false. On 14T Global `OS4.0.2.0.XNEMIXM`, the function requests no writes. This is different from clearing a previous value.

The paired files below and the [seven emulated builds](../software-tier-gates/surfaceflinger.md#native-writer) have different coverage. In particular, the 14T in the HyperOS 4 product pair is EEA. The 14T in the native test is Global. See [user state and package filters](../software-tier-gates/advanced-textures.md) for the other checks.

## The four FAQ pages

| Locale | Xiaomi 14T | Xiaomi 14T Pro | Body length before model normalization |
| --- | --- | --- | --- |
| Vietnamese | [KA-507393](https://www.mi.com/vn/support/faq/details/KA-507393/) | [KA-507383](https://www.mi.com/vn/support/faq/details/KA-507383/) | 626 / 631 characters |
| Global English | [KA-503761](https://www.mi.com/global/support/faq/details/KA-503761/) | [KA-503763](https://www.mi.com/global/support/faq/details/KA-503763/) | 701 / 705 characters |

For the archived comparison, take the introduction through the battery warning, strip HTML, decode entities and normalize whitespace. Replace “14T Pro” with “14T” and, in Vietnamese, “Bộ Xiaomi” with “Máy Xiaomi”. Each locale then has a single text digest across the two models.

The original comparison found **four byte-identical images**, each 661,212 bytes with SHA-256 `c9d382415aec6c0626c39614724c12f5f32f7fde25357ddee8e97439b6e2da2d`. The three panels show 09:22, 01:07 and 10:03. No model or firmware identifier establishes which phone produced them. This supports reuse of the guide and illustration. The direction of copying remains unknown. [Image URLs and normalized hashes](../../data/textures/faq.tsv) preserve the comparison without mirroring the screenshots.

## Three paired product partitions

The table describes selected lines from `/product/etc/build.prop`. A dash means no value recorded in these extracts. “Absent” refers specifically to the support key in that file. It is different from a literal false declaration.

| Region and build | Model | `background_blur_supported` | `background_blur_status_default` | V1 CPU/GPU | V2 CPU/GPU/device |
| --- | --- | --- | --- | --- | --- |
| Global OS1.0.8.0.UNEMIXM | 14T | Absent | — | — | — |
| Global OS1.0.8.0.UNNMIXM | Pro | true | false | — | — |
| Global OS3.0.305.0.WNEMIXM | 14T | Absent | — | 4/4 | — |
| Global OS3.0.304.0.WNNMIXM | Pro | true | false | 5/5 | — |
| EEA OS4.0.2.0.XNEEUXM | 14T | Absent | — | 4/4 | 2/2/2 |
| EEA OS4.0.2.0.XNNEUXM | Pro | true | false | 5/5 | 3/3/3 |

The keys above use the `persist.sys.` prefix. HyperOS 3 uses adjacent release numbers. The OS4 pair uses EEA, while the following Settings inspection uses **Global**. The Pro files include blur version 2 on OS1 and `advanced_visual_release=2` on OS3 and OS4. The 14T files include `add_blurnoise_supported=true`, which is a different key.

The paired findings separate capability from the initial toggle state. They also contradict a proposed universal requirement of V1 level 6 for a firmware declaration of support. The 14T and Pro use different SoCs and firmware configurations, so the comparison cannot isolate V1 level 4 as the sole cause. See [property values and line numbers](../../data/textures/properties.tsv) and [OTA URLs, operations and file hashes](../../data/textures/pairs.tsv).

## Global OS4.0.2.0.XNEMIXM on degas

The six inspected property files span `mi_ext`, `odm`, `product`, `system`, `system_ext` and `vendor`. The extraction found no declaration of `persist.sys.background_blur_supported`, `persist.sys.bionic_material_supported` or `persist.sys.advanced_visual_release` in those six files. The system_ext file does declare `ro.surface_flinger.supports_background_blur=1` at line 81. That covers a lower layer of the rendering stack.

| Component of the Global build | Location in the decoded class | Consequence |
| --- | --- | --- |
| `MiuiDisplaySettings` | 632, 648–662 | Read the background blur and bionic material capability booleans, both defaulting to false. |
| `MiuiDisplaySettings.onCreate` | 3262–3300 and 3318–3326 | Remove `background_blur_enable` when background support is false and `background_blur_mode` when material support is false. |
| `MiuiAdvancedTextureSource` | 50–86 | Return an empty list when support is false. Otherwise read the Secure setting and associate it with Advanced textures. |
| `MiuiAdvancedTextureSetter` | 168–189 | Check the support flag again in the setter. |
| `ViewRootImpl` and `WindowManagerServiceImpl` | 13859–13887 and 733–759 respectively | Read their own blur and material properties. |

The [graphics file manifest](../../data/software-tier-gates/files.tsv) identifies the exact Settings APK by SHA-256 `66ce8b3556aac1185e56e3b44a16d79c78db578435b0a3f23c79343a9e2eb933`. See [code locations](../../data/roms/locations.tsv). This digest applies to the indicated Global build. The Xiaomi 17 comparison uses a different APK. Imports, persistent values and services can provide properties outside the six files.

## Four separate questions

1. Does the compositor support background blur? Check the platform flag and [Android's window blur documentation](https://source.android.com/docs/core/display/window-blurs).
2. Does Settings expose Advanced textures? Check the support property and preference removal code for that build.
3. Is the effect enabled? Check `secure/background_blur_enable` and the active user.
4. Which renderer will Launcher use? Check the actual APK, style, device filters and per-surface paths. See [G043–G051](../launcher/catalog.md#g043) and [G067–G077](../launcher/catalog.md#g067).

The [China HyperOS 4 page](https://hyperos.mi.com/) limits Soft Glass and interactive lighting by model, chip and software. A Launcher helper named `isGlassMaterialSupported` cannot establish the complete software experience for a Global SKU.

## Field observations

A stock 14T was reported to lack the switch. Reports of a level of 6 or visible effects after earlier software modification belong in a separate comparison group. A prior change can survive an OTA. Neither a screenshot nor a single current value establishes how it was obtained. No unmodified-device runtime dump is included here.
