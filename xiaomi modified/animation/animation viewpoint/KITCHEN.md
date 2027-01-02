# Build and verify XK Viewpoint in your own kitchen

[Tiếng Việt](KITCHEN.vi.md) · [Install, test and recover](README.md) · [Stock file evidence](../../../data/software-tier-gates/tapas/files.tsv)

Your kitchen is a Linux working directory. The build produces a locally signed Vector APK and an ADB controller. It does not need a phone or a rebuilt ROM.

## 1. Get the source

On Ubuntu x86_64 with JDK 21, install the full JDK for the Java compiler tests. Stay in the project directory until a command changes it.

~~~bash
sudo apt-get install git openjdk-21-jdk-headless python3 curl unzip openssl adb
git clone --branch xk-viewpoint-tapas208-v0.2.0 --single-branch https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge.git
cd 'Xiaomi-knowledge/xiaomi modified/animation/animation viewpoint'
java -version
git rev-parse HEAD
~~~

Record the commit. Read [build-local.sh](build-local.sh), [tool downloads](source/buildtools/download.sh) and [the ADB controller](vp.sh) before running them. The [tool hashes](source/buildtools/SHA256SUMS) pin Android API 35, Xposed 82, ECJ, D8, AAPT2 and apksig. Investigate any mismatch before changing the pins.

This checks out the [xk-viewpoint-tapas208-v0.2.0](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/tag/xk-viewpoint-tapas208-v0.2.0) release. Create a working branch before saving local edits.

~~~bash
git switch -c my-viewpoint
~~~

## 2. Build and sign

~~~bash
bash build-local.sh
(cd out/local && sha256sum -c SHA256SUMS)
~~~

1. JVM tests exercise scale mapping and per-listener snapshots.
2. [build.sh](source/build.sh) compiles Java with ECJ, converts classes to DEX with D8, packages resources with AAPT2, signs the APK and checks its signature for API 35. Xposed stays on the compile classpath.
3. A temporary kit runs against mock ADB. Check for PASS and three OK lines. The final `out/local/` contains the APK, `vp.sh`, `read-stock.py` and a new `SHA256SUMS` for your build.
4. Back up `source/out/private/viewpoint.p12` and its password privately. With no TAPAS_PASS supplied, the generated password is in `source/out/private/local.pass`. Keep that directory out of Git. Reuse the same key for future local updates.

The public and locally signed 0.2.0 APKs share a package. Android rejects an in-place update signed by a different key. To switch signing identities, record your settings, run `bash vp.sh off` from the active kit, verify disabled and reboot. Remove `dev.xk.viewpoint.tapas` only if you accept losing the panel preferences. Then install your chosen build. Version 0.1.0 has a separate package and follows the regular upgrade route.

### Independent comparison

Download the public [APK](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.apk) and [ZIP](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.zip) into one folder. This command checks their published hashes, compares the embedded APK and source files, and compares each uncompressed entry of both APKs. Different keys change the whole-file digest. Payload comparison alone does not establish signer identity.

~~~bash
python3 verify-release.py "$HOME/Downloads" --local-apk out/local/XKViewpoint-tapas208-v0.2.0.apk
~~~

## 3. Read the target before installation

Use tapas Global `OS2.0.208.0.VMTMIXM`, API 35, user 0 with working ADB, root and Vector. Select the right device first. These checks are read-only.

~~~bash
bash out/local/vp.sh check
bash out/local/vp.sh rom
~~~

The 2 January 2027 reference has `com.android.systemui` version `20240808.0`, code `202408080`. The [Global OTA](https://bn.d.miui.com/OS2.0.208.0.VMTMIXM/tapas_global-ota_full-OS2.0.208.0.VMTMIXM-user-15.0-fdaacf20e4.zip) contains a 60,417,845-byte `MiuiSystemUI.apk` with SHA-256 `7c5f1c8fc3ccff61e21b2845b7950d3e7f581cc869ec73528bd3337743a44437`. Expect `0.949999988079 + 0.0500000119209 × p`.

For tests with your own copy, use the ignored input folder after a successful check. Supply an absolute file path to the JVM tests.

~~~bash
mkdir -p input
adb pull "$(adb shell pm path --user 0 com.android.systemui | tr -d '\r' | sed -n '1s/^package://p')" input/MiuiSystemUI.apk
python3 read-stock.py input/MiuiSystemUI.apk &&
bash source/tests/run.sh "$PWD/input/MiuiSystemUI.apk" &&
python3 source/tests/bridge.py "$PWD/input/MiuiSystemUI.apk"
~~~

The bridge test simulates Android objects, panel requests, malformed values and denied writes. It cannot establish ART behavior, actual broadcast delivery or displayed frames.

## 4. Load the module

After preflight, run `bash out/local/vp.sh upgrade`. Wait for `Scope OK`, save your work and run `adb reboot` once. After ADB reconnects, try Stock first.

~~~bash
cd out/local
bash vp.sh status
bash vp.sh stock
~~~

Lock and unlock into Settings. Change live with `bash vp.sh custom 125 50 35 1.5`. Compare PIDs, command tokens, BEGIN and SCALE as described in the [test procedure](README.md). Version 0.2.0 uses key `xk_viewpoint_tapas208_v2` and log tag `XKViewpoint2`. The panel sends requests to SystemUI, whose receiver requires the module's signature-level permission. You can also use the CLI independently.

## Vector CLI

Use this instead of upgrade for manual control from `out/local` or the extracted kit. Verify the digest first. Skip disable if you never installed 0.1.0. Skip scope add if the exact entry already exists.

~~~bash
sha256sum -c SHA256SUMS && bash vp.sh check && adb install -r --user 0 XKViewpoint-tapas208-v0.2.0.apk
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.viewpoint'"
adb shell "su -M -c 'settings --user 0 put secure xk_viewpoint_tapas208_v2 stock'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules enable dev.xk.viewpoint.tapas'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope add dev.xk.viewpoint.tapas com.android.systemui/0'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope ls dev.xk.viewpoint.tapas'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'" | grep dev.xk.viewpoint
~~~

With just the signed APK, compare its digest to [RELEASE.sha256](RELEASE.sha256), manually match the device and SystemUI from step 3, then use the `adb install` part of the first line. Stop at a failed command. Verify only the new module is enabled for SystemUI user 0 before rebooting. After injection, `adb shell "su -M -c 'settings --user 0 put secure xk_viewpoint_tapas208_v2 custom:115:50:35:1.25'"` writes directly without waiting for ACK.

## 5. Make a change and understand its limits

| File relative to the project | Change and rationale |
| --- | --- |
| [Profile.java](source/src/dev/xk/viewpoint/Profile.java) | To try a curve, edit the power branch of remap. Keep the endpoint at 1. With 125% start and half the progress remaining, power 1 yields 112.5%, power 2 yields 106.25%. Add a midpoint test before rebuilding. |
| [Panel.java](source/src/dev/xk/viewpoint/Panel.java) and [vp.sh](vp.sh) | Keep slider ranges, steps and input checks consistent with Profile or the other interfaces may reject your values. |
| [Stock.java](source/src/dev/xk/viewpoint/Stock.java) and [read-stock.py](read-stock.py) | Read constants on a worker after checking the digest. The first visible frame may already be partway through the motion, biasing a start estimate. |
| [Tapas208.java](source/src/dev/xk/viewpoint/Tapas208.java) and [ViewpointMatrix.java](source/src/dev/xk/viewpoint/ViewpointMatrix.java) | Only replace a fresh identity Matrix for this listener. A global Matrix or SurfaceControl hook would affect unrelated surfaces and transitions. |
| [ProfileObserver.java](source/src/dev/xk/viewpoint/ProfileObserver.java) | Read Settings on change and snapshot the selection at construction. Per-frame reads add work and changing the transform halfway through a gesture can cause a jump. |

**Porting to another ROM.** On this build `classes2.dex` contains `KeyguardViewMediator$$ExternalSyntheticLambda18.run` at `0x16f658`. It allocates the Matrix at `+0xd9` and calls the nine-argument constructor of `KeyguardUnlockAnimationController$doUnLockAppAnima$animConfig$1` at `+0x13d`. In `onUpdate` at `0x16dd94`, instructions `+0x27…+0x2e` calculate scale. `+0x43` calls setScale, `+0x68` sets the matrix, and `+0x82` applies it. Absolute offsets locate code_item in bytes. Relative offsets count 16-bit code units from the first instruction.

Changing just the digest or reusing offsets can bind to unrelated code. Extract your own APK. Re-establish the active path, constructor signature, operands, pivot, apply point, cancellation and surface cleanup. Write a separate adapter with rejection tests. Editing framework XML alone may miss this remote path. Adding Launcher or system_server to scope will not fix a wrong listener. Leave authentication, finish callbacks and window protection intact. Use [recovery](README.md) if the test fails instead of repeatedly killing SystemUI.
