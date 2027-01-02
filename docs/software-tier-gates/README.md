# Software Tier Gates

[Project](../../README.md) · [Service evidence](service-reproduction.md) · [Graphics evidence](reproduction.md) · [Launcher catalog](../launcher/catalog.md)

A **software tier gate** is a decision a component makes using a device rating, a capability, a saved preference or a policy exception. To explain a missing feature, identify the component, the build and the inputs it actually reads.

## Find your topic

| Topic | Question |
| --- | --- |
| [Xiaomi 14T · HyperOS 4](degas.md) · [Tiếng Việt](degas.vi.md) | Why can a phone show blur yet lack landscape rotation and Stack? [Recordings and ARM64 checks](../../data/software-tier-gates/degas/README.md) |
| [Redmi Note 12 4G](tapas.md) · [Tiếng Việt](tapas.vi.md) | Why can Home recover a fly-in and lose the icon on a settled swipe? [Trace and verification](../../data/software-tier-gates/tapas/README.md) |
| [Tapas Kitchen](../../tools/tapas-kitchen/README.md) · [Tiếng Việt](../../tools/tapas-kitchen/README.vi.md) | Build, scope, verify and remove separate 11727 and 11770 profiles. Experimental source only. |
| [Animation](animation.md) | Did Launcher accept the event and which transition did it choose? |
| [Control Center blur on MIUI 12.5](blur.md#miui-125-control-center) | Why does changing the GPU rating alone switch two Redmi Note 7 panels away from gray? |
| [Launcher blur](blur.md#which-part-of-the-ui-changed) | Why can the dock be blurred while Recents lacks three layers? |
| [Super Wallpaper](super-wallpaper.md) | How could the Redmi Note 8 Pro and Note 10S run Geometry without a whitelist entry, and why did the old update method stop working? |
| [Advanced textures](advanced-textures.md) | Does Settings expose the control, and can this View use the material? |
| [SurfaceFlinger and Computility](surfaceflinger.md) | What does the native writer request on HyperOS 3 and 4? |
| [Google Revenue Share V3/V4](google-revenue-share.md) | Which init file sets the service tier, and what happens when two generations coexist? |
| [Google Discover](google-discover.md) | Can a saved provider override a Google default? |
| [App Vault and widgets](app-vault.md) | How can an app lose its icon while keeping the widget picker? |
| [Ads and recommendations](ads.md) | How do Mi Browser, GetApps and App Vault suppress specific requests? |
| [RSA feature readers](ad-readers.md) | Which of 27 packages make local decisions, and which only record the tier? |

## One phone can pass different checks

On Global `OS4.0.2.0.XNEMIXM` the Xiaomi 14T illustrates why the reader matters. Each row below uses a different definition of eligibility.

| Decision | 14T observation | Evidence |
| --- | --- | --- |
| Legacy CPU/GPU | Missing-key reconstruction gives 2/2. A retained value can differ | [Ten Global OTAs](../devices/xiaomi-14t.md) |
| Service policy | The same search and feature tiers as Xiaomi 17. App Vault takes its high-end branch | [Init and DEX](google-revenue-share.md#how-the-rom-selects-a-tier) |
| Google provider | The tier3 path skips the saved choice in the ordinary Global replay | [ARM64 routes](google-discover.md#default-versus-enforced-routing) |
| Widget catalog | App Vault declares compatibility version 1, meeting the Launcher's threshold | [Dart and manifest](app-vault.md#why-home-can-still-add-widgets) |
| Graphics | Computility V2 device level 2. No startup writes in the isolated test below | [Native writer](surfaceflinger.md#native-writer) |

The service study compares three Global OTAs on Android 17. Two overlap the 13-build graphics study. The [Launcher catalog](../launcher/catalog.md) retains its G001–G146 IDs and its own set of standalone samples.

## Start with one discrepancy

On the 14T Pro EEA build `OS4.0.2.0.XNNEUXM`, line 312 of `/product/etc/build.prop` ships `persist.sys.advanced_visual_release=2`. Running Xiaomi's ARM64 `SurfaceFlinger::initAdvancedTextureProps()` in isolation with that file's inputs requests **release 6**. On the 14T Global build `OS4.0.2.0.XNEMIXM`, the same experiment requests **no writes**. On the Xiaomi 17 Global build `OS4.0.6.0.XPCMIXM` it requests release 6 **and** a true default.

| HyperOS 4 sample | V1 CPU/GPU | V2 CPU/GPU/device | Product support / release / default | Requests made by the function |
| --- | --- | --- | --- | --- |
| Xiaomi 14T · Global | 4/4 | 2/2/2 | all three absent | None |
| Xiaomi 14T Pro · EEA | 5/5 | 3/3/3 | true / 2 / false | Support true, release 6, bionic true |
| Xiaomi 17 · Global | 6/6 | 4/4/4 | all three absent | Support true, release 6, bionic true, default true |

These runs use the getter fallback when a key is missing. All three runs use overlay off. **No write leaves any existing value intact.** A running phone can also reflect previous modifications, service ordering, write permissions and cached state. The table does not measure a completed boot.

[Product lines](../../data/software-tier-gates/properties.tsv) · [Native records](../../data/software-tier-gates/native.json) · [Interactive offline explorer](../../reports/en/Software-Tier-Gates.html) · [All 1,750 traces](../../data/software-tier-gates/cases.tsv)

## Identify the graphics gate

| Question | Deciding component | Evidence |
| --- | --- | --- |
| Which rating controls the gray background on Redmi Note 7 Global? | SystemUI compares the GPU field of version 1 with level 1 | [Android 10 replay](../devices/redmi-note-7.md) · [Restore](../guides/redmi-note-7-blur.md) · [Tiếng Việt](../guides/redmi-note-7-blur.vi.md) |
| How did the old 14T CPU/GPU entry become 2/2 or 3/3? | MiuiBooster, platform arrays, device overrides and saved System settings | [Ten Global OTAs](../devices/xiaomi-14t.md) |
| Which tier affects a Launcher animation or stacked Recents? | The installed MiuiHome version, including Dart and native consumers | [Device classification](../framework/device-levels.md) and [Launcher history](../launcher/README.md) |
| When did Xiaomi's material controls appear in these samples? | SkiaRenderEngine and Xiaomi extensions to WindowManager | [MIUI 14 to HyperOS 2](surfaceflinger.md#earlier-readers) |
| Who requests a new visual release at startup? | SurfaceFlinger, using V1 on HyperOS 3 and a combination of V1 and V2 on HyperOS 4 | [Branch tables and addresses](surfaceflinger.md#native-writer) |
| Why is the switch missing despite the FAQ? | Settings reads the support flag and can remove the preference | [Paired 14T and Pro study](../devices/advanced-textures.md) |
| Why can an available option be off? | WindowManager assigns defaults and Settings persists the user's choice | [Runtime state](advanced-textures.md#user-state) |
| Why can two apps on one phone render different materials? | A package map, View capability checks and individual rendering APIs | [Package filters](advanced-textures.md#package-policy) |

## Keep the scales separate

| Input | Consumer in this research | What its value means |
| --- | --- | --- |
| `ro.com.miui.rsa.search` and `ro.com.miui.rsa.feature` | Launcher and App Vault | Service policy for a specific consumer. A value of `tier3` says nothing about V2 device level 3. |
| `Settings.System.deviceLevelList` | Legacy consumers, including MIUI 12.5 SystemUI on the Note 7 and selected Launcher paths | In `v:1,c:3,g:3`, `v:1` selects a record. The raw 3/3 is a legacy rating. |
| `persist.sys.computility.cpulevel` and `.gpulevel` | SurfaceFlinger on the seven sampled HyperOS 3 and 4 builds | The lower of the two V1 ratings. A 4/4 pair gives a minimum of 4. |
| `persist.sys.computilityV2.devicelevel` | The sampled HyperOS 4 writer | A separate input. Neither V2 CPU nor V2 GPU is read directly by this function. |
| `persist.sys.advanced_visual_release` | Several View APIs and other graphical consumers | A version of the visual feature set. SurfaceFlinger can write it. |
| `Settings.Secure.background_blur_enable` | Settings and WindowManager | User choice. The presence of a stored choice alone does not establish capability. |

Launcher 1383 has property validation and runtime API paths of its own. The SurfaceFlinger function studied here reads neither Computility version year nor the legacy list directly. A relation between *producers* of these inputs remains an open question. Editing the legacy list alone gives no basis for predicting a new visual release.

## Evidence boundary

The [RSA audit](ad-reproduction.md) covers seven firmware samples including the three Global ROMs used for Discover. It separates APK contents from ZIP metadata and compares 1,580 APK reads. Only App Vault and App Finder contain all three strings `ro.com.miui.rsa.feature`, `tier3` and `highEndPhone` in the examined packages.

The graphics study includes [13 OTA builds](../../data/software-tier-gates/roms.tsv) across `fuxi`, `degas`, `rothko` and `pudding`. Two MIUI 14 controls and four HyperOS 1–2 builds provide historical evidence. Four HyperOS 3 and three HyperOS 4 builds supply the executable tests. This sample overlaps earlier firmware studies. Counts across studies cannot simply be added.

[Reproduce the graphics checks](reproduction.md) to distinguish shipped text, static references, isolated execution, predicted behavior and observations on a device. The data does not establish who chose each device rating, battery or frame-time costs, factory interventions or an OEM motive.
