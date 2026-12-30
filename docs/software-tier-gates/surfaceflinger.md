# How SurfaceFlinger assigns Advanced textures properties

[Software Tier Gates](README.md) · [Framework consumers](advanced-textures.md) · [How to reproduce](reproduction.md)

The graphics stack contains both readers and writers. A string reference establishes that a binary contains a key. A call to `property_get_bool` shows a read. A trace of `property_set` identifies a write request and its value. Only a device observation can establish the effective state at a particular time.

## Earlier readers

All 13 sampled `/system_ext/etc/build.prop` files declare `ro.surface_flinger.supports_background_blur=1`. It cannot discriminate between the 14T and 14T Pro. Android documents the [cross-window blur mechanism](https://source.android.com/docs/core/display/window-blurs) separately and records removal of that property in Android 17 QPR2. Its presence in a vendor file does not prove enforcement on all platform versions.

### MIUI 14 and HyperOS 1 on Xiaomi 13

| Global build | Android | Exact Xiaomi support literal in libsurfaceflinger | Three Xiaomi WindowManager markers in miui-services.jar |
| --- | --- | --- | --- |
| `V14.0.9.0.TMCMIXM` | 13 | Absent | 0/3 |
| `V14.0.6.0.UMCMIXM` | 14 | Absent | 0/3 |
| `OS1.0.9.0.UMCMIXM` | 14 | Present | 3/3 |

The last two builds hold the phone and Android major version constant. HyperOS 1 is the earliest observed combination of `persist.sys.background_blur_supported` in the compositor and `background_blur_enable`, `computeBlurConfiguration` and `setDefaultBlurConfigIfNeeded` in the service DEX files. This comparison cannot date the first appearance on every Xiaomi branch or rule out other MIUI blur implementations. [Marker table](../../data/software-tier-gates/markers.tsv)

### HyperOS 1 and 2 on the 14T family

On HyperOS 1, both `OS1.0.8.0.UNEMIXM` (14T) and `OS1.0.8.0.UNNMIXM` (Pro) contain the readers. Only the Pro product file declares support true, default false and `background_blur_version=2`. The Xiaomi 13 HyperOS 1 file also contains these three declarations. The older key and the later `advanced_visual_release` are distinct.

Selected calls inside `android::renderengine::skia::SkiaRenderEngine` are listed below. Addresses point to the AArch64 call instruction in the ELF. The constructor reads support and default through `property_get_bool`. The third column of calls shows how it reads `persist.sys.background_blur_setting`.

| Build | Support read | Default read | Setting read | Getter for the setting |
| --- | --- | --- | --- | --- |
| `OS1.0.9.0.UMCMIXM` | `0x40725c` | `0x407270` | `0x407284` | `property_get_int32` |
| `OS1.0.8.0.UNEMIXM` | `0x52c394` | `0x52c3a8` | `0x52c3bc` | `property_get_int32` |
| `OS1.0.8.0.UNNMIXM` | `0x52c154` | `0x52c168` | `0x52c17c` | `property_get_int32` |
| `OS2.0.208.0.VNEMIXM` | `0x59e644` | `0x59e658` | `0x59e66c` | `property_get_bool` |

On the HyperOS 2 sample, `chooseBlurType` also calls `property_set` for `background_blur_setting` at `0x59ede4`. It reads support at `0x59edf4` and the default at `0x59ee0c`. This native state key differs from the per-user Secure preference `background_blur_enable`. See [21 selected Skia call sites](../../data/software-tier-gates/skia.tsv).

The literal function name `initAdvancedTextureProps` was absent from the six earlier libraries. Other initialization code could still exist under different names. No HyperOS 3 or 4 formula is backported to these samples.

## Native writer

In all seven later libraries, the dynamic function `android::SurfaceFlinger::initAdvancedTextureProps()` has call sites in `SurfaceFlinger::init()` and `SurfaceFlinger::binderDied(...)`. A call site in a death handler alone does not establish the frequency or circumstances of invocation.

| Model | Build | Android | Function VA | Call in init | Call in binderDied |
| --- | --- | --- | --- | --- | --- |
| 14T | `OS3.0.3.0.WNEMIXM` | 16 | `0x44b660` | `0x44fae0` | `0x44b624` |
| 14T Pro | `OS3.0.304.0.WNNMIXM` | 16 | `0x43bf50` | `0x43f664` | `0x43bf14` |
| 17 | `OS3.0.5.0.WPCMIXM` | 16 | `0x42cda8` | `0x4307e0` | `0x42cd74` |
| 17 | `OS3.0.337.0.XPCMIXM` | 17 | `0x4958dc` | `0x498444` | `0x4958c0` |
| 14T | `OS4.0.2.0.XNEMIXM` | 17 | `0x51e880` | `0x5213c4` | `0x51e7f0` |
| 14T Pro | `OS4.0.2.0.XNNEUXM` | 17 | `0x51ea80` | `0x5215c4` | `0x51e9f0` |
| 17 | `OS4.0.6.0.XPCMIXM` | 17 | `0x4fb524` | `0x4fddf8` | `0x4fb4a4` |

All addresses refer to `/system_ext/lib64/libsurfaceflinger.so` in the specified build, before relocation. The 14T Pro HyperOS 4 sample is EEA. All other native tests use Global builds. [Function sizes, callers and SHA-256](../../data/software-tier-gates/native.json)

### Branch inputs and outputs

The tables omit the common `persist.sys.` prefix. Let `L = min(computility.cpulevel, computility.gpulevel)`, `D = computilityV2.devicelevel` and `O = background_blur_supported_overlay`. Missing integer ratings default to −1. The overlay defaults to false. This is a boolean property, separate from any Android overlay package name.

| Column | Property |
| --- | --- |
| Support | `background_blur_supported` |
| Release | `advanced_visual_release` |
| Bionic | `bionic_material_supported` |
| Default | `background_blur_status_default` |

**A dash means no write to that key.** A false or zero value represents an explicit write. This distinction matters on an upgraded phone.

### HyperOS 3

| L | O | Support | Release | Bionic | Default |
| --- | --- | --- | --- | --- | --- |
| 5 | off | true | 4 | — | — |
| 5 | on | false | 0 | — | — |
| 6 | off | true | 4 | — | true |
| 6 | on | true | 4 | — | false |
| Any other | either | — | — | — | — |

Three of the four libraries also read the existing `advanced_visual_release` with fallback 0. The test grid varies CPU, GPU, D and O. The reduced model describes the observed writes. The product run on the Pro starts at release 2 and requests 4. The four samples do not read D inside this function.

### HyperOS 4

The writer exits early when O is true. With O false it performs **exact comparisons**. The top branch wins when both V1 and V2 match different rows.

| Condition, evaluated in order | Support | Release | Bionic | Default |
| --- | --- | --- | --- | --- |
| O on | — | — | — | — |
| L = 6 or D = 4 | true | 6 | true | true |
| D = 3 | true | 6 | true | — |
| Remaining cases | — | — | — | — |

On the 14T Global ELF, inspect the overlay branch at `0x51e8e4`, lower-value selection at `0x51e8ec`, compares at `0x51e8f0`, `0x51e8f4` and `0x51e900`, then the default decision at `0x51e968`. The common three writes are followed by a conditional fourth write. [Executable model](../../tools/verify_tiers.py)

## What changes between releases

The following results use each product file as the initial property store. The two 14T Pro rows span different regions. For a same-model, same-region, same-Android comparison, use the last two Xiaomi 17 rows.

| Build | L | D in file | Release in file | Release requested | Default requested |
| --- | --- | --- | --- | --- | --- |
| `OS3.0.3.0.WNEMIXM` | 4 | absent | absent | — | — |
| `OS4.0.2.0.XNEMIXM` | 4 | 2 | absent | — | — |
| `OS3.0.304.0.WNNMIXM` | 5 | absent | 2 | 4 | — |
| `OS4.0.2.0.XNNEUXM` | 5 | 3 | 2 | 6 | — |
| `OS3.0.5.0.WPCMIXM` | 6 | absent | absent | 4 | true |
| `OS3.0.337.0.XPCMIXM` | 6 | 4 | absent | 4 | true |
| `OS4.0.6.0.XPCMIXM` | 6 | 4 | absent | 6 | true |

**The V2 data arrived before this consumer switched to it.** Xiaomi 17 on Android 17 already ships D = 4 in the HyperOS 3 sample. Only the HyperOS 4 sample reads it here. The product examples both have L = 6, so isolating the D branch requires changing a single input in the emulator.

### Counterexamples to simple thresholds

- Hold V1 at 4/4 and O off. On HyperOS 4, D = 2 produces no writes. D = 3 produces three, D = 4 produces four and D = 5 produces none. The last input tests a boundary outside the observed commercial range.
- With D = 2, 6/5 gives L = 5 and no writes on HyperOS 4. A 6/6 pair gives four. A synthetic 7/7 pair gives none.
- With L = 6 and D = 3 the V1 equality still requests default true. D = 3 alone leaves the default untouched.
- On HyperOS 3, L = 5 with O on explicitly writes support false and release 0. The same overlay on HyperOS 4 preserves prior values.

These traces explain why increasing every number or treating a missing declaration as a forced disable can mispredict the outcome. See the [framework path](advanced-textures.md) for the other decisions between a property request and visible pixels.
