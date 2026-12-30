# Reproduce the Software Tier Gates graphics study

[Overview](README.md) · [Global service study](service-reproduction.md) · [SurfaceFlinger](surfaceflinger.md) · [Framework](advanced-textures.md) · [Evidence index](../../data/README.md#software-tier-gates)

## Check the published snapshot

Run these commands from the repository root with Python 3.11 or newer. No additional packages, ROM downloads or phone access are needed for the offline checks.

```sh
python3 tools/verify.py
python3 -m unittest discover -s tests -v
```

[verify_tiers.py](../../tools/verify_tiers.py) checks the ROM, file, marker, property and package records, then compares a reduced branch model with all saved traces. The unit tests cover equality boundaries, preservation of an old value, overlays across versions, masks and the offline explorer. These checks test internal consistency. To execute the original machine instructions, use the replay below.

Download [Software-Tier-Gates.html](../../reports/en/Software-Tier-Gates.html) and open the file locally. The page selects an existing trace by build and four inputs. Its last column applies those requests to the product values. It requires no network connection.

## Obtain matching inputs

The [OTA index](../../data/software-tier-gates/roms.tsv) records the original Xiaomi URLs, Android SDK and Base64 payload metadata SHA-256 for each build. The [file index](../../data/software-tier-gates/files.tsv) records extraction-relative paths, sizes and SHA-256 values. The sample was assembled from selected OTA ranges. We compared the metadata against `METADATA_HASH` and checked fetched operation data against the available digests. This procedure does not authenticate the full ZIP signature.

Use a matching full OTA and a payload extractor to recover the required partitions. Extract files from the partition filesystems without repacking APKs or JARs. Keep the paths in the file index under `<root>/<build>/files/`. The first path component is the partition. For example, a `system/system/...` entry includes the partition directory as well as its internal `system` directory.

For native replay of a single HyperOS 4 build, only two local files are needed.

```text
input/OS4.0.2.0.XNEMIXM/files/product/etc/build.prop
input/OS4.0.2.0.XNEMIXM/files/system_ext/lib64/libsurfaceflinger.so
```

Use the exact build in each command. The earlier [three pairs of product files](../../data/textures/pairs.tsv) include EEA `XNEEUXM` and Global `OS3.0.305.0.WNEMIXM` for 14T. The new native trials use Global `XNEMIXM` and `OS3.0.3.0.WNEMIXM` respectively. These cohorts overlap only in part.

## Replay the ARM64 function

The tested environment used Python 3.12, GNU `c++filt` from binutils, and the following Python distribution versions. Use a separate environment for the optional checks.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pyelftools==0.33 capstone==5.0.9 unicorn==2.1.4
.venv/bin/python tools/replay_surfaceflinger.py input --build OS4.0.2.0.XNEMIXM
```

Omit `--build` to run all seven recorded builds, or repeat it to select a subset. The [replay tool](../../tools/replay_surfaceflinger.py) checks both input digests before emulation. It compares the function address, size, callers, product run and every generated case with the stored records. It leaves the inputs and the repository data untouched.

1. Read `.dynsym` to locate `initAdvancedTextureProps`. Scan direct AArch64 B/BL targets in `.text` and match the function or its PLT entry to the enclosing dynamic symbols.
2. Resolve `property_get_int32`, `property_get_bool` and `property_set` through `.rela.plt`. Check the corresponding PLT address calculation against each import relocation.
3. Load ELF `PT_LOAD` segments into Unicorn and enter only the selected function with a synthetic stack and a return sentinel. Hook the property imports with an in-memory dictionary. An unexpected import or missing return fails verification.
4. Run once with selected product properties, including version fields where present. In [native.json](../../data/software-tier-gates/native.json), `reads` records the **fallback argument** passed to each getter. The `initial` map lists supplied properties. The `writes` map lists requests. Each map omits `persist.sys.`.
5. For the independent grid trials, start with four supplied inputs and a fresh property dictionary per trial. V1 CPU and GPU each take −1, 4, 5, 6 or 7. V2 device takes −1, 2, 3, 4 or 5. Overlay takes 0 or 1. This gives 250 trials per library, 1,750 total, plus seven separate product runs.

The hook models successful writes and the observed integer and boolean forms. It does not run Android init, the property service, SELinux checks, the complete compositor, a GPU workload or cloud synchronization. The graph of direct calls is a static observation. Execution starts inside the callee.

## Verify static artifacts

The [file checker](../../tools/check_tier_files.py) requires every file listed for each selected build. It validates file sizes and hashes, selected property lines, the marker searches, the recorded ARM64 argument addresses and import targets for the Skia sites, and the three embedded package maps. The full run covers 92 files.

```sh
.venv/bin/python tools/check_tier_files.py input --build OS1.0.8.0.UNEMIXM
.venv/bin/python tools/check_tier_files.py input
```

To review control flow manually, disassemble the matching DEX files with baksmali or Apktool and locate the descriptors in [methods.tsv](../../data/software-tier-gates/methods.tsv). Check the conditionals and their return paths. An indexed method name alone does not prove its behavior. In `miui-services.jar`, locate `PASSWINDOW_BLUR_FILTER_DEFAULT_DATA` and the null result branch of `initPassWindowBlurFilterData`. Recompute the package bits using the [material table](advanced-textures.md#package-policy).

## On a phone

Use an authorized ADB connection and run the read-only [collector](../../tools/collect-14t.sh). It needs no root and makes no configuration changes.

```sh
bash tools/collect-14t.sh
```

Record the exact build, region, current user, Launcher version, prior changes and update history. Compare the V1 pair, V2 device, overlay, all four output properties and the three Secure values. A blank shell result may reflect access restrictions. Record switch visibility separately from selection, then record the package and surface observed. For a comparison across a normal restart, keep the user and software versions fixed.

Distinguish stock samples from previously modified ones. A pre-existing release 6 can remain when the writer makes no request. That observation alone cannot establish how the value first appeared. The repository contains no private device dump, no factory intervention evidence and no measured frame times for these builds.
