# Xiaomi 14T · the missing device override

[Project](../../README.md) · [Device levels](../framework/device-levels.md) · [Advanced textures](advanced-textures.md) · [Software Tier Gates](../software-tier-gates/README.md) · [Discover and App Vault](../software-tier-gates/app-vault.md) · [Ads and highEndPhone](../software-tier-gates/ads.md)

**The platform classification stays at 2/2 in all ten Global samples. The device exception changes.** In the five HyperOS 1 builds, `degas` overrides both components to 3. In the subsequent five samples, a missing or malformed legacy setting reconstructs as `v:1,c:2,g:2` under the extracted defaults.

This is a static comparison for Xiaomi 14T (`degas`, Dimensity 8300-Ultra, `mt6897`). The OTA metadata also lists `XIG07` on some builds. The calculation below uses the Global `degas` identity. Other SKUs and regional overlays require a separate check.

For a phone that currently reports exactly `v:1,c:2,g:2`, follow the reversible ADB procedure in [English](../guides/xiaomi-14t-animation.md) or [Tiếng Việt](../guides/xiaomi-14t-animation.vi.md). It includes separate checks for persistence and for a change in Launcher behavior.

## Timeline

Dates come from the OTA `post-timestamp` in UTC. They can differ from public release dates. Each result assumes the corresponding product identity, a missing or invalid key and no competing writer. The [OTA index](../../data/roms/ota.tsv) contains the direct URLs and metadata hashes.

| Global build | UTC date | Lookup property | Paired entries | Matching override | Rebuilt CPU/GPU |
| --- | --- | --- | ---: | --- | --- |
| OS1.0.2.0.UNEMIXM | 2024-07-15 | `ro.product.device` | 21 | `degas` at 21 | 3/3 |
| OS1.0.4.0.UNEMIXM | 2024-07-31 | `ro.product.device` | 21 | `degas` at 21 | 3/3 |
| OS1.0.6.0.UNEMIXM | 2024-09-12 | `ro.product.device` | 21 | `degas` at 21 | 3/3 |
| OS1.0.7.0.UNEMIXM | 2024-10-18 | `ro.product.device` | 21 | `degas` at 21 | 3/3 |
| OS1.0.8.0.UNEMIXM | 2024-11-15 | `ro.product.device` | 21 | `degas` at 21 | 3/3 |
| OS2.0.2.0.VNEMIXM | 2024-12-18 | `ro.product.name` | 21 | None | 2/2 |
| OS2.0.3.0.VNEMIXM | 2025-01-23 | `ro.product.name` | 22 | None | 2/2 |
| OS2.0.208.0.VNEMIXM | 2025-12-17 | `ro.product.name` | 21 | None | 2/2 |
| OS3.0.3.0.WNEMIXM | 2026-01-07 | `ro.product.device` | 22 | None | 2/2 |
| OS4.0.2.0.XNEMIXM | 2026-12-17 | `ro.product.device` | 27 | None | 2/2 |

## Pinpointing the change

`framework-ext-res.apk` holds two ordered arrays, `white_list_device` and `white_list_device_level`. Join them **by position** before comparing releases. Sorting them independently destroys the mapping.

| Apktool location in `res/values/arrays.xml` | OS1.0.8.0.UNEMIXM | OS2.0.2.0.VNEMIXM |
| --- | --- | --- |
| `mt6897` in middle CPU / GPU arrays | 7416 / 7432 | 7348 / 7366 |
| Entry 21, device | 10066 · `degas` | 9626 · `peridot` |
| Entry 21, level | 10089 · `v:1,c:3,g:3` | 9649 · `v:1,c:2,g:2` |

The first 20 pairs match exactly. The last pair changes. At the same boundary MiuiBooster switches from `ro.product.device` to `ro.product.name`. The sampled Global identity for that lookup is `degas_global`. Neither spelling occurs in the new list. The later return to `ro.product.device` therefore cannot restore the override by itself. No replacement for these arrays was identified in the sampled `MiuiFrameworkResOverlay.apk` files.

See the [ordered values](../../data/roms/arrays.json), [XML lines](../../data/roms/resource-items.tsv), [overlay names](../../data/roms/overlay-arrays.tsv) and [selected property lines](../../data/roms/properties.tsv). In the OS4 vendor file a generic `ro.board.platform=common` at line 44 precedes the `degas` section with `mt6897` at line 237. A first-match search would give the wrong input for this reconstruction.

## Why an OTA and a fresh setup can diverge

On OS2.0.2.0, `com.miui.performance.DeviceLevelUtils.initDeviceLevel` reads the setting at smali line 1567. It checks the format at 1597, enters the default path at 1604 when needed, reads back at 1612 and parses at 1617. The fallback compares the product exactly at 950 and writes the result at 1045. The [per-build locations](../../data/roms/booster.tsv) identify the corresponding reads and writes in the other nine builds.

| Starting state on OS2.0.2.0 | Result along this path |
| --- | --- |
| Valid `v:1,c:3,g:3` survived an OTA | Parse 3/3. No rebuild is needed. |
| Valid `v:1,c:2,g:2` already present | Parse 2/2. |
| Missing or invalid key at initialization | The platform supplies 2/2, there is no matching override, and the code attempts to persist 2/2. |

The firmware therefore supplies a concrete mechanism for different outcomes on the same build. A normal reboot does not imply that the setting was cleared. A factory reset can change the starting state, but this study has no time-ordered capture of the reset or of another process overwriting a valid record.

## Three checks in bundled Launcher APKs

### OS1.0.4.0 · 4.39.14.8290

In `QuickstepAppTransitionManagerImpl.startClosingWindowAnimators`, lines 3289–3335, the simple path skips acquisition of a `FloatingIconView` for the close target and selects `startInGestureThread` over `startInMainThread`. Other conditions precede that block.

### OS2.0.2.0 · 5.39.31.10335

MIUIX maps CPU/GPU levels 1, 2, 3 to 0, 1, 2. On the observed path the smaller component wins. With no other override, 3/3 gives F=2 and `isUseSimpleAnim()` false, while 2/2 gives F=1 and true. `dipper` and `peridot` occur in the complete-animation list. `degas` does not.

The product file sets `persist.sys.hyper_transition=true` at line 216. `DeviceConfig` populates the quick-start flag at 536. Even with this enabled, `FastLaunchUtils.isSupportFastLaunch` checks simple animation at 137. A rejection sends `StateManager.onLauncherStartActivity` to `WindowElement` at 1140 instead of `FastLaunchWindowElement` at 1123. Passing this check leaves Android version, target view, multi-window and other constraints.

### OS4.0.2.0 · 8.01.03.348

This shipped APK has a different hash from 1383. In its `libapp.so`, `_deviceLevelFromFolme` starts at `0xa02f9c`. `supportsStackStyle` starts at `0xa07328`, calls `isHighOrAbove` at `0xa0735c` and reaches the V2 comparison at `0xa073e0`. The packaged device level of 2 fails the threshold of 3. The V1 CPU/GPU values remain 4/4. See [binary identities](../../data/roms/bundled-launchers.tsv) and [symbol locations](../../data/roms/locations.tsv).

The standalone APKs show additional `degas` treatment. Build 8367 recognizes its digest for gesture hit areas, 2408/2372 for the MediaTek download-icon filter, and 1383 contains the name in region lists. None supplies the missing framework resource entry. See [G135–G136](../launcher/catalog.md#g135) and [G064](../launcher/catalog.md#g064).

### HyperOS 4 with the 1383 update

The [14T recording study](../software-tier-gates/degas.md) · [Tiếng Việt](../software-tier-gates/degas.vi.md) separates a two-phone blur comparison from landscape launches and a selected Stack layout after a reported V2 change to 4/4/4. The two rating checks in standalone 1383 already pass at device level 3. A saved Stack preference can be rewritten when eligibility is lost. The earlier legacy CPU/GPU experiment on this page does not test these decisions.

## Field reports and unresolved causes

Reports describe a loss of 3/3 after resets, differences across batches and an alleged second provisioning of 3/3 using an internal tool. Those reports motivate the comparison. The OTA contents cannot identify a factory process, establish a second write or prove a company-wide minimum animation rule for the Xiaomi series. The change in pair 21 also leaves the reason for the edit unresolved.

A useful follow-up would compare dated captures of the **same** device and installed Launcher before and after an ordinary OTA, with the restore history recorded. Distinguishing a rebuild from an active overwrite needs a timeline of the key and evidence identifying the writer. No reset is required to use the [read-only collector](../methods.md).
