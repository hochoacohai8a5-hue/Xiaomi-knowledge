# Google Discover and the page to the left of Home

[Software Tier Gates](README.md) · [RSA V3/V4](google-revenue-share.md) · [App Vault](app-vault.md) · [Reproduce](service-reproduction.md)

A phone can open Google Discover on the first swipe and still let the user switch to App Vault. Three questions matter. Is the page enabled? Can the user change the provider? Which provider does the Launcher select?

## Default versus enforced routing

The following rows use the original ARM64 functions from Launchers 338/339 and 348. The inputs are Global, an empty legacy RSA value and an empty customized region. Results agree for `tanzanite`, `pudding` and `degas` on both binaries.

| `ro.com.miui.rsa.search` | Saved provider | Can switch | Use Google | Settings writes requested in isolation |
| --- | --- | --- | --- | --- |
| `tier2` | Empty | Yes | Yes | Store Google and enable the page |
| `tier2` | App Vault | Yes | No | None |
| `tier2` | Google | Yes | Yes | None |
| `tier3` | Empty, App Vault or Google | No | Yes | None |

On the tier2 empty-choice path the intercepted requests are `switch_personal_assistant=personal_assistant_google` and `open_personal_assistant=1`. With `personal_assistant_app_vault` saved, switching only the search tier from 2 to 3 changes the routing result. **The tier3 path returns before it reads the saved choice** on these three devices. Editing that setting alone cannot override this branch.

`useGoogle=true` describes provider selection. A separate on/off control, package availability and the overlay service affect what a swipe displays. The replay did not draw a screen, commit a Settings write or exercise the Google app.

## Two native decisions

The addresses below are ELF virtual addresses in `lib/arm64-v8a/libapp_launcher.so`. [Verify the binary hashes](../../data/software-tier-gates/services/firmware.tsv) before comparing offsets.

| `PersonalAssistantUtils` function | 338 and 339 | 348 |
| --- | --- | --- |
| `can_switch_minus_screen` | `0x709e0c` | `0x709e74` |
| `is_use_google_minus_screen` | `0x70a0f8` | `0x70a438` |
| `get_rsa_search_client_id` | `0x709efc` | `0x709f64` |
| `get_rsa_client_id` | `0x709cbc` | `0x709d24` |
| `is_l12a_or_l12u_ota` | `0x709dbc` | `0x709e24` |
| `get_current_personal_assistant` | `0x70a71c` | `0x70aa08` |

The switch helper accepts **any** of these conditions.

1. V4 search is `tier1` or `tier2`.
2. The legacy property is `tier1_5` or `tier2`.
3. The device is `diting` or `plato` and a nonempty provider choice survived.

The routing helper has additional checks. On the three sampled products, V4 `tier3`, customized region `mx_telcel` or `lm_cr`, or V3 `tier1` can select Google ahead of the saved choice. The product eligibility code also differs between 338/339 and 348. Build 348 reads `ro.product.device` once more before the RSA reads. Keep the build in any comparison.

## The conflicting input test

Hold the product at `degas_global` and the saved choice at App Vault. The last two rows deliberately combine old and new settings.

| Search | Legacy | Customized region | Rust can switch | Rust uses Google | App Vault enum from static DEX |
| --- | --- | --- | --- | --- | --- |
| `tier2` | Empty | Empty | Yes | No | `USER_BOTH` |
| `tier2` | Empty | `mx_telcel` | Yes | Yes | `USER_BOTH` |
| `tier2` | `tier1` | Empty | Yes | Yes | `USER_BOTH` |
| `tier3` | `tier2` | Empty | Yes | Yes | `USER_GOOGLE` |

Compare [switch.tsv](../../data/software-tier-gates/services/switch.tsv) with [routing.tsv](../../data/software-tier-gates/services/routing.tsv) by binary, search, legacy, device and saved choice. The switch helper does not read the region. The final column comes from the [App Vault decision table](google-revenue-share.md#app-vault-classification).

## Why the Settings row changes

All three Dart snapshots contain the English text “Swipe right on the Home screen to open Google Discover”, as well as the two provider names. Finding a label in an APK only establishes its availability.

In **339** `libapp.so`, `PersonalAssistantCapability.initialize` at `0x1e1abf0` reads legacy RSA, search RSA, customized region, device and the saved choice. The adjacent log labels identify `isL12OTA`, `canSwitch` and `onlyGoogle` at static offsets `0x4860`, `0x4868` and `0x4870`.

- The Settings path loads `canSwitch` at `0x14d7fc8` and branches at `0x14d8040`. It calls `Utilities.getCurrentPersonalAssistantName` at `0x14d8050` on the selectable path, or `Utilities.getCurrentPersonalAssistantState` at `0x14d8064` on the other path.
- `_SettingsPageState._setGlobalPersonalAssistSettingsForConsistency` at `0x1dbc5f4` consults both flags and an App Vault compatibility check. Resolving the Settings entry and rendering the final row involve more than the Rust return value.

Xiaomi's [14T instructions](https://www.mi.com/ph/support/faq/details/KA-507683/) illustrate the toggle. Its [Redmi 13C instructions](https://www.mi.com/global/support/faq/details/KA-497669/) illustrate a chooser on another model. The Redmi Note 14 4G findings here come from the `tanzanite` OTA and code replay.
