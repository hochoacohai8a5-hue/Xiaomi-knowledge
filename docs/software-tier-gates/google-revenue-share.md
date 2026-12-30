# Google Revenue Share V3 and V4

[Software Tier Gates](README.md) · [Discover routing](google-discover.md) · [App Vault](app-vault.md) · [Ads](ads.md) · [Reproduce](service-reproduction.md)

**Xiaomi 14T and Xiaomi 17 ship the same two service tiers in these Global builds.** Redmi Note 14 4G ships a different pair. The 14T and 17 also differ in [Advanced textures](advanced-textures.md#switch-visibility). A single device ranking cannot explain both outcomes.

The [expanded advertising audit](ad-readers.md#firmware-and-coverage) adds the Pro 4G, Pro 5G and two Pro+ samples. The three-ROM comparison below retains the narrower scope of the Launcher replay.

## The three Global builds

| Phone | Codename | Android 17 OTA | MiuiHome 8.01.03 | `.search` | `.feature` |
| --- | --- | --- | --- | --- | --- |
| Redmi Note 14 4G | `tanzanite` | `OS4.0.1.0.XOGMIXM` | 338 | `tier2` | `tier2` |
| Xiaomi 17 | `pudding` | `OS4.0.6.0.XPCMIXM` | 339 | `tier3` | `tier3` |
| Xiaomi 14T | `degas` | `OS4.0.2.0.XNEMIXM` | 348 | `tier3` | `tier3` |

All three ship the **same App Vault APK**, `com.mi.globalminusscreen` 13.33.61 (20260937). The three MiuiHome APKs and Dart libraries differ. Builds 338 and 339 share a byte-identical Rust `libapp_launcher.so`. This pair lets us vary a property while keeping the native decision code fixed. The [build register](../../data/software-tier-gates/services/builds.tsv) identifies every OTA. The [file index](../../data/software-tier-gates/services/firmware.tsv) records the SHA-256 values.

## How the ROM selects a tier

Each `/mi_ext/etc/build.prop` contains `ro.miui.customized_clientid=2`, on lines 18, 27 and 25 respectively in the table order. That common value satisfies the trigger in the model's init file. The **file bundled with the ROM** supplies the actual tier.

| Under `/mi_ext/etc/init/` | Lines 3 and 4 set | Google client ID suffixes for `.ms` and `.pg` |
| --- | --- | --- |
| `init.miui.google_revenue_share_v4_tier2.rc` | `tier2` on both keys | `terr1-rso2` and `deo2` |
| `init.miui.google_revenue_share_v4_tier3.rc` | `tier3` on both keys | `terr1-rso3` and `deo3` |

The two tier3 files match byte for byte. In the Redmi file, the Philippines override that mentions `tier0` is commented out. The separate `.pg3` client ID in another init file does not set the legacy RSA property. These are shipped rules. Check a booted phone for effective values.

## Follow each reader

| Input | Reader | Decision |
| --- | --- | --- |
| `ro.com.miui.rsa` | Launcher and App Vault | Legacy V3 compatibility, with different precedence in each consumer |
| `ro.com.miui.rsa.search` | Rust, Dart, App Vault `h4.a` and `oa.l` | Provider choice, Google routing, App Vault classification and icon policy |
| `ro.com.miui.rsa.feature` | [GetApps and Security Center](ads.md#from-region-eligibility-to-a-recommendation) | Provider eligibility for an app recommendation list |
| `ro.com.miui.rsa.feature` | App Vault `ie.f.i()` and `ie.f.q()` | [High-end branch](ads.md#which-value-wins) for selected search, recommendation and advertising paths |
| `ro.miui.customized.region` | Launcher | Extra Google routing rules for `mx_telcel` and `lm_cr` |
| `ro.miui.build.region` | Launcher and App Vault | Default-provider logic and a regional fallback for the feature check |
| `ro.product.device` and saved `switch_personal_assistant` | Launcher and App Vault | OTA compatibility for `diting` and `plato` |

The V3 and V4 names come from App Vault's `rsa 3_0` and `rsa 4_0` log messages and the V4 init filenames. V3 here describes **legacy logic still present in the sampled HyperOS 4 code**. The study does not date the rollout of either scheme. Xiaomi's naming establishes a link to its Google Revenue Share configuration. The files reveal no contract terms, payment amounts or evidence identifying who required the UI decisions.

## App Vault classification

`h4.a.<clinit>` reads the two properties and constructs the membership sets. `h4.a.a()` returns `MinusScreenManager$MinusScreenType`. A nonempty V4 value takes precedence, even when it is unrecognized.

| Active input | Value | Result |
| --- | --- | --- |
| V4 `.search` | `tier1` or `tier2` | `USER_BOTH` |
| V4 `.search` | `tier3` | `USER_GOOGLE`, or `USER_BOTH` for the OTA exception below |
| V4 `.search` | Any other nonempty string, including `tier0` | `USER_NONE` |
| V3 `.rsa` with empty V4 | `tier1` | `USER_GOOGLE` |
| V3 `.rsa` with empty V4 | `tier1_5` or `tier2` | `USER_BOTH` |
| V3 `.rsa` with empty V4 | Other nonempty value | `USER_NONE` |
| Both empty | — | `USER_XIAOMI` |

The exception requires **both** a case-insensitive `diting` or `plato` match and a nonempty saved provider. It does not grant a corresponding exemption from [icon suppression](app-vault.md#when-the-icon-disappears).

Two useful counterexamples follow from these rules.

- **The same label changes meaning.** V3 `tier1` selects Google. V4 `tier1` admits both providers.
- **Consumers can disagree.** With V4 `tier3` and legacy `tier2` on `degas`, the Rust switch helper accepts the legacy value, the routing helper still returns Google, and App Vault predicts `USER_GOOGLE`. This is a synthetic conflict from the [replay](google-discover.md#the-conflicting-input-test). We have no evidence that these ROMs ship with that pair.

The three ROMs always pair matching search and feature values. Their different roles follow from the property reads and the branches that consume them. Comparing the three pairs alone would leave those roles ambiguous.
