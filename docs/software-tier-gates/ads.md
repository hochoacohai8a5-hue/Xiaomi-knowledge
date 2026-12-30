# Ads, recommendations and highEndPhone

[Software Tier Gates](README.md) · [RSA V3/V4](google-revenue-share.md) · [App Vault](app-vault.md) · [DEX calls](../../data/software-tier-gates/services/app-vault-calls.tsv)

**The Xiaomi 14T and Xiaomi 17 take the high-end branch for selected App Vault features.** In App Vault 13.33.61, that branch skips a specific advertising card, suppresses an online app-recommendation path and changes the first-run default. None of those findings establishes an ad-free phone.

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
