# Evidence index

[Project](../README.md) · [Methods](../docs/methods.md) · [Source register](../docs/sources.md)

Tables use UTF-8 and tabs. Keep IDs, digests, literal strings and addresses as text. Empty fields indicate unrecorded data. [SHA256SUMS](SHA256SUMS) covers data and report files with paths relative to the repository root. It provides a consistency check for this snapshot.

## Power menu

[Evidence guide](power-menu/README.md) · [26 ROMs and file digests](power-menu/roms.tsv) · [Decision methods and offsets](power-menu/routes.tsv) · [UI history](../ui/ui%20power%20menu/ui%20history/README.md)

The 26 Global builds include 11 predicted grids and 15 predicted sliders. The [experimental controller](../tools/power-menu/README.md) accepts only the 11 exact grid profiles. Device behavior remains untested.

## Animation History

[Animation Viewpoint](../docs/animation-history/animation-viewpoint.md) · [Data guide](animation-history/viewpoint/README.md) · [Local APK checker](../tools/viewpoint.py)

| Files | What to look up |
| --- | --- |
| [ROMs](animation-history/viewpoint/roms.tsv) and [resource matrix](animation-history/viewpoint/resources.tsv) | 95 builds across ten codenames, UTC build times and 846 lock-screen XML entries. |
| [Member hashes](animation-history/viewpoint/members.tsv) and [typed values](animation-history/viewpoint/values.tsv) | Exact scale words, parent-relative translations and animation timing. |
| [Methods](animation-history/viewpoint/methods.tsv) and [properties](animation-history/viewpoint/properties.tsv) | Selected DEX, ODEX and VDEX locations, listing hashes and Android 13 remote animation defaults. |

## Software Tier Gates

[Study](../docs/software-tier-gates/README.md) · [Global services](#global-services) · [Graphics reproduction](../docs/software-tier-gates/reproduction.md) · [English offline explorer](../reports/en/Software-Tier-Gates.html)

| Files | What to look up |
| --- | --- |
| [roms.tsv](software-tier-gates/roms.tsv), [files.tsv](software-tier-gates/files.tsv) | 13 OTA identities, region, Android SDK, metadata digests and 92 extraction-relative file records. |
| [markers.tsv](software-tier-gates/markers.tsv) | Support property literal and writer name in SurfaceFlinger, plus three service DEX markers. 1 means present, 0 means absent and a dash means the JAR was not sampled. |
| [properties.tsv](software-tier-gates/properties.tsv) | Selected declarations and one-based line numbers in the extracted files. A missing row is scoped to the files and keys inspected. |
| [skia.tsv](software-tier-gates/skia.tsv) | 21 direct SkiaRenderEngine sites on HyperOS 1 and 2. `arg_va` locates the ADD instruction forming the key address and `call_va` identifies the getter or setter call. |
| [native.json](software-tier-gates/native.json) | Seven function records, ELF addresses, static callers, getter fallbacks, initial properties and requested writes. |
| [cases.tsv](software-tier-gates/cases.tsv) | 250 isolated trials per library. A dash in an output means no write. |
| [methods.tsv](software-tier-gates/methods.tsv), [packages.tsv](software-tier-gates/packages.tsv) | 28 reference DEX signatures on Global 14T and the shared 29-package HyperOS 4 fallback with five material bits. |

### Xiaomi 14T on HyperOS 4

[English](../docs/software-tier-gates/degas.md) · [Tiếng Việt](../docs/software-tier-gates/degas.vi.md) · [Evidence guide](software-tier-gates/degas/README.md)

[Source register](software-tier-gates/degas/sources.tsv) for the public comparison and private observations, plus [64 ARM64 sites](software-tier-gates/degas/arm64-1383.tsv) across two libraries. The [single-APK check](../tools/check_degas_1383.py) verifies the V2 key, instruction bytes and 25 direct calls in 1383.

### Redmi Note 12 4G on HyperOS 2

[English](../docs/software-tier-gates/tapas.md) · [Tiếng Việt](../docs/software-tier-gates/tapas.vi.md) · [Evidence guide](software-tier-gates/tapas/README.md)

Six Global packages, two 208 framework samples compared in depth, [nine experimental handoffs](software-tier-gates/tapas/parallel.tsv) and [18 close events](software-tier-gates/tapas/events.tsv) on one 4 GB phone. Use the [stage labels](software-tier-gates/tapas/trace.tsv) to distinguish the bundled Launcher from the 14T update.

### Super Wallpaper

[Activation history and Geometry comparison](../docs/software-tier-gates/super-wallpaper.md) · [Source register](../docs/sources.md#super-wallpaper)

Join these tables on `sample`, then match `array_id` to the device list. Each sample is one Global recovery build. The letter identifies the same ROM throughout this study. The owner's observations are documented separately from these static records.

| Files | What to look up |
| --- | --- |
| [roms.tsv](software-tier-gates/super-wallpaper/roms.tsv) | 20 MIXM builds, Android release and corresponding API, firmware index date, published MD5 and public recovery URL. Nine full downloads have ZIP SHA-256 values. The other eleven used selected ranges. |
| [wallpaper.tsv](software-tier-gates/super-wallpaper/wallpaper.tsv) | 16 distinct MiWallpaper APKs across 20 builds. The support provider uses the exact authority `com.miui.miwallpaper.wallpaper`. The service count includes only embedded services declaring `miui.service.wallpaper.SuperWallpaperService`. |
| [arrays.tsv](software-tier-gates/super-wallpaper/arrays.tsv) | Three ordered device arrays, stored once per distinct list. `base_enable` in the APK table is the unmodified WallpaperT boolean. An empty field means this check does not apply to that older implementation. |
| [themes.tsv](software-tier-gates/super-wallpaper/themes.tsv) | 12 paired Themes APKs. The two checks refer to the menu method. Activity flags refer to that APK's manifest. Flags use 1 for present and 0 for absent. The catalog flag in the Wallpaper table records the Geometry package name only. |
| [methods.tsv](software-tier-gates/super-wallpaper/methods.tsv) | 46 method records with DEX filename, hexadecimal `code_item` byte offset and signature. Instruction positions in the article are measured in 16-bit code units from the first instruction. |

### MIUI 12.5 on Redmi Note 7 Global

[Case study and reproduction](../docs/devices/redmi-note-7.md) · [Vietnamese explorer](../reports/vi/Redmi-Note-7-Global-Control-Center.html)

This Android 10 block OTA is separate from the 13-build graphics set above. All files below refer to `V12.5.1.0.QFGMIXM`.

| Files | What to look up |
| --- | --- |
| [rom.txt](software-tier-gates/lavender/rom.txt), [files.tsv](software-tier-gates/lavender/files.tsv), [arrays.txt](software-tier-gates/lavender/arrays.txt) | Firmware identity, package versions, nine file digests and base CPU/GPU arrays for `sdm660`. |
| [methods.tsv](software-tier-gates/lavender/methods.tsv), [callsites.tsv](software-tier-gates/lavender/callsites.tsv) | 68 DEX method offsets in bytes and nine calls to `isLowGpuDevice()` with positions in 16-bit code units. |
| [levels.tsv](software-tier-gates/lavender/levels.tsv), [branches.tsv](software-tier-gates/lavender/branches.tsv) | 33 classifier results and 528 SystemUI traces. `None` means an absent key. `observed_calls` records mocked API calls during Dalvik replay. |

### Global services

[Google Revenue Share](../docs/software-tier-gates/google-revenue-share.md) · [Replay and DEX verification](../docs/software-tier-gates/service-reproduction.md)

| Files | What to look up |
| --- | --- |
| [builds.tsv](software-tier-gates/services/builds.tsv) | Three MIXM OTAs, product names, package identities and download URLs. |
| [firmware.tsv](software-tier-gates/services/firmware.tsv) | Client ID line, active RSA file, search and feature tiers, client IDs, hashes and Dart file offsets. |
| [app-vault-calls.tsv](software-tier-gates/services/app-vault-calls.tsv) | 37 selected call sites in two DEX files. Duplicate rows preserve separate invocations in one method. |
| [switch.tsv](software-tier-gates/services/switch.tsv) | 1,080 ARM64 trials for permission to switch provider. |
| [routing.tsv](software-tier-gates/services/routing.tsv) | 324 ARM64 trials for Google routing, with ordered reads and intercepted Settings writes. |

For the two trial tables, blank inputs represent empty strings and blank write lists mean no intercepted request. Group by library SHA-256. Two Launcher packages contain the same Rust build. Synthetic cross-device and conflicting-property cases do not describe shipped defaults.

### Advertising and recommendations

[Decision paths](../docs/software-tier-gates/ads.md) · [Package catalog](../docs/software-tier-gates/ad-readers.md) · [Reproduction and matrix legend](../docs/software-tier-gates/ad-reproduction.md)

| Table | How to use it |
| --- | --- |
| [builds.tsv](software-tier-gates/ads/builds.tsv) and [init.tsv](software-tier-gates/ads/init.tsv) | Join on `rom`. The four additional builds extend the three Global service samples. The expected partition hash is from the manifest. |
| [coverage.tsv](software-tier-gates/ads/coverage.tsv) | Counts by path. `apk_with_plain_dex` counts APKs with at least one detected DEX. `bytes_read` includes other archives. |
| [matrix.tsv](software-tier-gates/ads/matrix.tsv) | 27 packages and one JAR. Each reference identifies its build and version. Only `file`, `dex` and `key` count as reads of the property. |
| [calls.tsv](software-tier-gates/ads/calls.tsv) | Selected class, method, field and ARM64 locations. Join on `file_sha256`. The first column lists samples sharing those exact file bytes. |
| [getapps-regions.tsv](software-tier-gates/ads/getapps-regions.tsv) | Legacy and V4 group membership and the base enable list for GetApps. The digest covers the raw resource. |
| [inventory.tsv.xz](software-tier-gates/ads/inventory.tsv.xz) | Archive inventory. Join by `rom`, `partition`, `path`. Directory records describe only ZIP metadata. Blank package IDs are possible, including JARs. |
| [members.tsv](software-tier-gates/ads/members.tsv) and [dex.tsv.xz](software-tier-gates/ads/dex.tsv.xz) | Member names use `!` as an archive boundary. Member digests cover decompressed bytes. One token row records presence, regardless of occurrence count. |

For each DEX set, sort the triples of member path, integer size and SHA-256. Hash the UTF-8 bytes of Python's default `json.dumps` output. The weaker ZIP comparison uses sorted triples of entry name, uncompressed size and CRC32. A matching central-directory digest alone cannot establish file identity. Read compressed tables with Python's `lzma` module or `xz -dc`.

## Launcher

| Files | What to look up |
| --- | --- |
| [builds.tsv](launcher/builds.tsv), [libraries.tsv](launcher/libraries.tsv) | Versions, SHA-256, SDK fields, signer and ABI entries. Build 348 has a separate ROM record. |
| [gates.tsv](launcher/gates.tsv), [gates.vi.tsv](launcher/gates.vi.tsv) | Same 146 IDs, build sets and evidence pointers. English findings summarize the longer Vietnamese notes. |
| [scan-counts.tsv](launcher/scan-counts.tsv), [native-counts.tsv](launcher/native-counts.tsv) | DEX classes, methods and invoke lines per APK, plus library symbol and branch totals before and after filtering. |
| [DEX-calls.tsv](launcher/DEX-calls.tsv), [DEX-targets.tsv](launcher/DEX-targets.tsv), [call-summary.tsv](launcher/call-summary.tsv) | 3,143 selected invocations, grouped counts and caller signatures. `internal=1` means caller and owner are the same class. |
| [DEX-fields.tsv](launcher/DEX-fields.tsv), [DEX-keys.tsv](launcher/DEX-keys.tsv), [method-locations.tsv](launcher/method-locations.tsv) | Field reads, string candidates and 5,194 selected method locations. A string can belong to a log. |
| [DEX-bool-index.tsv.xz](launcher/DEX-bool-index.tsv.xz) | 30,613 boolean methods in the selected package scope. `focus` marks a name match. |
| [compare-6-7.tsv.xz](launcher/compare-6-7.tsv.xz) | 5,371 paths across `com/miui/home`, `com/miui/launcher` and `miuix/device`. Restrict to the first prefix for the Home comparison. |
| [ARM64-calls.tsv](launcher/ARM64-calls.tsv), [ARM64-symbols.tsv](launcher/ARM64-symbols.tsv), [ARM64-broad-index.tsv](launcher/ARM64-broad-index.tsv) | 1,448 focused branches, 311 target symbols and 4,311 broader name matches. |
| [Dart-check.tsv](launcher/Dart-check.tsv), [Dart-slots.tsv](launcher/Dart-slots.tsv), [Dart-pool.tsv](launcher/Dart-pool.tsv) | Candidate loads before `_check`, adjacent static-slot access patterns and selected PP entries. |
| [direct-invokes.tsv](launcher/direct-invokes.tsv), [initial-dex.tsv](launcher/initial-dex.tsv), [initial Dart](launcher/initial-Dart-calls.tsv), [initial Rust](launcher/initial-Rust-calls.tsv) | Earlier filters and scoped comparisons. They overlap the later indexes. Do not add their row counts to the broader scan. |
| [original-validation.txt](launcher/original-validation.txt) | Original checks of hashes, smali references, branch destinations and mnemonic matches. |

Use `xz -dc data/launcher/compare-6-7.tsv.xz` to stream the full comparison, or read either compressed table with Python's `lzma.open`.

## Firmware

| Files | What to look up |
| --- | --- |
| [builds.tsv](roms/builds.tsv), [ota.tsv](roms/ota.tsv), [bundled-launchers.tsv](roms/bundled-launchers.tsv) | Ten Global ROMs, release identity and three shipped MiuiHome APKs. |
| [arrays.json](roms/arrays.json), [resource-items.tsv](roms/resource-items.tsv), [overlay-arrays.tsv](roms/overlay-arrays.tsv) | Ordered CPU, GPU and device lists, XML coordinates and public overlay array names. |
| [booster.tsv](roms/booster.tsv), [locations.tsv](roms/locations.tsv), [properties.tsv](roms/properties.tsv) | MiuiBooster control flow, selected class symbols and literal locations, build 348 ELF entries and property lines. |
| [files.tsv](roms/files.tsv), [payload-ops.tsv](roms/payload-ops.tsv) | 78 file records and 345 verified operation records, including compressed sizes and original ZIP offsets. |
| [pairs.tsv](textures/pairs.tsv), [properties.tsv](textures/properties.tsv), [faq.tsv](textures/faq.tsv) | Three 14T / Pro comparisons, 33 property observations and four FAQ records. |
