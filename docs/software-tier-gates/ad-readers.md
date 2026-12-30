# Which HyperOS packages read the RSA feature tier?

[Ads and recommendations](ads.md) · [Seven-build matrix](../../data/software-tier-gates/ads/matrix.tsv) · [Trace index](../../data/software-tier-gates/ads/calls.tsv) · [Methods](ad-reproduction.md)

Two apps use the literal `highEndPhone` in this sample. A search for that name alone misses the browser's H5 guard and the GetApps decision that stops Security Center from fetching suggestions. A search for `tier3` alone picks up an Android drawing. Start with the full property and follow its value to the consumer.

## Firmware and coverage

The [OTA register](../../data/software-tier-gates/ads/builds.tsv) retains both the public release label and the incremental identifier in the payload. On all seven ROMs the [init trigger](../../data/software-tier-gates/ads/init.tsv) matches `ro.miui.customized_clientid=2`. Lines 3 and 4 in the respective init files set `.search` and `.feature` separately. The two values happen to match in each build. These are shipped defaults.

| Device | Sample ID | Release | Both tiers | APK paths read / found | Packages with feature key |
| --- | --- | --- | --- | ---: | ---: |
| Xiaomi 14T Global | `degas` | OS4.0.2.0.XNEMIXM | tier3 | 389 / 412 | 25 |
| Xiaomi 17 Global | `pudding` | OS4.0.6.0.XPCMIXM | tier3 | 232 / 445 | 9 |
| Redmi Note 14 4G Global | `tanzanite` | OS4.0.1.0.XOGMIXM | tier2 | 179 / 410 | 10 |
| Redmi Note 14 Pro 4G Global | `obsidian` | OS4.0.2.0.XOFMIXM | tier2 | 215 / 410 | 10 |
| Redmi Note 14 Pro 5G Global | `malachite` | OS4.0.2.0.XOOMIXM | tier2 | 173 / 417 | 9 |
| Redmi Note 14 Pro+ 5G EEA | `amethyst` | OS4.0.2.0.XOPEUXM | tier2 | 206 / 460 | 10 |
| Redmi Note 14 Pro+ 5G Global | `amethyst_gl` | OS3.0.309.0.WOPMIXM | tier2 | 186 / 434 | 9 |

`amethyst_gl` distinguishes a second ROM for the same hardware. Region and OS version both differ. Neither variable is isolated. All four Redmi models ship tier2 in the builds examined. The sample cannot establish a brand-wide rule.

The APK counts include overlays and repeated files. There are **746 distinct SHA-256 values** in 1,580 reads, with 743 additional ZIP directories and 665 unread paths. The 14T has the deepest coverage. Its 23 outstanding APK paths are all in `product`. The last column is a lower bound and cannot rank phones by advertising volume.

## Reading the package catalog

Each row identifies the decision or the last confirmed use of the value. Names and addresses refer to the 14T build, except for ShareMe (Pro+ EEA) and Mi Virtual SIM (Pro 4G). The [matrix](../../data/software-tier-gates/ads/matrix.tsv) gives the reference build, filename, version and confidence for each comparison.

| Scope | Feature key | Also contains `tier3` | Also contains both `tier3` and `highEndPhone` |
| --- | ---: | ---: | ---: |
| 14T APK packages | 25 | 17 | 2 |
| Distinct APK packages across all reads | 27 | 18 | 2 |

The columns count strings within a file, including bundled libraries. They do not require the strings to occur in the same method. Only App Vault and App Finder meet all three conditions. [Their fallback rules](ads.md#app-finder-and-app-vault) explain why a stored true value cannot override an explicit tier2 on the examined paths.

### Ads and recommendations

| APK package | Decision in the reference build |
| --- | --- |
| Mi Browser · `com.mi.globalbrowser` | `LocalH5AdManager.canShowOrLoadH5Ad` rejects a local ad path. A separate guard covers the hot-news popup. |
| App Vault · `com.mi.globalminusscreen` | `miui.branch.zeroPage.viewmodel.b.e` skips placement `1.386.4.6`. A second placement has its own [style check](ads.md#a-second-placement-limits-the-conclusion). |
| App Finder · `com.mi.appfinder` | `J7.d.run` skips the GetApps suggestion. `n7.b.A` supplies a preference default. |
| GetApps · `com.xiaomi.mipicks` | `DeviceManager.isMiPep` feeds a new-user prompt, introduction page and recommendation provider. |
| Security Center · `com.miui.securitycenter` | `AppManageUtils.I` honors the [provider's response](ads.md#from-region-eligibility-to-a-recommendation). Local code also controls a Cleaner shortcut. |

### Home, setup and lock screen

| APK package | Decision in the reference build |
| --- | --- |
| System Launcher · `com.miui.home` | In build 348, `libapp_launcher.so` compares five bytes with `tier3` at ELF VA `0xb43114`. Callers include the Finder PEP API and pull-down search initialization. |
| Global Layout · `com.mi.globallayout` | `A.a` stores feature and search separately. Layout selection also considers region and form factor. |
| Intent Resolver · `com.android.intentresolver` | `ApplicationStubImpl.isPEP` participates in the collapsed chooser and More-button logic in `MiuiResolverAdapterImpl`. |
| Provision · `com.android.provision` | `CarouselUtils.shouldShowNewCarousel` and `MiAppsHelper.isIndusAppsStateAvailable` return false on the inspected PEP branches. |
| Wallpaper Carousel · `com.miui.android.fashiongallery` | `checkShowOpenLockScreenDialog` requires the PEP branch's counter to be zero. It records 1 after the invitation. |
| Themes · `com.android.thememanager` | `needShowLockscreenMagazineOpenDialog` can reject a repeat invitation. Push code also records PEP. |
| System UI · `com.android.systemui` | `LockScreenMagazineController$4` and `MiuiConfigs` check feature configuration during setup. No direct tier3 comparison established here. |

### Request data, SDKs and bridges

| APK package | Last confirmed use |
| --- | --- |
| MSA · `com.miui.msa.global` | The [preinstall request](ads.md#what-clients-put-in-requests) carries legacy RSA3 and V4 RSA4. |
| Game Center · `com.xiaomi.glgm` | `DeviceLevelUtils` feeds reporting fields `pep` and `is_pep`. |
| Camera · `com.android.camera` | `Hw.b.h` feeds `deviceInfo.pep` in global push code. No camera feature restriction established. |
| Mi Virtual SIM · `com.miui.virtualsim` | `D3.l.c` feeds push JSON. The Note 14 4G and Pro 4G share the same APK digest. VSim Core installation separately checks legacy RSA and a client ID. |
| Feedback · `com.miui.bugreport` | `RsaFeatureUtils.c` supplies a push-data flag. |
| Mi Video · `com.miui.videoplayer` | Push code reads the feature tier. A separate tier3 comparison in `DeviceOptUtils` uses **search**. |
| Xiaomi Messaging · `com.android.mms` | `SmsEventAnalytics` checks property presence. The package's presence says nothing about the default SMS app. |
| Xiaomi Service Framework · `com.xiaomi.xmsf` | `b1.h.g` adds `rsa4_type` alongside `rsa3_type`. |
| Mi Music · `com.miui.player` | The bundled Zeus SDK reads the property at initialization. |
| Cleaner · `com.miui.cleaner` | Mi Global Ad SDK reads it. Security Center owns the shortcut decision. |
| Security Add · `com.miui.securityadd` | `BaseBridge.getRomRsa4` exposes the value to embedded web content. The downloaded logic was not examined. |
| ShareMe · `com.xiaomi.midrop` | `m4.a` stores legacy and feature values separately in fields `i` and `j`. No downstream tier3 decision established. |

### Recognizing an RSA version

| APK package | Predicate in the reference build |
| --- | --- |
| Package Installer · `com.miui.global.packageinstaller` | `H2.i.v` accepts tier1, tier2 and tier3. |
| System App Updater · `com.xiaomi.discover` | `com.xiaomi.market.util.t.x0` tests for a nonempty value. This package updates system apps. Google Discover routing is covered [separately](google-discover.md). |
| Settings · `com.android.settings` | `RsaUtils.isMiuiRsa4` accepts tier1 and tier2 for OneDrive segmentation. Default browser selection has its own feature check. |

**Framework, counted separately.** Every sampled `miui-services.jar` reads the feature property. `EnableStateManager` selects regional configuration. `PackageManagerServiceImpl.isRsa4` participates in international web-search handling.

## What carries across builds

Nine APK packages contain the feature key in every sample read here. Across the six HyperOS 4 builds, App Vault, App Finder, Game Center and Global Layout each match byte for byte. MSA, Package Installer and Xiaomi Service Framework match by DEX set even where their APKs differ. Intent Resolver and Provision each have multiple DEX variants. Copying the exact 14T branch to all seven builds would overstate the evidence.

**Negative controls.** The 14T Gallery library contains `tier3`, Google Messages contains `tier_3`, and an Android vector resource in `framework-res.apk` contains `tier3`. None of those matches establishes a read of the full property. The examined 14T File Manager, Weather, Downloads UI, Notes and Analytics Core APKs also lacked that full literal. The same holds for AppBox, AppCenter, AppCloud and AppEnabler in the Pro+ EEA sample. Interprocess calls, dynamically formed names and server decisions can escape this search.
