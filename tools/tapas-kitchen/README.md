# Build a local MiuiHome experiment for Redmi Note 12 4G

[Tiếng Việt](README.vi.md) · [Six-ROM analysis](../../docs/software-tier-gates/tapas.md) · [Phone observations](../../data/software-tier-gates/tapas/README.md) · [ADB controller](phone.py)

**Stay on 11727 for the unlock fly-in.** Choose 11770 only to study the Xiaomi 14T Launcher's icon lookup and spring response on the same Redmi. A Launcher update can cost you the Home layout. Both routes keep the existing OS and HyperUnlocked configuration.

**Status on 2 January 2027.** Earlier private Tapas Motion builds produced the phone observations. This smaller source build uses its own package, `dev.xk.tapaskitchen`. All four local module builds passed API 35 signature verification. Java hooks ran in a simulated JVM environment. Automated controller tests use mock ADB. **This Kitchen revision has not run on a phone.** The settled-swipe target loss and the rapid A → B → C stall remain open.

| Active Launcher | First profile | Separate follow-up | Limit |
| --- | --- | --- | --- |
| tapas `11727` · `/product/priv-app/MiuiHome/MiuiHome.apk` | `fly` checks the unlock path | `native` adds Fast Launch and related methods | An accepted Fast Launch does not demonstrate visible overlap |
| degas `11770` · `/data/app/…/base.apk` on tapas | `icon` includes Fly and five icon-related methods | `pace` adds spring response adjustment | Changing response cannot recover a missing View |

## 1. Check the phone and set up the build host

- Only `tapas` 4 GB, user 0, Global `OS2.0.208.0.VMTMIXM`, Android 15 API 35, default MiuiHome and gesture navigation. Storage capacity is incidental. Excludes `topaz`, the 14T itself, 6/8 GB phones and OTA 210. The factory APK matches 210 byte for byte, while the framework lies outside that APK.
- Have working authorized ADB with APK installation, root with `su -M` and Vector with its CLI and Xposed API 82 support. Keep an independent ADB path open and ensure access to Settings or your root manager if Home fails. Record your pages, widgets and folders. Only replace Home on a single-user test device where layout loss is acceptable.
- Use **Bash on Linux x86-64**, Python 3.11+ and Java 21 with `keytool`. The pinned Linux x86-64 `aapt2` cannot run directly in ARM64 Termux. SSH into the build host if needed. Run separate blocks and stop at errors. Do not source the scripts. Disabling errexit keeps the session open after a failed command.

```bash
set +e
set +o errexit
sudo apt-get update
sudo apt-get install git adb openjdk-21-jdk-headless python3 curl unzip openssl coreutils file
git clone https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge.git
cd Xiaomi-knowledge/tools/tapas-kitchen
java -version
python3 --version
adb devices -l
python3 phone.py check
```

For an existing checkout, use `git pull --ff-only` and enter `tools/tapas-kitchen`. All remaining blocks start there. For multiple devices export `ANDROID_SERIAL` for the intended device before checking. Keep the value private. The read-only `check` compares paths, version name, code and SHA-256 for the active Launcher and checks the factory APK. It does not test Vector injection.

```bash
adb shell dumpsys activity com.miui.home/.launcher.Launcher |
  grep -E 'sDeviceLevel:|sDeviceLevelFromFolme:|sComputilityLevel:|sDeviceLevelTransitionAnimRatio:|sCurrentAnimationRate:'
adb shell "su -M -c 'id'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'"
python3 phone.py status
```

Disable previous Tapas Motion packages in Vector and any other module changing Home transitions. Leave HyperUnlocked as it is. If the old tools are hidden in the UI, use only the line for the old package you have identified and verify its state. Disable an unsafe profile before restarting Home.

```bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.tapasmotion'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.tapasmotion.donor'"
python3 phone.py status
```

After confirming that the old hooks are disabled, restart Home to discard hooks still loaded in memory.

```bash
adb shell "su -M -c 'am force-stop --user 0 com.miui.home'" &&
adb shell am start --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME -p com.miui.home
```

## 2. Obtain one original APK for the chosen branch

[OTA URLs and fingerprints](../../data/software-tier-gates/tapas/roms.json) identify each build by its full version. `prepare.sh` stages a copy, checks its SHA-256 and selected DEX sites and only then writes `out/input/11727.apk` or `out/input/11770.apk`. Your original kitchen input is unchanged.

| Build | Version | SHA-256 |
| --- | --- | --- |
| tapas 208 · 539411727 | RELEASE-5.39.40.11727-12151939 | `f834c5ad3970c453ad0fd29a64bc00e1ece46e751d6b93641baed271db072223` |
| degas 208 · 539411770 | RELEASE-5.39.40.11770-11031659 | `f588d408d7941d204114653715832d46f5f19d9d942dd49df8ecfa831a8a119b` |

**From the phone.** The first block reads the factory file even when 11770 is active. Use the second only with the original 14T APK already in Download.

```bash
mkdir -p out &&
adb pull /product/priv-app/MiuiHome/MiuiHome.apk out/factory.apk &&
bash prepare.sh 11727 out/factory.apk
```

```bash
mkdir -p out &&
adb pull /storage/emulated/0/Download/MiuiHome-14T-11770.apk out/donor.apk &&
bash prepare.sh 11770 out/donor.apk
```

**11770 already installed and Download is empty.** When `check` reports `11770 update`, pull the active base APK directly. Leave the personal data directory on the phone.

```bash
(
  python3 phone.py check | grep -q '^MiuiHome 11770 update ' || exit 1
  active=$(adb shell pm path --user 0 com.miui.home | tr -d '\r')
  [[ $active =~ ^package:/data/app/[A-Za-z0-9_./~=+-]+/base\.apk$ ]] || exit 1
  mkdir -p out &&
  adb pull "${active#package:}" out/current.apk &&
  bash prepare.sh 11770 out/current.apk
)
```

**From a decoded ROM.** Substitute the directory containing `priv-app/MiuiHome/MiuiHome.apk`. You can also supply a path to the original APK directly.

```bash
bash prepare.sh 11727 "$HOME/roms/tapas-208/product"
bash prepare.sh 11770 "$HOME/roms/degas-208/product"
```

**From a full OTA or raw product.img.** For ZIP or `payload.bin` install [payload-dumper-go](https://github.com/ssut/payload-dumper-go) in PATH. Only product is requested. Extraction uses [fsck.erofs](https://manpages.debian.org/trixie/erofs-utils/fsck.erofs.1.en.html) or read-only debugfs on ext4. Allow space for the partition and expanded files. Do not feed incremental OTAs, super.img or sparse images directly. The archive/image path follows upstream tool interfaces and was not run end to end here. Direct APK and decoded product inputs were tested.

```bash
sudo apt-get install erofs-utils e2fsprogs
bash prepare.sh 11727 "$HOME/roms/tapas-208-full.zip"
bash prepare.sh 11770 "$HOME/roms/degas-208-full.zip"
```

## 3. Route A · Keep 11727

The [11727 code](src/11727/Motion.java) changes the Low/Lite predicate only while a selected call is on the same thread. Context is restored even on exceptions. Other checks in `Launcher.shouldShowUserPresentAnimation` stay active. `native` adds `FastLaunchUtils$Companion.isSupportFastLaunch` plus optional helpers. This profile already includes hooks.

**Build locally.** The first run fetches tools and checks [digests](buildtools/SHA256SUMS). Only the new module is signed. Keep the private key and password under `~/.local/share/tapas-kitchen/` confidential and back them up securely to sign subsequent profile changes.

```bash
bash build.sh fly out/input/11727.apk &&
bash build.sh native out/input/11727.apk &&
python3 tests/smoke.py 11727 out/input/11727.apk
```

**Install Fly first.** After READY, lock from Home for three seconds and unlock to the same page. Observe the icons.

```bash
python3 phone.py apply fly && python3 phone.py status
```

**Only continue if Home is stable.** Install the second profile for Fast Launch. Open one app from its icon, wait and swipe home. Separately retap that same icon during the close.

```bash
python3 phone.py apply native && python3 phone.py status
```

`FLY allowed=true bypass=1` records a decision. Verify the effect visually. `FAST allowed=true` does not establish that two windows stayed visible. A different icon can end A before Launcher checks Fast. The four Redmi APKs examined lack the old-element handoff group seen on 14T. Stop here for Fly or Fast.

## 4. Route B · Use 11770 on the Redmi framework

The [11770 code](src/11770/Motion.java) covers three opening and two closing methods across `WindowAnimParamsProvider` and `NavStubView`. At ten examined sites 11727 consults `isUseSimpleOpenCloseAnim`. The corresponding 11770 sites use nine Low/Lite checks and one including Special. Updating the APK alone can produce a centered zoom. `icon` leaves Fast alone. `pace` additionally scopes `setAnimParamByType` and `getModifyResponse` to the same spring during `OPEN_FROM_HOME` and `CLOSE_TO_HOME`.

**Build before changing Home.**

```bash
bash build.sh icon out/input/11770.apk &&
bash build.sh pace out/input/11770.apk &&
python3 tests/smoke.py 11770 out/input/11770.apk
```

**Skip the update on an existing 11770 installation.** When starting from 11727, run `python3 phone.py off` if Kitchen is enabled. Recheck `status`. Have an independent layout recovery plan. The flag acknowledges the risk of losing layout or widget state.

```bash
python3 phone.py update out/input/11770.apk --accept-layout-risk &&
python3 phone.py check
```

The script requires package-specific rollback support and a single user. It takes a backup before installing the exact Xiaomi APK via `adb install -r`. Expect `11770 update`. Test Home, Recents, widgets and gestures before enabling hooks. Stop if Package Manager rejects the signature.

**Try icon.** Launch from a single existing icon, then swipe home. Repeat on the same page with the same icon after waiting 2–3 seconds.

```bash
python3 phone.py apply icon && python3 phone.py status
```

**Only test pace to investigate speed.** Wait for Home to settle between trials. Treat dock icons as separate controls.

```bash
python3 phone.py apply pace && python3 phone.py status
```

`pace` does not fix `target=false`. The historical `0.32 → 0.256 → 0.32` sequence at a tier ratio of 0.8 describes spring response. Velocity and settling thresholds also affect elapsed time. The correction preserves zero, caps the adjustment and excludes other motion types.

## 5. Check logs and Vector scope

`apply` checks the active Launcher, memory class, default Home and previous modules. It installs the local module, compares the installed SHA-256, enables it and adds `com.miui.home/0` only to an empty scope. It reads the state back, restarts Home and looks for the expected READY on a new PID, then checks that PID two seconds later. An activation error triggers a best-effort disable. Loss of ADB, SSH or the controller can interrupt it. Always recheck. Force-stopping Home does not switch a profile compiled into an APK.

```bash
python3 phone.py status
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope ls dev.xk.tapaskitchen'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls -e'"
```

If Vector hides Home, `apply` already uses the CLI. Only use the following repair after confirming the installed Kitchen package, correct profile and an empty scope. Run the appropriate `apply` again to verify activation. Avoid `scope set` on another module as it replaces the entire list.

```bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope add dev.xk.tapaskitchen com.miui.home/0'"
```

Use a second terminal for live logs. Stop with Ctrl+C. Restart the PID filter after each profile change. Keep logs private because activity and package names may appear.

```bash
adb logcat -b main -v threadtime -T 1 TapasKitchen:I '*:S'
```

```bash
bash ../tapas-target-read.sh history
bash ../tapas-target-read.sh live
```

| Signal | Interpretation |
| --- | --- |
| Install success or enabled with empty scope or missing READY | Check module digest, scope, PID and Vector warnings. Old PID logs cannot confirm the active build. |
| `SKIP raw`, `SKIP target` or `SKIP simple=true` | Review build, APK, memory and Folme. Keep the guard intact. |
| `ICON_OPEN` with `targetView=true` and `ignoreIcon=false` | Compare the starting rectangle with the icon. Assess closing separately. |
| `ICON_CLOSE_NAV bypass=1 target=false` | Low was bypassed but lookup returned null. Check task, component, user, page and attached View. Four historical late swipes fit fallback Y=800 on 1080 × 2400. No fixed timeout was established. |
| `multi=false` | Kitchen does not explicitly enable multi. This reflects module configuration only. |

## 6. Disable, uninstall and revert

**Disable first.** This keeps the installed Launcher. The optional second block removes only Kitchen after a successful disable.

```bash
python3 phone.py off && python3 phone.py status
```

```bash
adb uninstall dev.xk.tapaskitchen
```

**If Home is stuck and the controller fails**, use an independent ADB session. Verify disabled state before running the Home restart block in section 1. For an older module, use its actual package from section 1. Do not crash SystemUI.

```bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.tapaskitchen'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'"
```

**Remove only the MiuiHome update** when 11770 is active over factory 11727, modules are off and layout risk is acceptable. Expect `11727 factory` with the correct hash. Check Home and Recents. Reinstall `fly` from route A if desired.

```bash
python3 phone.py rollback --accept-layout-risk && python3 phone.py check
```

Both `update` and `rollback` create a separate live archive under `~/.local/share/tapas-kitchen/backups/`. Existing user_de and user directories are discovered before a temporary tar is made on the phone. The script pulls it, compares SHA-256, requires a nonempty preferences XML and checks the SQLite header of a DE Launcher database. A missing CE directory was observed. An invalid tar, absent DE database or missing preferences stops the change. **A live archive cannot guarantee transactional consistency. Full data restore has not been tested.** Do not overwrite a different schema or unpack the archive directly into /data.

## Why avoid these shortcuts

| Action | Risk or limitation |
| --- | --- |
| Override `sDeviceLevel` globally, rewrite properties or suppress every Low check | Calls outside the intended route change as well. Computility 6, Folme 2 and raw 1 coexisted on the phone. |
| Skip cancellation, force `ENABLE_MUTI_WINDOWELEMENT` or stress A → B → C | 11727 lacks the handoff group. 11770 still needs callbacks, bitmaps, surfaces and old elements to be managed correctly. An earlier test left the owner unable to exit an app. The pair log lacks a complete handoff. |
| Re-sign Home, overwrite product or transplant 14T SystemUI and services.jar | Signature continuity, package updates and client/service contracts are at risk. The two 208 builds have different ROM IDs and framework branches. |
| Clear Home, uninstall the Home package for user 0 or omit the package from system update removal | Risks include losing layout, removing Home for a user, or stripping updates from every system app. |
| Enable errexit inside interactive SSH, source scripts or rely on a 25-second timer | A failed command ended an earlier session. A controller-side timer cannot recover a lost process or connection. |

References include [Vector CLI](https://github.com/JingMatrix/Vector/blob/7afa2b83a37c53403fb06b95045e5875344dd52c/daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt), [scope handler](https://github.com/JingMatrix/Vector/blob/7afa2b83a37c53403fb06b95045e5875344dd52c/daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/CliHandler.kt) and [AOSP Package Manager](https://android.googlesource.com/platform/frameworks/base.git/+/3b88497957c0c6c8645d35bdf55099d0bb98b4ec/services/core/java/com/android/server/pm/PackageManagerShellCommand.java). The controller expects Vector's observed table format.

### Manual LSPosed without Vector CLI

Use only on the matching Launcher confirmed by `check`. Skip Vector commands and controller actions that require Vector. Run **one** installation line for the profile you just built. Check its digest first. This path does not change the Launcher.

```bash
(cd out && sha256sum -c kitchen-11727-fly.apk.sha256 && adb install -r kitchen-11727-fly.apk)
```

```bash
(cd out && sha256sum -c kitchen-11727-native.apk.sha256 && adb install -r kitchen-11727-native.apk)
```

```bash
(cd out && sha256sum -c kitchen-11770-icon.apk.sha256 && adb install -r kitchen-11770-icon.apk)
```

```bash
(cd out && sha256sum -c kitchen-11770-pace.apk.sha256 && adb install -r kitchen-11770-pace.apk)
```

In LSPosed enable `dev.xk.tapaskitchen` only for `com.miui.home` user 0. Leave Android Framework and SystemUI outside scope. Stop if Home is still missing after checking the system-app filter. Restart Home with the block in section 1, verify a new PID and matching READY. Disable in LSPosed, restart Home and only then uninstall Kitchen. This route is untested on hardware.

```bash
(
  pid=$(adb shell pidof com.miui.home | tr -d '\r')
  [[ "$pid" =~ ^[0-9]+$ ]] || exit 1
  adb logcat -d -b main --pid="$pid" -v threadtime TapasKitchen:I '*:S'
)
```
