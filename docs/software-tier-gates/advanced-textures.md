# Advanced textures from Settings to a View

[Software Tier Gates](README.md) · [Blur by surface](blur.md) · [Native writer](surfaceflinger.md) · [14T vs Pro and the FAQ](../devices/advanced-textures.md) · [Method descriptors](../../data/software-tier-gates/methods.tsv)

**Showing a switch, enabling an effect and allowing a material on a particular View are separate decisions.** The paths below use the Global Xiaomi 14T `OS4.0.2.0.XNEMIXM` unless a comparison is specified. The method index identifies classes and signatures on that build. [File hashes](../../data/software-tier-gates/files.tsv) define the coverage of each comparison.

## Switch visibility

In `Settings.apk`, `string/background_blur_enable` is “Advanced textures” in English, “Họa tiết nâng cao” in Vietnamese and “高级材质” in Chinese. The Vietnamese FAQ uses “Kết cấu nâng cao”. The adjacent `background_blur_mode` entry selects a visual style. The two controls have different capability checks.

| Decision in MiuiDisplaySettings | Source | When false |
| --- | --- | --- |
| Expose Advanced textures | `persist.sys.background_blur_supported` | Remove `background_blur_enable` |
| Expose the style control | `persist.sys.bionic_material_supported` | Remove `background_blur_mode` |

Both property reads use false as fallback. The 14T and Xiaomi 17 Global Settings implementations inspected here share these checks. A key can be absent in a product file and still be supplied by another writer. On 14T Global the isolated native run makes no writes. If support remains absent, the Settings fallback explains the missing switch. On 17 Global the native function requests support despite the same absence in the product file.

## User state

1. During `onSystemReady`, `WindowManagerServiceImpl.setDefaultBlurConfigIfNeeded` checks support, reads `Settings.Secure.background_blur_enable` with fallback −1 and checks `background_blur_status_default`. It writes 1 only on the supported, unset (−1), default-on branch. A saved 0 survives this branch.
2. When support and bionic are both true, the missing-style branch initializes `material_style_selected` to 1. It sets `material_style` to 1 when the Secure switch is 1, otherwise −1. This initialization path differs from a user toggling the feature.
3. `MiuiDisplaySettings.notifyBackgroundBlurStatusChanged` writes the Secure switch. With bionic support, turning it off sets the active style to −1. Turning it on restores `material_style_selected`, with fallback 0. The UI maps 0 to Frosted glass and 1 to Soft glass.
4. `DisplayContentStubImpl.onSettingsObserverChange` and `computeBlurConfiguration` propagate the selection. When support is available and the state changes, a background callback reaches `notifySFBlurChanged` and `setBlurActivated`.

| Secure value for the current user | Computed blur value | Interpretation |
| --- | --- | --- |
| 1 | 1 | Explicitly enabled |
| 0 | 2 | Explicitly disabled |
| Missing, −1 or another value | 1 if `blurEnabled`, otherwise 0 | Use the internal fallback |

The 14T SystemUI helper `MiBlurCompat.getBackgroundBlurOpened(Configuration)` tests support and reads the blur field for value 1. Comparing the Secure value directly with `Configuration.blur` would get the explicit off case wrong.

`ViewRootImpl.initProperties` caches device properties. A value read in an ADB shell later may differ from the state a process already initialized. Android also [loads persistent properties during startup](https://android.googlesource.com/platform/system/core/+/refs/heads/main/init/property_service.cpp). Neither a saved choice nor an isolated function call resolves the complete boot order.

## Package policy

On the three HyperOS 4 builds, `MiuiCameraCoveredManagerService.initPassWindowBlurFilterData` queries `MiuiSettings.SettingsCloudData.getCloudDataSingle` for `passwindow_blur_filter`. A null cloud result selects the embedded `PASSWINDOW_BLUR_FILTER_DEFAULT_DATA`. All three embedded maps contain the same [29 packages](../../data/software-tier-gates/packages.tsv). No live cloud response was collected.

In the 14T and Xiaomi 17 Global `miui-framework.jar` files, `ViewRootImplStubImpl` resolves the package mask as follows.

1. A null or empty package name returns 0. A valid name with `persist.sys.enabled_passwindow_blur_filter` false receives all material bits before device filtering. The filter defaults to true.
2. With filtering enabled, `getMaterialTypeEntry` checks the debug map first. The implementation includes the property `persist.sys.debug_passblur_material_map`.
3. Otherwise `getMaterialTypeMap` consults its cache or requests `getPassWindowBlurFilterData` via `GetCameraOccupierStub`. The parsed service map supplies the package entry.
4. An unmatched nonempty package falls back to `0x16`. The missing-package fallback differs from a missing-cloud response, which selects the service's embedded list.

| Group | Mask | Pass blur 0x01 | Blur blend 0x02 | Gradient 0x04 | Glass 0x08 | Glass bloom 0x10 |
| --- | --- | --- | --- | --- | --- | --- |
| 14 entries including `com.miui.home`, `com.android.systemui` and `com.android.camera` | `0x1f` | Yes | Yes | Yes | Yes | Yes |
| 15 entries including `com.android.settings`, `com.miui.gallery` and `miui.systemui.plugin` | `0x17` | Yes | Yes | Yes | No | Yes |
| Unmatched name with filtering on | `0x16` | No | Yes | Yes | No | Yes |

The separate `glass` and `glass_bloom` bits explain why observing bloom does not establish access to the glass material. SystemUI and its plugin have different entries. The package name passed by the caller determines which entry is relevant.

## Device filtering and rendering

`View.getMiSupportedMaterialTypes` returns 0 when MiBlur support is false. Otherwise it takes the resolved package mask through `filterByDeviceCapability`. Missing bionic support clears `0x08`. Missing gradient support clears `0x04`.

**One property has two jobs.** In all three HyperOS 4 framework samples, `ViewRootImpl.initProperties` reads `persist.sys.background_blur_status_default` into `sSupportGradientBlur`. WindowManager also uses that property for initial user state. Enabling the user switch alone cannot change the cached gradient capability.

For a worked example, take the common embedded Launcher mask `0x1f`. Assume matching package resolution, successful native writes, no later overrides, and fresh capability reads. The Pro prediction uses the shared map and the inspected Pro View checks. The Pro package resolver was not separately extracted.

| Sample | Predicted support / bionic / gradient | Result after View filtering |
| --- | --- | --- |
| 14T Global with no other property source | false / false / false | `0x00` |
| 14T Pro EEA, product default false retained | true / true / false | `0x1b` |
| Xiaomi 17 Global, default true requested | true / true / true | `0x1f` |

These are conditional mask calculations. No rendered frames were measured. A caller must request the effect, and an individual API can still impose its own conditions. In the three examined frameworks, `View.setGlassBloom`, `View.setMiBloomStroke` and `View.setMiColorAdjust` check MiBlur support and visual release ≥ 4 before forwarding work to RenderNode. These three APIs do not justify a universal release 6 requirement. On Xiaomi 17, `libhwui.so` also references the support property in `android::uirenderer::MiBlurBlendUtils::init` at ELF VA `0x5d87b8`.

## Diagnosing a report

| Observation | First evidence to collect |
| --- | --- |
| No switch on a stock build | Exact build and region, support property, Settings version and its preference removal branch |
| Switch present, effect off | Current user's Secure value, default flag, observed blur configuration |
| Blur visible but style absent | Bionic capability and the separate style preference |
| Launcher and Gallery look different | Actual package argument, service map, device mask and requested View API |
| Same build behaves differently after an OTA | Prior changes, before/after property values and process restart history |

Use the [read-only collection procedure](reproduction.md#on-a-phone). A single screenshot cannot identify a writer, establish the device's factory state or measure GPU headroom.
