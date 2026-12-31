# Reproducing a finding

[Project](../README.md) · [Data index](../data/README.md) · [Sources](sources.md)

## 1. Check the published data

Use Python 3.11 or later from the repository root.

```sh
python3 tools/verify.py
```

This checks the hash manifest, bilingual catalog IDs and build sets, branch counts, 6/7 class comparison, recorded OTA metadata dates, paired resource lists, missing-key reconstruction, the FAQ/texture tables and the [Software Tier Gates traces](software-tier-gates/reproduction.md). It reads local files only. The commands do not recreate an OTA, authenticate an entire firmware release or run the Launcher.

To inspect the most important change by hand, find row 21 in each `white_list_device` and `white_list_device_level` array for OS1.0.8.0 and OS2.0.2.0 in [the resource table](../data/roms/resource-items.tsv). The position column starts at one. The XML line is a location in Apktool output.

For [Animation Viewpoint](animation-history/animation-viewpoint.md#reproduce-the-comparison), compare the lock-screen XML digests in a local framework-res.apk and decode the exact scale words. Check the Keyguard path separately.

For Global services, [verify the bundled APKs and replay the two provider helpers](software-tier-gates/service-reproduction.md). The offline verifier checks the saved traces against their input grids. [On-device checks](software-tier-gates/service-reproduction.md#check-a-running-phone) inspect the installed packages and active user separately.

For ads, [check the seven-ROM audit](software-tier-gates/ad-reproduction.md) and optionally verify the feature-bearing members in local APKs or JARs. Separate the code that decides a placement from code that reports a tier.

For MIUI 12.5, [reproduce the Redmi Note 7 SystemUI results](devices/redmi-note-7.md#reproduce-offline). The offline check validates the saved 33 classification cases and 528 panel traces. Replaying the actual Dalvik instructions requires the matching Android 10 block OTA. The [phone procedure](guides/redmi-note-7-blur.md) separates the read-only baseline, optional edit and rollback.

For graphics, [replay the isolated ARM64 writer](software-tier-gates/reproduction.md#replay-the-arm64-function) with two hash-matched files per build, or [check the static extracts](software-tier-gates/reproduction.md#verify-static-artifacts). These optional checks require local firmware files.

## 2. Check the actual APKs

Obtain the six exact packages in the [sample manifest](../data/launcher/builds.tsv) and put them in one directory. Filenames do not matter. No installation, device or root access is needed.

```sh
python3 tools/check_apks.py /path/to/apks
```

The standard-library checker matches each APK by SHA-256 before reading it. It compares the DEX count and native library names. For DEX it locates each indexed caller by class and signature, walks standard Dalvik instructions and checks the number of direct invocations of each indexed destination inside that caller. For ARM64 it checks all four library hashes and resolves each recorded `B` or `BL` instruction through the ELF executable load segment, testing its opcode and destination.

The DEX checker compares multiplicities, without reconstructing Apktool line numbers. The ARM64 checker verifies destinations, without proving symbol labels, indirect calls or semantic interpretations. Only the matching input set is supported. See the [original validation log](../data/launcher/original-validation.txt) for the separate smali line and mnemonic checks performed during extraction.

## 3. Rebuild the static indexes

The original workflow used AAPT2, apksigner, Apktool 3.0.3 and JADX 1.5.7. The [extraction scripts](../tools/extract/) preserve the original filters. They run inside a disposable working directory. They write derived tables and local disassembly. Avoid committing that working directory.

Check the package, SDK and signer data for each file with `aapt2 dump badging FILE.apk` and `apksigner verify --print-certs FILE.apk`. The recorded v3 signer SHA-256 is `c9009d01ebf9f5d0302bc71b2fe9aa9a47a432bba17308a3111b75d7b2149025`.

For the five DEX APKs use one directory per numeric build suffix. Use a fresh work directory. Run the following from the repository root in a Bash shell with `APKS` set to an absolute directory containing the reference APKs. This extraction example expects one filename matching each suffix.

```sh
mkdir -p work/raw work/nat work/evidence
cd work
for build in 8367 10841 11718 2408 2372; do
    apktool d -r --no-assets --no-debug-info -o "raw/$build" "$APKS"/*".$build-"*.apk
done
python3 ../tools/extract/scan.py
```

For the native pass use Python with Capstone 5 and pyelftools, GNU nm with AArch64 support, GNU objcopy for AArch64, unzip and XZ. Run in the same `work` directory. Where necessary select the appropriate cross-binutils prefix.

```sh
for name in libapp libapp_launcher libnative_widget_sdk libresources_frb; do
    unzip -p "$APKS"/*.1383-*.apk "lib/arm64-v8a/$name.so" > "nat/$name.so"
    aarch64-linux-gnu-objcopy --dump-section ".gnu_debugdata=$name.xz" "nat/$name.so" "$name.copy"
    xz -dc "$name.xz" > "$name.elf"
    aarch64-linux-gnu-nm -C -S -n "$name.elf" > "$name.nm"
    aarch64-linux-gnu-nm -D -C -S -n "nat/$name.so" > "$name.dyn"
done
python3 ../tools/extract/arm.py
python3 ../tools/extract/focus.py
python3 ../tools/extract/build_index.py
python3 ../tools/extract/arm.py D +a718c0 0x14c
python3 ../tools/extract/arm.py R +73e6a0 0x118
```

The lookups use ELF virtual addresses before relocation. `D` refers to libapp.so, `R` to libapp_launcher.so, `W` to libnative_widget_sdk.so and `B` in the library column to libresources_frb.so. The symbol filter excludes direct self-targets. A `gap_` caller means the previous symbol ended before the instruction. PP annotations are offsets from x27 in the Dart object pool. A nearby field load is a candidate until control flow confirms it.

Compare generated rows by identity, because traversal order and demangling can vary. The 146 catalog entries are analyst interpretations. The scripts only produce indexes. The large intermediate disassemblies and original third-party binaries stay outside this repository.

## 4. Verify firmware locations

The original OTA workflow used HTTP range requests, payload metadata and selected compressed operations. The metadata digest was checked against `payload_properties.txt`. Used operations were checked against the payload manifest. The recorded payload hash was supplied by the package. The work did not download every byte or validate each full ROM signature.

1. Match the exact [OTA release and metadata](../data/roms/ota.tsv). For an unchanged local OTA ZIP, run `python3 tools/check_ota.py BUILD /path/to/ota.zip` using its full build string. Offsets in [payload-ops.tsv](../data/roms/payload-ops.tsv) are absolute in the original ZIP. Repacking changes them.
2. Extract the selected partitions from `payload.bin`. Use `dump.erofs` 1.8.6 for EROFS contents. Compare the relevant path, byte length and SHA-256 with [files.tsv](../data/roms/files.tsv). The original OS4 framework analysis inspected only relevant DEX groups.
3. Decode `framework-ext-res.apk` and `MiuiFrameworkResOverlay.apk` **with resources**. Compare the eight arrays and their order. Inspect `MiuiBooster.jar` with debug information disabled. Check both the product lookup property and the validity branch before inferring a default.
4. For [the three model pairs](../data/textures/pairs.tsv) match the product-file SHA-256 separately. Only the selected property lines, digests and operation IDs are available for that comparison. The ten-build checker does not cover all six paired packages.

## 5. Collect an observation without changing the phone

On a host with Bash, Android platform tools and one authorized phone, use the read-only collector. For multiple devices set `ANDROID_SERIAL` locally. No root, bootloader unlock, reset or change to Settings is needed.

```sh
bash tools/collect-14t.sh
```

The optional `--logs` argument reads existing filtered Launcher logs. Keep them private until reviewed. The script queries several candidate namespaces for comparison. A blank value, permission denial or missing log line does not tell you what the system process saw.

Record the firmware, installed package, observed UI, user profile, date, previous modifications and upgrade history together. A snapshot of the current state cannot identify the last writer of a setting.

## 6. Compare the two saved ratings on a 14T

The [14T walkthrough](guides/xiaomi-14t-animation.md) covers a separate experiment that changes one setting. The collector above stays read-only. The optional Python helper only writes with an explicit `apply` or `restore` action.

Run the offline tests from the repository root. They simulate ADB, check the format against all ten extracted validators and compare the English and Vietnamese commands. A physical phone is not required.

```sh
python3 -m unittest discover -s tests -v
```
