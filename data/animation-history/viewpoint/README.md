# Animation Viewpoint evidence

[Study](../../../docs/animation-history/animation-viewpoint.md) · [Tiếng Việt](../../../docs/animation-history/animation-viewpoint.vi.md) · [Data index](../../README.md) · [Checker](../../../tools/viewpoint.py)

Research snapshot · 31 December 2026. The tables describe stock recovery OTAs and selected instruction listings. They contain no firmware binaries, private storage links or user traces.

## Follow a build

1. Look up the full build in [roms.tsv](roms.tsv). `utc` is the UTC time from OTA `post-timestamp`. `fingerprint` retains the original `post-build` entry, including alternate names and the internal `V816` prefix in some HyperOS 1 releases. The two oldest API levels come from Android 7.1.1 and 8.1.0. `subtle` classifies the XML only.
2. Find the same build in [resources.tsv](resources.tsv). Each column names a `res/anim/<column>.xml` member of `framework-res.apk`. Empty cells mean absent from the scanned path. Each populated cell is a 12-hex SHA-256 prefix, unique among the 27 distinct members. Look up the full digest and CRC32 in [members.tsv](members.tsv). Both cover the decompressed AXML bytes.
3. [values.tsv](values.tsv) records selected attributes of `lock_screen_behind_enter`, `_scale` and `_subtle` by member prefix. `type` and `data` are hexadecimal Android typed values. `0x10` holds an integer, `0x04` holds float bits and `0x06` holds a fraction. Only fractions have an `exact_percent`, with `%p` reserved for parent-relative values. Android's [TypedValue implementation](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android13-release/core/java/android/util/TypedValue.java) defines the encoding. There is no estimate from screenshot pixels.
4. [properties.tsv](properties.tsv) records six positive matches in `system_ext/etc/build.prop` and their file hashes. Blank coverage for another build says nothing about its current property value.
5. [methods.tsv](methods.tsv) locates selected methods by build, file, DEX and descriptor. The 18 matched methods on `OS1.0.8.0.TGCMIXM` and `OS1.0.9.0.TKEMIXM` are the rows with source `MiuiSystemUI.apk` for that pair. Framework and service methods are separate comparisons.

## How the sample was collected

- Four full Global ZIPs from 2017–2019. The download checks covered ZIP entry CRCs and whole-file SHA-256. Read `system.transfer.list` and `system.new.dat` or its Brotli variant to reconstruct ext4. The Android 9 checks also included vendor files.
- 91 later OTAs read by HTTP Range. Read OTA metadata and the `payload.bin` manifest, verify the compressed data operations used against their manifest SHA-256 values, and read the relevant ext4 or EROFS files. Blank `ota_sha256` fields reflect partial acquisition. These checks do not authenticate release signatures. For `fleur`, `V13.0.3.0.RKEMIXM` returned 404 on both mirrors and is excluded.
- The four early builds contribute 28 XML entries and the later set contributes 818. The later samples cover `rosemary` (19), `fleur` (34), `spes` (22), `redwood` (7), `tapas` (4) and `degas` (5). SystemUI DEX was examined for 21 of the 91. The code index also includes selected framework-only comparisons. Unexamined paths and unobserved releases remain open.
- Typed values were read from at least one member for every distinct digest of the three focus names. The checker uses the full digest when comparing an APK. A shared digest can span many releases and different runtime behavior.

### Full APK cross-check on fleur

The complete `framework-res.apk` extracted from `OS1.0.9.0.TKEMIXM` is 68,813,900 bytes with SHA-256 `b31b092df178c670f9339942fbe37895c49a271ebbdb1f90359c6ee41e7c652a`. Every ZIP member passed CRC verification. The APK's own `resources.arsc` resolves both IDs below. The selected ID distinguishes two files that coexist in the same package.

| ID on this build | Resource | Member digest prefix | Start → end |
| --- | --- | --- | --- |
| `0x010a006e` | `lock_screen_behind_enter_scale` | `e0eb8a053b05` | 119.9981689453125% → 100% |
| `0x010a006f` | `lock_screen_behind_enter_subtle` | `150613a2fb91` | 109.99755859375% → 100% |

## Reading the code locations

For APK rows, `input_sha256` identifies the **decompressed DEX member** named in `dex`. For JAR, ODEX and VDEX rows, it identifies the **whole container**. In an archive, use `code_item` as a byte offset into the named DEX. For embedded DEX or compact DEX, add the container's `dex_start`. Compact DEX offsets already include the data-base adjustment. Marker offsets count hexadecimal 16-bit code units from the first instruction. Markers are selective and empty cells carry no absence claim.

`listing_sha256` compares the captured text for the same method within the same extraction workflow. The reader used Androguard 4.1.3 instruction formatting with resolved references where available, hexadecimal instruction offsets and a hexadecimal annotation on `const`. Listings stop at inline payload data. SystemUI and early samples strip surrounding line whitespace, while the later JAR pass retains instruction formatting. Lines are joined with LF and hashed as UTF-8. Optimized early instructions can retain raw operands. Compare full input hashes and inspect branches independently before interpreting equal listings. The hashes do not cover exception tables, other methods or runtime state.

## Verify locally

```sh
python3 tools/verify.py
python3 -m unittest discover -s tests
python3 tools/viewpoint.py /path/to/framework-res.apk --build V14.0.4.0.TKEMIXM
```

For typed values, add `--decode` in an environment with `androguard==4.1.3`. To inspect a new APK without assuming a match, omit `--build`. The checker reads local files only. A matching resource set establishes neither the origin of a whole ROM nor which branch a running device took.
