# Reproduce the Global service study

[Software Tier Gates](README.md) · [Service evidence](../../data/README.md#global-services) · [RSA](google-revenue-share.md) · [Discover](google-discover.md) · [App Vault](app-vault.md) · [Ads](ads.md)

## Check the published records

From the repository root, run `python3 tools/verify.py` with Python 3.11 or newer. For this study alone, run `python3 tools/verify_services.py`. The offline checks compare build identities, hash relationships, grid coverage, read order, intercepted writes and results against reduced models. They require no network, APKs or phone.

| File | Coverage | Meaning |
| --- | --- | --- |
| [switch.tsv](../../data/software-tier-gates/services/switch.tsv) | 2 libraries × 6 search values × 6 legacy values × 5 devices × 3 saved states = 1,080 | `can_switch_minus_screen` |
| [routing.tsv](../../data/software-tier-gates/services/routing.tsv) | 2 libraries × 2 search values × 3 legacy values × 3 devices × 3 saved states × 3 customized regions = 324 | `is_use_google_minus_screen` |

Empty inputs here mean empty strings. `keys_read` preserves repeated reads in order. `intercepted_writes` records requests, with an empty cell for no request. Both fields use `|` as a separator. The grid crosses both binaries with multiple devices. Only the [build table](../../data/software-tier-gates/services/builds.tsv) describes the actual shipped combinations. The extra `diting` and `plato` inputs exercise the switch exception only. The routing grid does not include the separate `personal_assistant_none` value.

## Match a firmware extraction

The indexed sources are three Xiaomi Global Android 17 OTAs. This study reused existing extractions and fetched selected payload operations by byte range. The extractor checked the operation SHA-256 where provided. The study did not verify a full downloaded OTA archive or a completed boot. No APK or full disassembly is distributed.

Obtain matching files from your own [OTA copies](../../data/software-tier-gates/services/builds.tsv). Use these paths under a directory named after each build, preserving the partition names.

- `mi_ext/etc/build.prop`
- `mi_ext/etc/init/init.miui.google_revenue_share_v4_tier2.rc` or its `tier3` counterpart
- `mi_ext/product/priv-app/MIUIGlobalMinusScreenWidget/MIUIGlobalMinusScreenWidget.apk`
- `product/priv-app/MiuiHome/MiuiHome.apk`

The optional commands below were tested with Python 3.12, pyelftools 0.33 and Unicorn 2.1.4. Use a virtual environment and keep assertions enabled. Use only the exact trusted samples. Set `BASE` to the directory containing the three build directories.

~~~sh
python3 -m pip install pyelftools==0.33 unicorn==2.1.4
BASE=/path/to/extracted
R="$BASE/OS4.0.1.0.XOGMIXM"
X="$BASE/OS4.0.6.0.XPCMIXM"
T="$BASE/OS4.0.2.0.XNEMIXM"
H=product/priv-app/MiuiHome/MiuiHome.apk
A=mi_ext/product/priv-app/MIUIGlobalMinusScreenWidget/MIUIGlobalMinusScreenWidget.apk
D=data/software-tier-gates/services
mkdir -p work
python3 tools/inspect_service_roms.py "$R" "$X" "$T" > work/firmware.tsv
diff -u "$D/firmware.tsv" work/firmware.tsv
~~~

[inspect_service_roms.py](../../tools/inspect_service_roms.py) reads the active init directives, hashes the files, locates selected Dart pool entries, constant arrays and the Discover label, then verifies the [37 indexed DEX calls](../../data/software-tier-gates/services/app-vault-calls.tsv) against each copy of App Vault. Dart **file offsets** in the TSV differ from the **virtual addresses** in the code notes. This snapshot reader is specific to the recorded layouts.

## Inspect the App Vault branches

Use Android build tools to check the package, alias, service, widget metadata and resources.

~~~sh
aapt2 dump badging "$T/$A" | head -1
aapt2 dump xmltree --file AndroidManifest.xml "$T/$A"
aapt2 dump resources "$T/$A" | grep -A1 -E 'pa_picker_(home_title|tips_count_limit_forbidden)'
~~~

The DEX index records one row per selected invocation. Repeated rows retain multiplicity. The shared reader in [check_apks.py](../../tools/check_apks.py) matches the caller and target descriptors and counts. Call counts cannot prove branch direction. With a DEX disassembler, inspect the following code in the matching APK.

1. In `classes.dex`, follow `h4.a.<clinit>` and `a()` from the two property reads to each returned enum. Follow `PAApplication.onCreate` to the first-run preference write and the startup task.
2. In `classes2.dex`, inspect `ie.f.i/q` and `re.a.accept` for the [highEndPhone fallback](ads.md#which-value-wins). In `miui.branch.zeroPage.viewmodel.b.e(Z)V` follow the second `ie.f.q()` through both the hot-card block and the later style check.
3. Trace `service.track.w.run` case 2 to `q5.a.h`, and `ga.e.run` case 12 to `oa.l.B` and the component state update. Compare with the independent [picker check in Launcher 348](app-vault.md#why-home-can-still-add-widgets).

## Replay the native functions

~~~sh
python3 tools/replay_discover.py "$R/$H" "$X/$H" "$T/$H" > work/switch.tsv
python3 tools/replay_discover.py --routing "$R/$H" "$X/$H" "$T/$H" > work/routing.tsv
diff -u "$D/switch.tsv" work/switch.tsv
diff -u "$D/routing.tsv" work/routing.tsv
~~~

[replay_discover.py](../../tools/replay_discover.py) identifies the extracted ARM64 libraries by SHA-256, rejects unknown hashes and runs each unique library once. The order above reproduces the published row order. It loads ELF segments, applies relative relocations and runs the original helper instructions. The harness supplies Android properties and settings, runtime readiness, memory allocation, string operations and a mock content resolver. It intercepts writes in memory. It records the native return value and checks it against a prediction.

The replay does not run Dart, App Vault, Firebase, PackageManager or ad servers. The 1,404 rows test Launcher decisions. There were no 1,404 ad impressions or physical-device tests.

## Check a running phone

Run [collect-app-vault.sh](../../tools/collect-app-vault.sh) with `sh tools/collect-app-vault.sh` on a host with one authorized ADB device. The script queries properties, current-user settings, installed versions, component overrides and two intent resolutions. It requests no root access and changes no settings. It has been tested with a stub ADB client only.

For the active Android user, compare `MAIN/LAUNCHER` with `VIEW widget://picker/home`. A missing launch target, a disabled alias and a resolved picker support the [component explanation](app-vault.md). An absent override alone can mean manifest defaults. Permission failures are inconclusive. Record the region, installed APK versions, user profile and update history. Review any output for private information before sharing.
