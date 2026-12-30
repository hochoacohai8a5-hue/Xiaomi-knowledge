# Reproducing the RSA feature audit

[Findings](ads.md) · [Package catalog](ad-readers.md) · [Data dictionary](../../data/README.md#advertising-and-recommendations) · [Verifier](../../tools/verify_ads.py)

## Check the evidence offline

Run from the repository root with Python 3.11 or later. The first command checks the ads study. The second also verifies the repository-wide checksum manifest.

```sh
python3 tools/verify_ads.py
python3 tools/verify.py
python3 -m unittest discover -s tests
```

The checks join ROM, partition and path before comparing files. They rebuild DEX set digests, reconcile per-ROM coverage with the inventory, count distinct packages and reconstruct the matrix. They also cross-check the three overlapping init, build property and App Vault hashes against the earlier [Discover study](service-reproduction.md). They cannot prove a branch was executed.

With your own copies of the exact APKs or JARs, pass one or more files to the same command. Filenames are arbitrary. The tool matches a whole-file SHA-256, checks the decompressed members that contained the feature key and searches those bytes again. It fails on an unknown digest, including a different release with the same version label.

```sh
python3 tools/verify_ads.py /path/to/AppFinder.apk /path/to/MIUIMiPicks.apk
```

## Follow a branch from firmware to code

1. Choose one row in [builds.tsv](../../data/software-tier-gates/ads/builds.tsv). Extract the matching OTA partitions locally. For this study we read selected HTTP ranges, parsed the OTA payload manifest, checked available operation digests and mapped EROFS extents. The complete `degas` partition `mi_ext` matched the manifest SHA-256. Treat other partitions as partial. A digest recorded for the expected image does not mean the image was fully reconstructed. No signing-chain verification was performed.
2. Compare `/mi_ext/etc/build.prop` and the named init file with [init.tsv](../../data/software-tier-gates/ads/init.tsv). Inspect the trigger before the two assignments. Exclude commented overrides. To check the effective values on a running phone, use the [read-only service checks](service-reproduction.md#check-a-running-phone). Record the installed application version separately.
3. Select the reference APK in [matrix.tsv](../../data/software-tier-gates/ads/matrix.tsv). Locate its partition and path in the inventory. The inventory paths start at each partition root. Check the digest with the command above. Use the [member list](../../data/software-tier-gates/ads/members.tsv) to pick the DEX or native library.
4. Follow [calls.tsv](../../data/software-tier-gates/ads/calls.tsv) in a DEX disassembler. For this audit, package identities came from AAPT2 and selected classes from Apktool 2.12.1's dexlib2 and baksmali. The index records selected fields, methods and ELF addresses. It does not count every invocation. Six additional method locations in App Finder and MSA extend the original 281-row index to 287.
5. For example, start in GetApps at `DeviceManager.getRomRsa4`, follow `isMiPep` into `SecurityCenterFeatureProvider.isRecFeatureSupported` and inspect `call`. Search for `check_rec_list_feature` in Security Center. Follow the returned `is_support_rec_list` boolean before the caller reads `HOST`. Checking one APK alone misses half the decision.
6. For the Launcher, use the 14T build 348 executable `lib/arm64-v8a/libapp_launcher.so`. At ELF VA `0xb43114`, inspect the feature read, length check and comparison of the little-endian word `0x72656974` plus byte `0x33` with a five-byte value. They encode `tier3`. Follow cross-references at `0xb42f04`, `0x8b53a4` and `0x8b5424`. These are virtual addresses in one library. They are distinct from the Discover replay addresses.

## Reading the matrix

| Cell | Evidence relative to the reference in that row |
| --- | --- |
| `file` | Read the feature key and matched the complete APK or JAR SHA-256. |
| `dex` | Read the key and matched the DEX set. Resources, native code or signatures may differ. |
| `key` | Read the key in a different binary. Verify the branch in this version before transferring a claim. |
| `directory` | Only the ZIP central directory matches by SHA-256. |
| `crc` | Only the list of DEX names, uncompressed sizes and CRC32 values matches. |
| `metadata` | Read the ZIP directory without establishing either match. |
| `unread` | Located the filename without obtaining enough content. |
| `unmatched` | No matching basename in the indexed paths. A renamed or differently packaged component remains possible. |

Only the first three categories count toward the reader totals. Each matrix row uses the reference filename to find counterparts. For the reference reads, a static call or field anchors the interpretation of the string. Binary identity alone cannot predict saved preferences, an updated APK, remote policy or user-visible results.

## Limits of a string search

The scan searched decompressed members case-insensitively for ASCII and UTF-16LE tokens. The wider search included `tier_3` and legacy RSA spellings. The reported counts use exact token labels. An embedded SDK can account for a read. A local scan can miss dynamically assembled property names, indirect calls or server-side checks.

Some nested resources in GetApps and Mi Virtual SIM could not be unpacked as ZIP data. The inventory marks those files. The DEX members cited for those packages were readable. The audit does not measure network traffic, ad fill, impressions or battery use. To report a runtime difference, identify the precise placement, app version, region, active user, prior preference state and observed result. Keep account identifiers and unredacted logs private.
