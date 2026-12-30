# Software Tier Gates

[Project](../../README.md) · [SurfaceFlinger](surfaceflinger.md) · [Advanced textures](advanced-textures.md) · [Reproduction](reproduction.md)

A **software tier gate** is a decision a component makes using a device rating, a capability, a saved preference or a policy exception. The same phone can pass a Launcher animation check, fail the Advanced textures support check and receive yet another decision for a particular app.

The most useful question is **which component made this decision on this build, with which inputs?** This section follows the decision from the firmware to a particular View. The [Launcher catalog](../launcher/catalog.md) retains its own G001–G146 identifiers.

## Start with one discrepancy

On the 14T Pro EEA build `OS4.0.2.0.XNNEUXM`, line 312 of `/product/etc/build.prop` ships `persist.sys.advanced_visual_release=2`. Running Xiaomi's ARM64 `SurfaceFlinger::initAdvancedTextureProps()` in isolation with that file's inputs requests **release 6**. On the 14T Global build `OS4.0.2.0.XNEMIXM`, the same experiment requests **no writes**. On the Xiaomi 17 Global build `OS4.0.6.0.XPCMIXM` it requests release 6 **and** a true default.

| HyperOS 4 sample | V1 CPU/GPU | V2 CPU/GPU/device | Product support / release / default | Requests made by the function |
| --- | --- | --- | --- | --- |
| Xiaomi 14T · Global | 4/4 | 2/2/2 | all three absent | None |
| Xiaomi 14T Pro · EEA | 5/5 | 3/3/3 | true / 2 / false | Support true, release 6, bionic true |
| Xiaomi 17 · Global | 6/6 | 4/4/4 | all three absent | Support true, release 6, bionic true, default true |

These runs use the getter fallback when a key is missing. All three runs use overlay off. **No write leaves any existing value intact.** A running phone can also reflect previous modifications, service ordering, write permissions and cached state. The table does not measure a completed boot.

[Product lines](../../data/software-tier-gates/properties.tsv) · [Native records](../../data/software-tier-gates/native.json) · [Interactive offline explorer](../../reports/en/Software-Tier-Gates.html) · [All 1,750 traces](../../data/software-tier-gates/cases.tsv)

## Identify the gate

| Question | Deciding component | Evidence |
| --- | --- | --- |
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
| `Settings.System.deviceLevelList` | Legacy consumers, including Launcher paths | In `v:1,c:3,g:3`, `v:1` selects a record. The raw 3/3 is a legacy rating. |
| `persist.sys.computility.cpulevel` and `.gpulevel` | SurfaceFlinger on the seven sampled HyperOS 3 and 4 builds | The lower of the two V1 ratings. A 4/4 pair gives a minimum of 4. |
| `persist.sys.computilityV2.devicelevel` | The sampled HyperOS 4 writer | A separate input. Neither V2 CPU nor V2 GPU is read directly by this function. |
| `persist.sys.advanced_visual_release` | Several View APIs and other graphical consumers | A version of the visual feature set. SurfaceFlinger can write it. |
| `Settings.Secure.background_blur_enable` | Settings and WindowManager | User choice. The presence of a stored choice alone does not establish capability. |

Launcher 1383 has property validation and runtime API paths of its own. The SurfaceFlinger function studied here reads neither Computility version year nor the legacy list directly. A relation between *producers* of these inputs remains an open question. Editing the legacy list alone gives no basis for predicting a new visual release.

## Evidence boundary

The sample includes [13 OTA builds](../../data/software-tier-gates/roms.tsv) across `fuxi`, `degas`, `rothko` and `pudding`. Two MIUI 14 controls and four HyperOS 1–2 builds provide historical evidence. Four HyperOS 3 and three HyperOS 4 builds supply the executable tests. This sample overlaps earlier firmware studies. Counts across studies cannot simply be added.

[Reproduce the checks](reproduction.md) to distinguish shipped text, static references, isolated execution, predicted behavior and observations on a device. The data does not establish who chose each device rating, battery or frame-time costs, factory interventions or an OEM motive.
