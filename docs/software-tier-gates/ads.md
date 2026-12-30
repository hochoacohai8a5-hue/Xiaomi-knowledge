# Ads, recommendations and highEndPhone

[Software Tier Gates](README.md) · [RSA V3/V4](google-revenue-share.md) · [App Vault](app-vault.md) · [Package catalog](ad-readers.md) · [Reproduce](ad-reproduction.md)

**Why can GetApps be available on a Xiaomi 14T in Vietnam while Security Center gets no app suggestions from it?** The framework checks whether the region qualifies for the package. Later, GetApps checks the device tier before agreeing to provide a recommendation list. On the Xiaomi 14T Global build `OS4.0.2.0.XNEMIXM`, Vietnam passes the region check and the shipped `tier3` blocks that list.

The [seven-ROM audit](ad-readers.md#firmware-and-coverage) found code reading `ro.com.miui.rsa.feature` in **27 distinct APK packages and one system JAR**. Only App Vault and App Finder also contained both `tier3` and `highEndPhone`. Mi Browser and GetApps make their own tier decisions without that fallback key. The audit covered 1,580 of 2,988 identified APK paths. It measured no ad impressions.

## What a tier can change

| Decision | Example on the 14T reference build | What the code establishes |
| --- | --- | --- |
| Load an ad | Mi Browser and App Vault | A local guard rejects an H5 ad path or skips a specific card. |
| Offer a recommendation | App Finder and GetApps | A client skips a suggestion or declines another app's request. A suggestion can be unpaid. |
| Set a default | App Finder and App Vault | A missing preference gets a tier-dependent default. A saved choice can change the result. |
| Enable a package | Framework and GetApps | Region membership qualifies the package for one enablement path. |
| Build a request | MSA, Camera and Mi Virtual SIM | Code places the tier or a derived flag in a payload. A payload alone cannot establish delivery, server policy or display. |
| Recognize an RSA generation | Settings and Package Installer | Consumers accept different sets of tier labels. |

Below, **PEP** follows names such as `isPEP()`, `isMiPep()` and `pep` in the binaries. The code supports a specific comparison in each example. We have no authoritative expansion of the acronym or evidence of a universal PEP service.

## From region eligibility to a recommendation

In `miui-services.jar`, `com.miui.server.EnableStateManager.updateConfigFromFile()` reads the RSA properties and the enablement resource. A nonempty `.feature` selects the V4 list. In [all seven copies](../../data/software-tier-gates/ads/getapps-regions.tsv) of `framework-ext-res.apk/res/raw/enable_list`, the GetApps entry includes Vietnam in both the legacy `rsa_enable_list.tier2` group and the V4 `rsa4_enable_list.tier_all` group. The latter contains 16 regions. The raw resource has the same SHA-256 on all seven builds.

Security Center 13.8.1-261023.1.1 and GetApps 602-15.2.4.0 then make a separate decision on `degas`.

1. Security Center's `com.miui.appmanager.AppManageUtils.I(Context)` calls `check_rec_list_feature` on `content://com.xiaomi.mipicks.securitycenter.provider.feature`.
2. GetApps dispatches the call in `com.xiaomi.market.provider.SecurityCenterFeatureProvider.call()`. Its `isRecFeatureSupported()` consults `DeviceManager.isMiPep()`. The latter returns 1 when `getRomRsa4()` equals `tier3`.
3. On this branch the provider returns `is_support_rec_list=false`. The caller stops before obtaining the recommendation host. The other branch still has region, channel, privacy and configuration checks.

This explains how a check in one APK changes another app's behavior. Security Center also reads the property locally for a **different** decision. Its `LauncherLoadingFinishedReceiver.a()` skips adding a Cleaner shortcut on the PEP path, with exceptions for `diting`, `plato`, `nuwa`, `fuxi`, `ishtar`, `corot`, `aristotle`, `houji` and `aurora`. Those exceptions apply to that shortcut only.

GetApps skips the new-user promotion in `NewUserFloatDisplayManager.start()` and rejects the native introduction page in `ProvisionRecommendationListWrapper.shouldShowNativeIntroPage()`. It still has code for reporting `miPep` and `mi_pep`. The [method index](../../data/software-tier-gates/ads/calls.tsv) ties both ends of the provider call to their respective file hashes.

## Mi Browser gates a local ad path

In Mi Browser 14.54.0.10-gn, `miui.browser.os.SystemUtil.isPEP()` uses the feature property. If true, `com.android.browser.nativead.LocalH5AdManager.canShowOrLoadH5Ad(int)` returns false. A separate `BrowserHomeHotNewsPopupController.shouldShowHomeHotNews()` guard suppresses a news prompt. TalkBack and other conditions can also prevent display. Seeing no ad does not identify which guard fired.

The H5 decision concerns an app-managed placement. It says nothing about ads embedded in websites. For Mi Browser and GetApps the other five HyperOS 4 samples match the ZIP central directories of the 14T files. Their full APKs were not verified in this comparison.

## App Finder and App Vault

App Finder 1.22.6 and App Vault 13.33.61 each have the same whole-file digest across the six HyperOS 4 samples, including phones on opposite tiers. The matching digests hold separately for each package. The Pro+ Global HyperOS 3 build ships older versions.

App Finder's `Q1.f.o()` caches the feature decision. A known tier takes precedence. For a missing, empty or `unknown` value, the `tr` and `ru` region branches return false. Elsewhere, `n7.b.C()` reads `pref_is_pep_device`, which the remote configuration parser populates from `highEndPhone`.

- `J7.d.run()` skips the `more_app` branch when the predicate succeeds. Otherwise it still checks `pref_show_getapps`, `search_online_apps_open_or_not` and query type.
- `n7.b.A()` uses the inverse of the predicate as the default for `home_recommend_apps_is_open_or_ont`. An explicit preference takes priority.

App Vault has its own [DEX call index](../../data/software-tier-gates/services/app-vault-calls.tsv). The following preference and placement checks are specific to App Vault 13.33.61.

## Which value wins

In `classes2.dex`, `ie.f.i()` reads `ro.com.miui.rsa.feature` with the sentinel `unknown` and normalizes an empty result. `ie.f.q()` caches a Boolean. The label `highEndPhone` is a real configuration key. The method name `q` is obfuscated.

| First matching condition | Result of `ie.f.q()` |
| --- | --- |
| Feature value is `tier3` | True |
| Another explicit value, including `tier2` | False |
| Feature missing, empty or `unknown` and `ro.miui.build.region` equals `tr` or `ru`, ignoring case | False |
| Remaining fallback cases | Read the stored value for `highEndPhone`, default false |

In `re.a.accept(Object)`, the `BranchScreenConfig` parser reads `highEndPhone` with `JSONObject.optBoolean` and stores it through `miui.utils.d.k` using the key derived by `re.b.c`. The same response parser recognizes `showGetApps`, `adPositionGame`, `adPositionAll`, `loadAdNum`, `totalMixAppCount`, `recCardNumber`, `firstBrowser` and `secondBrowser`. The parser establishes which fields the client understands. We did not capture a live configuration response.

A stored true value cannot outrank an explicit `tier2` here. Conversely, the explicit `tier3` branch succeeds before the regional fallback. The sampled [ROM rules](google-revenue-share.md#the-three-global-builds) therefore predict false for Redmi Note 14 4G and true for both Xiaomi devices, assuming the properties reach the process as shipped.

## What the branch actually changes

| Code location | Decision when the predicate is true | Scope |
| --- | --- | --- |
| `PAApplication.onCreate` in `classes.dex` | The first-launch path writes false to `home_recommend_apps_is_open_or_ont` | Initial preference, spelled as shipped |
| `miui.utils.d.j()` | Uses the inverse of the predicate as the default when reading that preference | An existing preference can determine the result |
| `miui.branch.searchpage.online.a.b(String, rd.a)` | Returns without scheduling `OnlineRecAppManager$addRequestWord$3` | On the other branch `showGetApps` must still equal 1 |
| `miui.branch.zeroPage.viewmodel.b.e(boolean)` | Bypasses cached hot-card insertion and the `BranchMaskViewModel$addHotAdCard$1` load path for placement `1.386.4.6` | This is a direct ad-specific check. The other branch also depends on search style, cache and refresh state |
| `SettingSearchContentFragment`, `SettingsFragment` and `BranchActivity` | Consult the same predicate when configuring search options, shortcuts or preference handling | These code references alone cannot quantify impressions |

### A second placement limits the conclusion

In `b.e(boolean)`, locate the **second** call to `ie.f.q()`. The true branch jumps over the block that uses `AdListItem`, constructs `addHotAdCard$1` and calls the loader with `1.386.4.6`. Both paths then reach another check. `u8.e.y()` reads `search_page_style`. A style of 3 skips the next block, which otherwise handles placement `1.386.1.23` under additional conditions.

This is why the result is specific to a placement. The shared code contains other ad paths. A reachable request, a filled response and an impression on screen each require separate evidence. We did not measure impressions, ad volume, geographic fill rates or battery use.

## What this says about the 14T

The feature predicate reads neither RAM nor GPU performance on the explicit-tier path. App Vault has a separate RAM classifier in `oa.l.f()`, which rounds a memory estimate up to GiB and applies thresholds at 6 and 8. The 14T can share a service decision with the Xiaomi 17 while [SurfaceFlinger makes different graphics requests](surfaceflinger.md#what-changes-between-releases).

The [Play listing](https://play.google.com/store/apps/details?id=com.mi.globalminusscreen) declares ads. Xiaomi's [App Vault privacy description](https://trust.mi.com/docs/miui-privacy-white-paper-global/4/5) and [advertising description](https://trust.mi.com/docs/miui-privacy-white-paper-global/4/13/) document the broader advertising context. The APK manifest also references Google Mobile Ads, Xiaomi Columbus and Pangle. Those declarations alone do not identify which placement loads on a device.

**Open question.** Hiding the full App Vault entry while retaining its widget picker reduces access to the feed. The icon check reads `.search`, whereas the hot-card check reads `.feature`. No inspected branch consults ad volume to decide whether to hide the icon. The theory that Xiaomi hid the app because users complained about excessive advertising remains unverified.

## What clients put in requests

**MSA** reads legacy `ro.com.miui.rsa` and V4 `ro.com.miui.rsa.feature` separately. In the preinstall ad client, `com.xiaomi.ad.internal.server.h.f` carries the source name `PreinstallInfoServer.java`. Method `n()` uses `AndroidUtils.getRsa30()` and `getRsa40()` to populate `RSA3` and `RSA4`. Method `l(HttpRequest)` attaches the result under `deviceInfo`. This preserves both generations in one request. A separate reporting path reads `.search`.

**Camera** 6.7.000710.0 reads the property in `Hw.b.h()`. Method `lh.a.c()` puts 1 for tier3 and 0 otherwise under `deviceInfo.pep`, beside brand and device. Callers include `com.miui.camerainfra.cloudconfig.push.global.FcmPushInitializer.unRegister()`. **Mi Virtual SIM** 5.0.9-gl uses `D3.l.c()` and `com.miui.global.module_push.utils.a.h()` for a similar push payload. Neither trace establishes an ad in the camera or SIM UI. Game Center records `pep` and `is_pep` separately from `level`.

A feature check can also just classify the ROM. Package Installer accepts tier1, tier2 and tier3 for an RSA 4 test. Settings' `RsaUtils.isMiuiRsa4()` accepts tier1 and tier2 in the OneDrive segmentation path. System App Updater tests whether the value is nonempty. Applying any one of these rules to every app would give incorrect predictions.

Xiaomi's [14T personalization FAQ](https://www.mi.com/global/support/faq/details/KA-507647/) describes the effect of disabling personalized recommendations on ad relevance. That user setting answers a different question from whether a client will request a particular placement. See the [complete package catalog](ad-readers.md) for SDK-only reads, system UI branches and false positives.
