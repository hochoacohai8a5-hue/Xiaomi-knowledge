# Source register

[Project](../README.md) · [Methods](methods.md) · [Data index](../data/README.md)

Initial review · 31 December 2026. Later additions carry their own review dates. Links can change. The package identifiers, selected line numbers and digests in this repository describe the research snapshot.

## Primary material

| Material | Scope and use |
| --- | --- |
| [Xiaomi 14T on HyperOS 4](software-tier-gates/degas.md) · [Tiếng Việt](software-tier-gates/degas.vi.md) · [Evidence and sources](../data/software-tier-gates/degas/README.md) | 2 January 2027 follow-up. Public TikTok comparison, two private captures of landscape transitions, a Recents screenshot, a 14T/17T ROM comparison and APKs 1383 and 2408. |
| [Animation Viewpoint](../data/animation-history/viewpoint/README.md) · [95 recovery OTAs](../data/animation-history/viewpoint/roms.tsv) | Four complete Global ZIPs and 91 range-read builds. The [resource matrix](../data/animation-history/viewpoint/resources.tsv) and [code locations](../data/animation-history/viewpoint/methods.tsv) distinguish XML contents from eligible app transitions. |
| [Six APK identities](../data/launcher/builds.tsv) and [native library hashes](../data/launcher/libraries.tsv) | Input identity, manifest SDKs, versions, ABIs and certificate SHA-256. The supplied APKs determine the code findings. |
| [Ten Xiaomi OTA URLs](../data/roms/ota.tsv) and [file manifest](../data/roms/files.tsv) | Global `degas`. See [operation records](../data/roms/payload-ops.tsv) for the exact verified payload ranges. |
| [Software Tier Gates OTA set](../data/software-tier-gates/roms.tsv) and [92 extracted file hashes](../data/software-tier-gates/files.tsv) | 13 builds across Xiaomi 13, 14T, 14T Pro and 17. See [Skia call sites](../data/software-tier-gates/skia.tsv), [method descriptors](../data/software-tier-gates/methods.tsv) and [native runs](../data/software-tier-gates/native.json). |
| [Three paired OTA comparisons](../data/textures/pairs.tsv) | Selected product properties from `degas` and `rothko`, Global and EEA. The OS1 14T build overlaps the ten-ROM set. |
| [MiCode kernel release table](https://github.com/MiCode/Xiaomi_Kernel_OpenSource) | Cross-check `bsp-degas-u-oss` and historical `dipper` branches. Shared kernel branches can cover multiple products. |
| Xiaomi [14T](https://www.mi.com/global/product/xiaomi-14t/specs/) and [14T Pro](https://www.mi.com/global/product/xiaomi-14t-pro/specs/) specifications | Dimensity 8300-Ultra vs 9300+. The [POCO X6 Pro specifications](https://www.po.co/global/product/poco-x6-pro/specs/) provide a second 8300-Ultra example. No device-level defaults follow from those pages. |
| Xiaomi [HyperOS 4 for China](https://hyperos.mi.com/) | Soft Glass and interactive lighting footnotes name Snapdragon 8 Elite, Dimensity 9500 and XRING O1 3 nm families with product-specific conditions. Regional scope matters. |
| Vietnamese [14T](https://www.mi.com/vn/support/faq/details/KA-507393/) and [Pro](https://www.mi.com/vn/support/faq/details/KA-507383/) FAQs, Global [14T](https://www.mi.com/global/support/faq/details/KA-503761/) and [Pro](https://www.mi.com/global/support/faq/details/KA-503763/) FAQs | The documentation claim. Compare with the [code and property evidence](devices/advanced-textures.md). |

## Power menu

Reviewed 1 January 2027. The [history](../ui/ui%20power%20menu/ui%20history/README.md) separates historical reporting, Xiaomi firmware evidence and an experimental implementation with no hardware validation.

| Material | What it establishes |
| --- | --- |
| [MIUIPolska](https://miuipolska.pl/nowy-wyglad-menu-zasilania-oraz-sterowania-glosnoscia-w-miui/) and [AnTuTu](https://www.antutu.com/doc/123611) | The MIUI 12 beta build number, restricted activation, Xiaomi.eu's own change and the direction of the two gestures in November 2020. |
| [Global recovery archives and artifact digests](../data/power-menu/roms.tsv) and [decision sites](../data/power-menu/routes.tsv) | Static routing and fallback evidence on six codenames. Build time comes from OTA metadata. |
| AOSP [GlobalActions](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/policy/GlobalActions.java), [PluginInstanceManager](https://android.googlesource.com/platform/frameworks/base/+/214bf65c95684662cf35284b381b8595baefaee1/packages/SystemUI/shared/src/com/android/systemui/shared/plugins/PluginInstanceManager.java) and [PluginActionManager](https://android.googlesource.com/platform/frameworks/base/+/64eaba03c5db8b431aef8a88d40593631951fe99/packages/SystemUI/shared/src/com/android/systemui/shared/plugins/PluginActionManager.java) | Platform comparisons for timeout and plugin loading. The region-specific decisions come from Xiaomi DEX. |
| [Magisk guide](https://topjohnwu.github.io/Magisk/guides.html) and [CLI](https://topjohnwu.github.io/Magisk/tools.html), [KernelSU module guide](https://kernelsu.org/guide/module.html) and [recovery](https://kernelsu.org/guide/rescue-from-bootloop.html) | Module layout, pre-mount timing, mount support, installation and rescue procedures. |
| [LSPosed](https://github.com/LSPosed/LSPosed), [Xposed method callbacks](https://api.xposed.info/reference/de/robv/android/xposed/XC_MethodHook.html), [ADB](https://developer.android.com/tools/adb) and [apksigner](https://developer.android.com/tools/apksigner) | Host and tooling contracts. These references do not certify the trial on MIUI. |

## Super Wallpaper

The [activation history](software-tier-gates/super-wallpaper.md) draws on an owner's firsthand account of four Redmi phones. The Geometry comparison, missing AOD stage and remembered installer name come from that account. The original update APK and frame-time measurements are unavailable.

| Material | Scope and use |
| --- | --- |
| [20 Global ROMs](../data/software-tier-gates/super-wallpaper/roms.tsv) and [derived tables](../data/README.md#super-wallpaper) | Reviewed 31 December 2026. The firmware index dates belong to the releases. The Xiaomi recovery archives supply the APK identities, manifest declarations, resources and DEX locations. |
| [TechnoSmart post 137](https://t.me/technosmarts/137) · [channel context](https://t.me/s/technosmarts?after=125) | Documents the promotion of `2.6.551` for Super Wallpaper on MIUI 12.5 and 13. The post supplies historical context only. |
| [Redmi Note 10S report, April 2023](https://www.reddit.com/r/Xiaomi/comments/12ynpot/) | A second user describes gaining access in Themes on MIUI 13 / Android 12 and an installation error after updating to MIUI 14 / Android 13. The report gives no APK hash or package manager error code. |
| APKMirror [552](https://www.apkmirror.com/apk/xiaomi-inc/wallpaper/miwallpaper-alpha-2-6-552-10262006-ogl-release/miwallpaper-alpha-2-6-552-10262006-ogl-android-apk-download/) and [551](https://www.apkmirror.com/apk/xiaomi-inc/wallpaper/wallpaper-alpha-2-6-551-09272134-ogl-release/miwallpaper-alpha-2-6-551-09272134-ogl-android-apk-download/) | The published file sizes and SHA-256 values match the Redmi 12C (H) and POCO F3 (I) samples respectively. Neither hash identifies the lost installer. |
| APKMirror [546](https://www.apkmirror.com/apk/xiaomi-inc/wallpaper/wallpaper-alpha-2-6-546-07122040-ogl-release/wallpaper-alpha-2-6-546-07122040-ogl-android-apk-download/) | `ALPHA-2.6.546-07122040-ogl`, 61,800,477 bytes, SHA-256 `9fd364f812aae488f3820030fcc3fc8b479a2a176aa6473f7a2b3571d95b0e40`. Compare with the smaller POCO F4 file (K) bearing the same version name. |
| [Android app versioning](https://developer.android.com/studio/publish/versioning) | Explains how Android uses `versionCode` for downgrade protection. Passing this check alone does not establish update compatibility. |

## Redmi Note 7 Global and Control Center blur

| Evidence | Scope |
| --- | --- |
| [Recovery OTA identity](../data/software-tier-gates/lavender/rom.txt), [nine file digests](../data/software-tier-gates/lavender/files.tsv) and [firmware listing](https://xmfirmwareupdater.com/miui/lavender/stable/V12.5.1.0.QFGMIXM/) | Full Global Android 10 block OTA acquired 2026-12-30. The [analysis](devices/redmi-note-7.md) uses the bundled SystemUI and MiuiBooster. |
| [Global release report](https://forum.miuiturkiye.net/konu/redmi-note-7-global-kararli-v12-5-1-0-qfgmixm-indirme-linkleri.114826/), [Note 7 discussion](https://forum.miuiturkiye.net/konu/redmi-note-7-kullanici-yorumlari.39551/page-54) and [Xiaomiui guide](https://xiaomiui.net/miui-12-miui-12-5-missing-gaussian-blur-on-control-center-290/) | Reports of gray and historical use of SetEdit with 3/3. The GPU-only comparison comes from the [panel replay](../data/software-tier-gates/lavender/branches.tsv). |
| Xiaomi [USB debugging](https://www.mi.com/global/support/article/KA-06515/), Android [ADB](https://developer.android.com/tools/adb) and [AOSP settings commands](https://android.googlesource.com/platform/cts/+/0ea5a0765df24f1e06b349e9dd16e12cd98f2f4c/hostsidetests/devicepolicy/src/com/android/cts/devicepolicy/BaseDevicePolicyTest.java) | Connection and numeric user syntax for the [English](guides/redmi-note-7-blur.md) and [Vietnamese](guides/redmi-note-7-blur.vi.md) guides. Actual permissions depend on the device. |

## Global services and advertising

| Source | Scope |
| --- | --- |
| [Seven ROMs and public OTA URLs](../data/software-tier-gates/ads/builds.tsv), [init rules](../data/software-tier-gates/ads/init.tsv) and [method index](../data/software-tier-gates/ads/calls.tsv) | Static RSA audit acquired on 2026-12-30. Six models, including two releases of the Pro+ 5G. See [coverage and limits](software-tier-gates/ad-reproduction.md) before comparing builds. |
| [Xiaomi 14T ad personalization](https://www.mi.com/global/support/faq/details/KA-507647/) | Describes personalization. The client-side placement and recommendation findings come from the firmware. |
| [Three Global OTAs](../data/software-tier-gates/services/builds.tsv), [file digests](../data/software-tier-gates/services/firmware.tsv) and [DEX calls](../data/software-tier-gates/services/app-vault-calls.tsv) | Primary evidence for the init rules, installed-by-default packages and branch analysis. The [replay procedure](software-tier-gates/service-reproduction.md) distinguishes firmware inputs from synthetic cases. |
| Firmware indexes for [Redmi Note 14 4G](https://xmfirmwareupdater.com/hyperos/tanzanite/stable/OS4.0.1.0.XOGMIXM/), [Xiaomi 17](https://xmfirmwareupdater.com/hyperos/pudding/stable/OS4.0.6.0.XPCMIXM/) and [Xiaomi 14T](https://xmfirmwareupdater.com/hyperos/degas/stable/OS4.0.2.0.XNEMIXM/) | Build and region cross-checks. Direct Xiaomi URLs are in the OTA table. |
| Xiaomi support for [14T](https://www.mi.com/ph/support/faq/details/KA-507683/) and [Redmi 13C](https://www.mi.com/global/support/faq/details/KA-497669/) | Examples of the two UI patterns. The 13C is outside the three-build comparison. |
| [Global App Vault](https://play.google.com/store/apps/details?id=com.mi.globalminusscreen) and Xiaomi privacy notes on [App Vault](https://trust.mi.com/docs/miui-privacy-white-paper-global/4/5) and [advertisements](https://trust.mi.com/docs/miui-privacy-white-paper-global/4/13/) | Advertising and service context. No live ad measurements or contract terms. |
| Android [activity aliases](https://developer.android.com/guide/topics/manifest/activity-alias-element) and [PackageManager](https://developer.android.com/reference/android/content/pm/PackageManager) | Launch intent resolution and component overrides. The observed Play UI remains a user report. |

## Release attribution

APKMirror and community posts provide uploader metadata. Firmware indexes independently map release strings to products and Android versions. Neither step proves that a standalone APK is byte-identical to a specific ROM's bundled copy.

| Sample | Listing or post | Cross-check and limit |
| --- | --- | --- |
| 8367 | [APKMirror](https://www.apkmirror.com/apk/xiaomi-inc/miui-launcher/xiaomi-system-launcher-release-4-39-14-8367-02171456-release/xiaomi-system-launcher-release-4-39-14-8367-02171456-android-apk-download/) | The posting date cannot place the source branch in the development timeline. |
| 10841 | [APKMirror extraction note](https://www.apkmirror.com/apk/xiaomi-inc/miui-launcher/xiaomi-system-launcher-release-5-39-35-10841-03212121-release/xiaomi-system-launcher-release-5-39-35-10841-03212121-android-apk-download/) | [Xiaomi 13 Pro Global, nuwa](https://xmfirmwareupdater.com/hyperos/nuwa/stable/OS2.0.102.0.VMBMIXM/) · [secondary HyperOS 2.1 attribution](https://en.xiaomi-miui.gr/xiaomi-13-pro-nuwa-hyperos-2-global-rom-update-os2-0-102-0-vmbmixm/) |
| 11718 | [APKMirror extraction note](https://www.apkmirror.com/apk/xiaomi-inc/miui-launcher/xiaomi-system-launcher-release-5-39-40-11718-11261901-release/xiaomi-system-launcher-release-5-39-40-11718-11261901-android-apk-download/) | [Redmi Note 13 5G / 13R Pro China, gold](https://xmfirmwareupdater.com/hyperos/gold/stable/OS2.0.216.0.VNQCNXM/) |
| 2408 | [APKMirror](https://www.apkmirror.com/apk/xiaomi-inc/miui-launcher/xiaomi-system-launcher-release-6-01-05-2408-07091047-release/xiaomi-system-launcher-release-6-01-05-2408-07091047-android-apk-download/) · [HyperOS System Updates](https://t.me/s/xiaomihsu/7328) | The channel identifies Xiaomi 17 and HyperOS 3.1. No exact ROM hash match. |
| 2372 | [APKMirror](https://www.apkmirror.com/apk/xiaomi-inc/miui-launcher/xiaomi-system-launcher-release-7-50-06-2372-06261924-release/xiaomi-system-launcher-release-7-50-06-2372-06261924-android-apk-download/) · [Tech Mukul](https://t.me/s/TECH_MUKUL?after=79855) | [Xiaomi 17 China, pudding](https://xmfirmwareupdater.com/hyperos/pudding/stable/OS3.0.330.13.XPCCNXM/) |
| 1383 | [Local binary identity](../data/launcher/builds.tsv) | No donor ROM asserted. The 14T Global OS4 OTA instead contains 348. |

The [14T Global archive](https://xiaomirom.com/en/rom/xiaomi-14t-degas-global-fastboot-recovery-rom/) and the XM Firmware Updater records for [OS1.0.8.0](https://xmfirmwareupdater.com/hyperos/degas/stable/OS1.0.8.0.UNEMIXM/), [OS2.0.2.0](https://xmfirmwareupdater.com/hyperos/degas/stable/OS2.0.2.0.VNEMIXM/) and [OS4.0.2.0](https://xmfirmwareupdater.com/hyperos/degas/stable/OS4.0.2.0.XNEMIXM/) provide release context. The [Mi 8 archive](https://xmfirmwareupdater.com/archive/miui/dipper/) is useful when separating `dipper`'s update history from its surviving code references.

## ADB and the 14T workaround

The [English](guides/xiaomi-14t-animation.md) and [Vietnamese](guides/xiaomi-14t-animation.vi.md) instructions separate command syntax, firmware behavior and reported UI results.

| Evidence | What it establishes |
| --- | --- |
| [Xiaomi 14T developer options](https://www.mi.com/global/support/faq/details/KA-503361/), Android [Platform-Tools](https://developer.android.com/tools/releases/platform-tools) and [ADB](https://developer.android.com/tools/adb) | How to enable debugging, authorize a host and check the device connection. |
| AOSP [SettingsService.java](https://android.googlesource.com/platform/frameworks/base/+/master/packages/SettingsProvider/src/com/android/providers/settings/SettingsService.java) and [ADB manual](https://android.googlesource.com/platform/packages/modules/adb/+/HEAD/docs/user/adb.1.md) | The settings shell parses `--user current` and the table name. The helper resolves a numeric user and selects one transport with `-s`. Xiaomi firmware determines actual write access. |
| [MiuiBooster locations](../data/roms/locations.tsv) and [initialization table](../data/roms/booster.tsv) | On Global OS4 the validator appears at line 140. The System read at 1582 precedes validation at 1612, fallback at 1619, the second read at 1627 and parsing at 1632. Lines 1087–1089 identify the key and the System writer. |
| [4PDA Mi Launcher thread](https://4pda.to/forum/index.php?showtopic=334520&st=12440) | Community precedent for writing the 3/3 string to System. The restricted starting value and rollback checks are specific to this guide. |
| [GADS issue 284](https://github.com/shamanec/GADS/issues/284) | A Redmi Note 9 report distinguishes a working ADB connection from permission to write a System rotation setting. It does not test the 14T or this key. |
| [14T transition report](https://www.reddit.com/r/HyperOS/comments/1q8g0v3/) and [14T launch report](https://www.reddit.com/r/Xiaomi/comments/1rgmfsp/) | Partial improvements reported by owners. Neither report isolates the effect on Global OS4 Launcher 348. For the meaning of `v`, use the [version lookup](framework/device-levels.md). |

## Graphics context and external observations

The [native policy tables](software-tier-gates/surfaceflinger.md) derive from the ROMs. The following sources document terminology and observations outside those tests.

- [Xiaomi 14 review, November 2023](https://roy.wang/xiaomi-14-experience/) describes 高级材质 under Display and brightness. [IT之家, August 2024](https://www.ithome.com/0/785/720.htm) reports Xiaomi 12 series battery and smoothness concerns. Those tests cannot explain the 14T rating.
- [AOSP init property service](https://android.googlesource.com/platform/system/core/+/refs/heads/main/init/property_service.cpp) documents loading persistent properties alongside system defaults. Vendor-specific ordering still requires runtime observation.
- A [POCO X7 Pro report](https://www.reddit.com/r/PocoPhones/comments/1ycwp5k/) describes release 4 becoming 6 after reboot. That device is outside the seven native samples. [HyperOS3-Rust-Bridge](https://gitlab.com/kakashi1v1/HyperOS3-Rust-Bridge/-/blob/main/docs/how-it-works.md) documents a separate consumer of Computility. Its validation rules cannot be assumed for SurfaceFlinger.

## Community reports

- [Missing 14T Global setting](https://www.reddit.com/r/XiaomiGlobal/comments/1yf57ik/having_advanced_textures_on_xiaomi_14t_hyperos_4/) and [a previously modified device](https://www.reddit.com/r/HyperOS/comments/1ytw16x/news_official_xiaomi_hyper_os_44020_xnemixm_on/) represent different starting states.
- [POCO X7 Pro Stack report](https://www.reddit.com/r/PocoPhones/comments/1yhpuws/poco_x7_pro_we_unlocked_hidden_hyperos_4_features/) concerns another model. It is a lead for G028.
- [HyperUnlocked 2.4.0 changelog](https://github.com/ukriu/HyperUnlocked/blob/main/CHANGELOG.md) describes limitations of that module's previous implementation. Launcher 1383 still contains legacy readers and consumers. Tool coverage and platform behavior must be assessed separately.

## Redmi Note 12 4G

Reviewed 2 January 2027. [Device case](software-tier-gates/tapas.md) · [Vietnamese](software-tier-gates/tapas.vi.md) · [Evidence guide](../data/software-tier-gates/tapas/README.md).

| Source | What it establishes |
| --- | --- |
| [Xiaomi OTA URLs, metadata and exact Launcher digests](../data/software-tier-gates/tapas/roms.json) | Six Global Android 15 samples. The two 11727 APKs were compared directly. [210 release notes](https://xmfirmwareupdater.com/hyperos/tapas/stable/OS2.0.210.0.VMTMIXM/) identify an October patch. Release notes alone cannot establish APK identity. |
| [Device excerpts](../data/software-tier-gates/tapas/trace.tsv) and [settings](../data/software-tier-gates/tapas/inputs.tsv) | Owner-supplied terminal output and observations. A private recording and screenshots were reviewed. No media, account details, firmware, signing material or backups are included. |
| [HyperUnlocked property source](https://github.com/ukriu/HyperUnlocked/blob/cec73a281ebca9b52badbbe15f8847b240e725b5/module/all.prop) and [changelog](https://github.com/ukriu/HyperUnlocked/blob/main/CHANGELOG.md) | Reference options. The owner confirmed Screenshot Blur. The installed module revision and complete selections are unknown. |
| [2023 topaz discussion](https://www.reddit.com/r/miui/comments/15jzvpa/) and [March 2025 Home return report](https://www.reddit.com/r/HyperOS/comments/1jd13x9/) | The first concerns the NFC sibling on MIUI. The second describes similar visible behavior on Redmi Note 12 4G after an update. Neither supplies the task and icon trace needed to establish a shared cause. |
| [11535 workaround](https://www.reddit.com/r/HyperOS/comments/1mw7v5q/) and [HyperOS Lite Launcher](https://github.com/alhasanayon26/HyperOS-Lite-Launcher) | Reports of restored effects on other configurations. The sources do not document the 208 / 4 GB / 11770 sequence, stable three-app handoff or an exact match for the four lost targets. |

## Platform references

- Android [manifest SDK semantics](https://developer.android.com/guide/topics/manifest/uses-sdk-element) and [window blur support and runtime state](https://source.android.com/docs/core/display/window-blurs).
- AOSP [DEX format](https://source.android.com/docs/core/runtime/dex-format), [Dalvik bytecode](https://source.android.com/docs/core/runtime/dalvik-bytecode) and [A/B OTA overview](https://source.android.com/docs/core/ota/ab).
