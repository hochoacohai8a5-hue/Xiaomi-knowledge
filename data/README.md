# Evidence index

[Project](../README.md) · [Methods](../docs/methods.md) · [Source register](../docs/sources.md)

Tables use UTF-8 and tabs. Keep IDs, digests, literal strings and addresses as text. Empty fields indicate unrecorded data. [SHA256SUMS](SHA256SUMS) covers data and report files with paths relative to the repository root. It provides a consistency check for this snapshot.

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
