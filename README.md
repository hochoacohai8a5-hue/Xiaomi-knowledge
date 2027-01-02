# Xiaomi Knowledge

Independent research on Xiaomi device lifecycles, MIUI and HyperOS. This repository tracks how a device gets its software features, which components make those decisions, and how the rules change between releases.

**Why can two Xiaomi 14T phones on the same firmware animate differently?** A valid CPU/GPU rating can survive an update. When the rating is missing, the firmware rebuilds it from platform tables and device exceptions. In the ten Global builds examined here, that reconstruction changes from `3/3` to `2/2` across the HyperOS 1 → 2 boundary. The [Xiaomi 14T case study](docs/devices/xiaomi-14t.md) shows the exact resource entries and the code paths that consume them.

## Software Tier Gates

**Why can the 14T add Xiaomi widgets while offering only a Google Discover switch?** On three HyperOS 4 Global builds the App Vault APK is byte-identical. Two service properties govern different decisions. The Launcher can select Google, App Vault can hide its own icon, and Home can still open the widget picker. The 14T and Xiaomi 17 share that policy even though their graphics capabilities differ.

**Why can GetApps be available while Security Center gets no suggestions from it?** On the 14T, a regional rule includes Vietnam and a separate tier check declines the list. The [seven-ROM audit](docs/software-tier-gates/ad-readers.md) traces 27 APK packages and one system JAR. It distinguishes direct ad checks from prompts, preference defaults and reporting fields.

[Browse Software Tier Gates](docs/software-tier-gates/README.md) by the behavior you want to explain.

| Topic | What to check |
| --- | --- |
| [Xiaomi 14T · HyperOS 4](docs/software-tier-gates/degas.md) · [Tiếng Việt](docs/software-tier-gates/degas.vi.md) | Compare Home blur on two phones, then trace landscape rotation and Stack on Launcher 1383. Why can a stored layout change when the V2 device rating drops? |
| [Redmi Note 12 4G · 4 GB](docs/software-tier-gates/tapas.md) · [Tiếng Việt](docs/software-tier-gates/tapas.vi.md) | Six ROMs and a phone trace. Why unlock fly-in, Fast Launch, icon targeting and window overlap can disagree. [Build locally](tools/tapas-kitchen/README.md) · [Tự build và triển khai](tools/tapas-kitchen/README.vi.md) |
| [Animation and gestures](docs/software-tier-gates/animation.md) | Separate a rejected event, a simplified transition and missing icon artwork |
| [Blur](docs/software-tier-gates/blur.md) | Gray Control Center on MIUI 12.5, Launcher surfaces and WindowManager state |
| [Super Wallpaper](docs/software-tier-gates/super-wallpaper.md) | The MiWallpaper update method through Android 12 and Geometry on three Redmi phones outside the whitelist |
| [Advanced textures](docs/software-tier-gates/advanced-textures.md) | Switch visibility, user choice, glass and 29 package masks |
| [SurfaceFlinger and Computility V1/V2](docs/software-tier-gates/surfaceflinger.md) | Why the 14T Pro EEA sample ships release 2 and requests 6 at startup |
| [Google Revenue Share V3/V4](docs/software-tier-gates/google-revenue-share.md) | Init rules, legacy compatibility and conflicting properties |
| [Google Discover](docs/software-tier-gates/google-discover.md) | A selectable default versus Google-only routing |
| [App Vault and widgets](docs/software-tier-gates/app-vault.md) | Icon suppression, overlay service and Xiaomi picker compatibility |
| [Ads and recommendations](docs/software-tier-gates/ads.md) | Mi Browser, App Vault, App Finder, GetApps, Security Center and the `highEndPhone` fallback |

**Reproduce the results** · [RSA reader audit](docs/software-tier-gates/ad-reproduction.md) · [1,404 Launcher trials](docs/software-tier-gates/service-reproduction.md) · [1,750 SurfaceFlinger trials](docs/software-tier-gates/reproduction.md) · [Offline graphics explorer](reports/en/Software-Tier-Gates.html)

## UI

### [UI Power Menu](ui/ui%20power%20menu/README.md)

**Why does the Redmi Note 11 get the slider while a Redmi Note 12 4G still shows four buttons?** Two MIUI 14 Global builds ship byte-identical plugin APKs and theme archives. Their SystemUI hosts make different choices. The firmware study follows four paths from Android 11 to 13 and compares the defaults in HyperOS 1.

| Read | English | Tiếng Việt |
| --- | --- | --- |
| MIUI 12 Beta → HyperOS 1 | [UI history](ui/ui%20power%20menu/ui%20history/README.md) | [Lịch sử menu nguồn](ui/ui%20power%20menu/ui%20history/README.vi.md) |
| Experimental module · **no physical-device tests** | [Build, try and remove](ui/ui%20power%20menu/get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.md) | [Tự build, cài thử và gỡ · chưa thử trên máy thật](ui/ui%20power%20menu/get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.vi.md) |

[UI index](ui/README.md) · [26 firmware records and DEX locations](data/power-menu/README.md) · [Source and tests](tools/power-menu/README.md)

## [Xiaomi Modified](xiaomi%20modified/README.md)

Independent modifications beyond the controls in shipping Xiaomi software. [Tiếng Việt](xiaomi%20modified/README.vi.md)

**[Animation Viewpoint](xiaomi%20modified/animation/animation%20viewpoint/README.md)** · Change the unlock-to-app zoom live on Redmi Note 12 4G, tapas Global 208. Choose stock, RN11S 4G, Mi 9 or a custom scale, pivot and curve. The owner confirmed the three original presets on 0.1.0. Version 0.2.0 is an experimental build with offline tests.

[GitHub Release](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/tag/xk-viewpoint-tapas208-v0.2.0) · [Download the 0.2.0 kit](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.zip) · [Local kitchen](xiaomi%20modified/animation/animation%20viewpoint/KITCHEN.md) · [Cài đặt](xiaomi%20modified/animation/animation%20viewpoint/README.vi.md) · [Tự build](xiaomi%20modified/animation/animation%20viewpoint/KITCHEN.vi.md)

## Animation History

**Why does the app shrink on a Redmi Note 11S and grow on a Redmi Note 11 when you unlock?** The [Animation Viewpoint study](docs/animation-history/animation-viewpoint.md) traces the change to a single XML file between two MIUI 14 Global builds. Only `fleur` carries the 109.99755859375% → 100% variant in this sample. On later devices, the SystemUI callback can change while the XML stays identical.

[Browse Animation History](docs/animation-history/README.md) · [Tiếng Việt](docs/animation-history/animation-viewpoint.vi.md) · [95 builds and binary evidence](data/animation-history/viewpoint/README.md)

## Explore the research

| Question | Where to start |
| --- | --- |
| Why does the Redmi Note 7 Global show a gray Control Center on MIUI 12.5? | [Android 10 SystemUI analysis](docs/devices/redmi-note-7.md) · [Restore blur and undo](docs/guides/redmi-note-7-blur.md) · [Khôi phục nền mờ](docs/guides/redmi-note-7-blur.vi.md) |
| My 14T reads `v:1,c:2,g:2`. How can I try 3/3 and undo it? | [Check, change and restore with ADB](docs/guides/xiaomi-14t-animation.md) · [Hướng dẫn tiếng Việt](docs/guides/xiaomi-14t-animation.vi.md) |
| What changed from Launcher 4.39 to 8.01? | [Version history, DEX comparison and the Dart/Rust transition](docs/launcher/README.md) |
| Which condition affects a particular feature? | [146 searchable entries with method names and addresses](docs/launcher/catalog.md) |
| How do `deviceLevelList`, Folme, Computility V1/V2 and Lite interact? | [Device classification and worked examples](docs/framework/device-levels.md) |
| What happened to the `degas` exception? | [Ten Global OTA builds and three bundled Launchers](docs/devices/xiaomi-14t.md) |
| Why does the Advanced textures FAQ disagree with the 14T? | [14T vs 14T Pro, Settings code and paired firmware](docs/devices/advanced-textures.md) |
| How can I check a finding? | [Methods and reproduction](docs/methods.md) · [Data index](data/README.md) · [Sources](docs/sources.md) |

## One phone, several decisions

On the Xiaomi 14T Global `OS4.0.2.0.XNEMIXM`, the bundled Launcher is **8.01.03.348**. The separately studied **8.01.03.1383** has a different APK digest. Addresses and claims below retain their build context.

| Layer | What the Global OTA shows | What it decides |
| --- | --- | --- |
| Legacy CPU/GPU | Missing-key default `v:1,c:2,g:2` | A starting point for legacy consumers. A saved value can differ. |
| Computility V1 | CPU 4, GPU 4, version 2025 | The V1 property path returns 4. Each consumer chooses a threshold. |
| Computility V2 | CPU 2, GPU 2, device 2, version 2026 | The device value falls below the stacked Recents threshold in 348. |
| Settings | No background blur support declaration in six inspected property files | With a false runtime support flag, Settings removes the Advanced textures switch. |
| Service policy | `ro.com.miui.rsa.search` and `ro.com.miui.rsa.feature` both set to `tier3` by init | With ordinary Global inputs, route to Google and skip a specific ad card. The widget picker has its own compatibility check. |

The table describes static findings on this build. The [isolated SurfaceFlinger run](docs/software-tier-gates/surfaceflinger.md#what-changes-between-releases) also leaves all four graphics properties untouched on these inputs. Neither check establishes the persistent state, frame rate or thermal behavior of a particular phone.

## Check the evidence

Run from the repository root with Python 3.11 or later. The first command needs no downloads, phone or third-party packages. The second is optional and uses local copies of the [six matching APKs](data/launcher/builds.tsv).

```sh
python3 tools/verify.py
python3 tools/check_apks.py /path/to/apks
```

The [English catalog](data/launcher/gates.tsv) and [Vietnamese catalog](data/launcher/gates.vi.tsv) share IDs. For interactive filtering and simulations, download [the Vietnamese reports](reports/vi/README.md) and open the HTML files locally.

## Evidence policy

Record the model, codename, region, firmware, package version and source of each result. Separate a value shipped in an OTA from a value read on a running phone. Treat a community report as a lead until a second source or a reproducible observation establishes the mechanism.

See [contributing](CONTRIBUTING.md) for the evidence format and privacy checklist. The repository contains research notes, derived indexes and analysis tools. Obtain Xiaomi firmware and proprietary APKs separately. Xiaomi Modified distributes its own test modules separately from the research tree. This project is independent of Xiaomi.

Research snapshot · 2 January 2027
