# Evidence index

[Project](../README.md) · [Methods](../docs/methods.md) · [Source register](../docs/sources.md)

Tables use UTF-8 and tabs. Keep IDs, digests, literal strings and addresses as text. Empty fields indicate unrecorded data. [SHA256SUMS](SHA256SUMS) covers data and report files with paths relative to the repository root. It provides a consistency check for this snapshot.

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
