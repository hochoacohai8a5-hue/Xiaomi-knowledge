# UI history · From MIUI 12 Beta to HyperOS 1

[Power menu](../README.md) · **English** / [Tiếng Việt](README.vi.md) · [26 firmware records](../../../data/power-menu/roms.tsv) · [DEX locations](../../../data/power-menu/routes.tsv)

**The Redmi Note 11S changed menus within MIUI 14.** On Global `V14.0.3.0.TKEMIXM`, SystemUI rejects the slider plugin. On `V14.0.4.0.TKEMIXM` the same method proceeds to the package checks. Both builds use Android 13, identify SystemUI as `20220714.0` and ship the same four-button theme archive.

That short transition explains why a phone's Android version, the MIUI label on its box and the plugin version each give incomplete answers.

> [!NOTE]
> The beta history comes from contemporary reporting. The 26 Global recovery builds below were inspected statically. Their stock routes predict **11 grids and 15 sliders** with working bundled components. The separate [activation experiment](../get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.md) has **no physical-device test results**.

## What changed on screen

| Four-button grid | Vertical slider |
| --- | --- |
| Airplane mode and silent mode above reboot and power off. The French labels are `Mode Avion`, `Silencieux`, `Redémarrer` and `Éteindre`. | A central handle moves up to power off and down to reboot. Airplane mode and silent mode are absent from this control. |
| Xiaomi's `MiuiGlobalActions` loads the MAML theme archive at `/system/media/theme/default/powermenu`. Its `manifest.xml` places the labels. The partition that stores the archive can vary. | The bundled package `miui.systemui.plugin` declares `miui.systemui.globalactions.GlobalActionsPlugin`. Its `showGlobalActions()` opens `MiuiGlobalActionsDialog`, which creates `SliderView`. |

All 26 samples retain the four labels and slider code. An installed APK proves that the implementation is present. Selecting it also requires a request to reach SystemUI, a working provider, the correct extension and a plugin the host accepts.

## Rollout timeline

Dates here are UTC build dates from OTA metadata. A rollout can reach users later. Rows give boundaries in this sample, not a release calendar for every region.

| Period | Evidence and limits |
| --- | --- |
| November 2020 · MIUI 12 Beta | [AnTuTu](https://www.antutu.com/doc/123611) documents the two gestures in `20.11.17`. [MIUIPolska](https://miuipolska.pl/nowy-wyglad-menu-zasilania-oraz-sterowania-glosnoscia-w-miui/) reports restricted activation, missing Android 10 support at the time and a change by Xiaomi.eu for its own beta. We did not extract that beta or establish that it used the later Global check. |
| 2021–22 · MIUI 12.5 and 13 on Android 11 | Mi 11 `V12.5.11.0.RKBMIXM` and Redmi Note 11 `V13.0.16.0.RGCMIXM` route international builds to the grid. Redmi Note 10 `V12.5.5.0.RKGMIXM` calls the old menu directly. |
| 2023–24 · Android 12 | The four Android 12 builds on `spes`, `mojito`, `fleur` and `fog` filter the component in SystemUI. Redmi Note 10 `V14.0.9.0.SKGMIXM` still has this filter on 16 June 2024. |
| 2023 · MIUI 14 on Android 13 | Some products remove the filter during a point update. Other products still ship it with the same Android base. The paired observations below show the difference. |
| HyperOS 1 | The filter is absent in all four samples across three codenames. This supports convergence in the sample. It cannot establish that every Xiaomi SKU, region or update received it. |

### MIUI 14 by device

| Device | Last sampled grid before the listed transition | First sampled slider in this comparison |
| --- | --- | --- |
| Redmi 10C · `fog` | `V13.0.8.0.SGEMIXM` · 11 May 2023 · Android 12 | `V14.0.2.0.TGEMIXM` · 9 June 2023 · Android 13 |
| Redmi Note 11S 4G · `fleur` | `V14.0.3.0.TKEMIXM` · 25 May 2023 | `V14.0.4.0.TKEMIXM` · 12 July 2023 |
| Redmi Note 11 · `spes` | `V14.0.2.0.TGCMIXM` · 27 May 2023 | `V14.0.3.0.TGCMIXM` · 21 July 2023 |
| Redmi Note 12 4G · `tapas` | `V14.0.14.0.TMTMIXM` · 7 September 2023. `V14.0.7.0.TMTMIXM` also rejects the plugin. | `OS1.0.2.0.UMTMIXM` · 10 December 2023 · Android 14 |

The `fleur` and `spes` transitions keep Android 13 on both sides. On `fog` and `tapas` the Android base changes too, so those pairs alone cannot isolate a single update as the first rollout.

### The same plugin produces different predictions

| Global MIUI 14 · Android 13 | Redmi Note 11 · `spes` | Redmi Note 12 4G · `tapas` |
| --- | --- | --- |
| Build | `V14.0.4.0.TGCMIXM` | `V14.0.14.0.TMTMIXM` |
| Plugin version | `14.0.1.54.0` | `14.0.1.54.0` |
| Plugin SHA-256 prefix | `3d495ab01473` | `3d495ab01473` |
| Theme SHA-256 prefix | `0e30d76f9905` | `0e30d76f9905` |
| SystemUI SHA-256 prefix | `02f91ddfe5` | `c7f61c6983` |
| Host decision | Proceeds to package checks | Rejects GlobalActions on the international build |
| Expected UI | Slider | Grid |

Both full plugin and theme hashes match in the [firmware table](../../../data/power-menu/roms.tsv). Updating that APK alone cannot remove a check executed by its host. No hardware score or `deviceLevelList` lookup appears in the specific branch shown here. The code establishes the condition. It does not establish Xiaomi's business motive.

## Four implementations of the old route

| Lab name | Decision point in the examined builds | What happens |
| --- | --- | --- |
| `direct11` · SDK 30 | `services.jar` · `PhoneWindowManager.showGlobalActionsInternal` | `mojito` constructs `MiuiGlobalActions` at `0x0004` and calls it at `0x0019`. A change confined to `GlobalActions.showDialog` misses the initial call. |
| `policy11` · SDK 30 | `services.jar` · `GlobalActions.showDialog` | On `spes` and `venus` the provider availability check precedes `miui.os.Build.IS_INTERNATIONAL_BUILD` at `0x0016`. The branch at `0x0018` sends international builds to the old menu. |
| `loader12` · SDK 31 | `MiuiSystemUI.apk` · `PluginInstanceManager$PluginHandler.handleLoadPlugin` | The host reads `miuix.os.Build.IS_INTERNATIONAL_BUILD` at `0x003f`, gets the class name at `0x0043` and returns null at `0x004f` on a match. The later class read at `0x0054` is needed for loading. |
| `loader13` · SDK 33 | `MiuiSystemUI.apk` · `PluginActionManager.loadPluginComponent` | The corresponding offsets are `0x002b`, `0x002f` and `0x003b`. On the later `fleur` build, `0x002b` already reads the package name. |

These names label four paths that lead to the grid. The `plugin` rows in the table describe the passing comparison group. Addresses count 16-bit DEX code units from the start of a method. They are unsuitable as universal byte patches.

```mermaid
flowchart TD
    A[Power menu request] --> B{Framework route}
    B -->|Direct or international legacy| C[MIUI grid in system_server]
    B -->|Provider| D[SystemUI GlobalActions extension]
    D --> E{Host accepts slider plugin?}
    E -->|Yes| F[GlobalActionsPlugin and SliderView]
    E -->|No| G[Build-specific default]
    G -->|Sampled Android 12 and 13| H[MIUI grid in SystemUI]
    G -->|Sampled HyperOS Android 14| I[GlobalActionsDialogLite]
```

The diagram follows the normal request. Provider failure and a delayed framework fallback are separate events. On `policy11` the provider path schedules a five-second timeout. `onGlobalActionsShown()` cancels it. An acknowledgement does not identify which view was drawn.

### What SystemUI checked

Simplified from two locations in the affected Android 12 and 13 hosts, after the component is enabled and before the remaining package checks.

```java
boolean international = modDevice.contains("_global");  // ro.product.mod_device
if (international && component.getClassName().contains("GlobalActions")) {
    return null;
}
```

The class name matches `GlobalActions` even though the package is on the plugin allowlist. The check reads a ROM property, so changing the display language or selecting another Settings region leaves this predicate intact.

### HyperOS 1 still has different defaults

On Android 13, `fleur` builds `OS1.0.1.0.TKEMIXM` and `OS1.0.9.0.TKEMIXM` and `spes OS1.0.5.0.TGCMIXM` keep `MiuiGlobalActions` as the SystemUI default. On Android 14, `tapas OS1.0.2.0.UMTMIXM` uses `GlobalActionsDialogLite`. All four still carry the older theme archive. An identical visible slider can hide a different failure path.

Keep both identifiers when looking up a build. All four OTA names start with `OS1.` but the fingerprints use `V816.`. For example, the `spes` package `OS1.0.5.0.TGCMIXM` records `V816.0.5.0.TGCMIXM` in its fingerprint.

[Check the evidence offline](../../../data/power-menu/README.md) · [Sources and AOSP comparisons](../../../docs/sources.md#power-menu) · [Build a one-boot experiment](../get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.md)
