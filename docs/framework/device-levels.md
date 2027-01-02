# How Xiaomi classifies a device

[Project](../../README.md) · [14T firmware timeline](../devices/xiaomi-14t.md) · [Gate catalog](../launcher/catalog.md)

The same number can mean different things in different consumers. Record the source, component, version and scale with every value. In particular the `v:1` in a legacy list selects an entry. It has no relationship to the name Computility V1.

## The three inputs in Launcher 1383

| Input | Source | Interpretation |
| --- | --- | --- |
| V0 CPU/GPU | `Settings.System.deviceLevelList`, key 1 | Raw 1/2/3 becomes Dart 0/1/2. Unknown maps to −1. |
| V0 overall | Legacy RAM, CPU and GPU | The internal path uses the minimum of all three. |
| V1 property | `persist.sys.computility.{version,cpulevel,gpulevel}` | Accept years 2024–2050 and two values in 1–6. Use the lower value. Dart uses 0 for unknown. |
| V1 runtime | `ComputilityLevel_get_computility_level` and version API | A separate API result. A caller can see −1 even when another source has a value. |
| V2 property | `persist.sys.computilityV2.devicelevel` | 1 low, 2 mid, 3 high, 4 ultra. Unknown is −1. |
| V2 runtime | `ComputilityLevel_get_computility_level_v2` and version API | Native fallback can ask this source directly. |

Dart initialization reaches V2, V1, then V0 at `0x1f5b49c`, `0x1f5b4d0` and `0x1f5b504`. This order does not make V0 a fallback used only when the others fail. Later callers read different fields. In the 14T Global OS4 MiuiBooster, `updateDeviceLevel` calculates the V1 minimum. `updateDeviceLevelV2` accepts the device level separately. There is no general V1-to-V2 conversion here.

## SurfaceFlinger uses a different policy

[Software Tier Gates](../software-tier-gates/README.md) separates Launcher classification from the graphics writer. In the sampled HyperOS 4 libraries, with the overlay off, `initAdvancedTextureProps` requests support, visual release 6 and bionic material when the lower V1 rating is exactly 6 or the V2 device rating is exactly 3 or 4. Only V1 minimum 6 or V2 device 4 also requests default on. The function never reads the legacy string directly. See [HyperOS 3 and 4 branch tables](../software-tier-gates/surfaceflinger.md#branch-inputs-and-outputs) for the overlay behavior and the earlier rule.

## The legacy list still has consumers

The [Redmi Note 7 Global on MIUI 12.5](../devices/redmi-note-7.md) illustrates why the overload matters. With a simulated 4 GiB RAM input and `v:1,c:2,g:2`, MiuiBooster returns **1** from `getDeviceLevel(1)` and **2** from `getDeviceLevel(1, 3)`. The latter asks specifically for GPU. SystemUI caches that 2 and requests blur in both panels. The overall rating can remain low throughout the change.

For a hands-on comparison on `degas`, see [changing the saved 2/2 entry and restoring it](../guides/xiaomi-14t-animation.md). A single-entry write replaces the entire list. Preserve any additional version entries.

For the MiuiBooster builds in the [ten-ROM comparison](../../data/roms/builds.tsv) the key lives in the System settings namespace. Example records are `v:1,c:3,g:3` and `v:1,c:2,g:2`. Both pass the format check. The component range is 1–3. The validator permits lists with multiple version entries. A well-formed list can still lack a requested version.

```mermaid
flowchart TD
    read["Read deviceLevelList"] --> valid{"Present and valid?"}
    valid -->|Yes| parse["Parse saved list"]
    valid -->|No| platform["Look up CPU and GPU by platform"]
    platform --> match{"Matching product override?"}
    match -->|Yes| pair["Take paired override"]
    match -->|No| base["Keep platform levels"]
    pair --> save["Write and read back"]
    base --> save
    save --> parse
    parse --> consume["Resolve requested entry"]
```

This diagram covers initialization with accessible resources and successful writes. On OS4, `ro.product.cpulevel` and `ro.product.gpulevel` also take priority in the respective getters when nonnegative. A saved string alone cannot establish the value returned to every caller. The Rust implementation in 1383 has its own resource and Settings path. The [ROM table](../../data/roms/booster.tsv) documents the Java implementation separately.

## Which check actually runs?

For 1383 the letters below are notation local to this research. They are useful when one effect works and a second one fails.

| Predicate | Decision | Example consumer |
| --- | --- | --- |
| F | `min(mapped CPU, mapped GPU)`. RAM excluded. | Recents task lock and shadow |
| L | Low overall, one of seven hashes, Lite, Middle or positive API RAM through 4 GiB | Widget bitmap limit |
| L+ | L plus another device digest | Unlock animation |
| A | Force digest, or F exactly 0 or 1 outside the 14 exemptions | General simple animation and Recents overlay |
| B | V1 runtime API via the bridge and a four-name exception | No-source opening, pre-start and default rate |
| C | Native V1 property with a different fallback | Fast launch and wallpaper duration |

**Do not replace `F == 0 or F == 1` with `F <= 1`.** Unknown is −1 and would incorrectly match the second expression. The internal RAM tier rounds physical bytes up to GiB, then uses 1 through 4 GiB, 2 through 6 GiB and 3 above that. A zero reading falls into its first bucket while the separate low-RAM helper requires a positive value. Rust's Middle policy also checks the regional configuration. See [G001–G018](../launcher/catalog.md#g001).

### Two open/close paths can disagree

| Condition | B, Dart-facing result | C, native result |
| --- | --- | --- |
| V1 API unavailable or −1 | False | Depends on the property path |
| V1 API 1 | True | Depends on the property path |
| Other V1 API value | True only for `spring`, `breeze`, `sky`, `light` | Depends on the property path |
| V1 property 1 | Depends on the API | True |
| V1 property 2–6 | Depends on the API | True only for `spring` |
| V1 property unusable | Depends on the API | Require V2 API 1 or native Lite/Middle, excluding `beryl`, `citrine` and `tanzanite` |

For example, with both V1 sources at 4 on `breeze`, B is true and C is false. That can suppress a source-based launch on the Dart side while the native fast-launch gate remains open. The window manager can still reject it. See [G016–G024](../launcher/catalog.md#g016).

### Exceptions have a scope

- The 14 names in [G137](../launcher/catalog.md#g137) survive from the five DEX builds into [the Dart pool at 0x8e18](../../data/launcher/Dart-pool.tsv). They include `dipper` (Mi 8), `duchamp` and `peridot`. `degas` is absent.
- `peridot` bypasses the F clause of A and also occurs in the [three-layer blur exclusion](../launcher/catalog.md#g138). These decisions can both apply.
- `dipper` surviving in code is evidence of retained policy. It establishes neither an official HyperOS update nor a performance guarantee for the Mi 8.
- `degas` and `tapas` share entries in region logic in 1383. No graphics tier follows from that membership. Likewise, a product line, common SoC or a model-specific recognition path cannot stand in for the decision on a particular feature.

The [Redmi Note 12 4G trace](../software-tier-gates/tapas.md) records RAM level 1, Folme level 2 and Computility level 6 in a single Launcher process. See the [runtime inputs](../../data/software-tier-gates/tapas/inputs.tsv) before comparing this case with Launcher 1383.

## Worked examples

Assume no force digest, ordinary phones outside the exception lists, no Lite/Middle flag and no other overrides. These examples exercise the predicates, without making a prediction about final rendering.

| Raw CPU/GPU | RAM API | V1 property | V2 device | F | A | Wallpaper level test | Stack level test |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 2/2 | 12 | 4 | 2 | 1 | True | Pass | Fail |
| 3/3 | 12 | 4 | 2 | 2 | False | Pass | Fail |
| 2/2 | 12 | 4 | 3 | 1 | True | Pass | Pass |
| 3/3 | 4 | 5 | 3 | 2 | False | Pass | Pass |

In the last row L is true through the RAM test. The multi-window transition element still fails because it needs both A and L false. In the first two rows changing the saved CPU/GPU pair can change A while the Stack result stays fixed. This is the key distinction for [Xiaomi 14T](../devices/xiaomi-14t.md).
