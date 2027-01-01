# XK MIUI Menu Trial · 0.1.0

[Build, deploy and recover](../../ui/ui%20power%20menu/get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.md) · [Tự build, cài thử và hoàn tác](../../ui/ui%20power%20menu/get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.vi.md) · [Evidence](../../data/power-menu/README.md)

> [!WARNING]
> **No physical-device tests.** Android 11 changes the `system_server` call path. Failures can cause boot loops. The controller is off by default.
>
> **Chưa thử trên điện thoại thật.** Nhánh Android 11 can thiệp `system_server` và có nguy cơ gây bootloop. Bộ điều khiển mặc định tắt.

### Local build only · Chỉ build trên PC

Run from this directory on Linux x86-64 with Java 21, keytool, curl, Python 3, Bash, zip, unzip and sha256sum. Read the scripts before executing. The fetch step retrieves pinned tools from their upstream hosts. The build produces a fresh test signature and stores local outputs in `out/`. Rebuilding with another key requires uninstalling the previous APK.

```bash
bash fetch-tools.sh
python3 tests/control_test.py
python3 tests/java_test.py
bash build.sh
(cd out && sha256sum -c SHA256SUMS)
```

| Part | Purpose |
| --- | --- |
| [Entry](app/src/Entry.java) and [profiles](app/src/Profiles.java) | Load only for the selected process, ROM, SDK and mode. |
| [Policy](app/src/Policy.java) | Android 11 direct and provider-based requests. |
| [Loader](app/src/Loader.java) | Android 12 and 13 scoped loader experiment. First eligible getter read is an assumption to test on ART. |
| [Controller](module/control.sh), [profiles](module/profiles.txt) and [boot script](module/post-fs-data.sh) | Inspect installed artifacts, arm one boot and expose a single configuration file. |
| [Controller test](tests/control_test.py) | Uses temporary paths and mocked `pm` and `getprop`. Default run uses fixtures for 11 profiles including negative cases. |
| [JVM harness](tests/java_test.py) | Simulates callbacks for four routes in observe and trial modes. Uses stubs for Android and Xposed and calls the handler code directly. |

The 48 JVM scenarios cover selected callback conditions. They do not exercise LSPosed injection, the real Android lifecycle, input handling, the actual timeout, SELinux, mount namespaces or display. Only the two local build outputs described in the guide are intended for installation. Neither the source directory nor the GitHub source ZIP is a flashable module.

Kho chỉ chứa mã nguồn và dữ liệu dẫn xuất. Đọc hướng dẫn tiếng Việt trước khi thử. Kiểm thử trên máy phát triển không chứng minh máy thật sẽ khởi động thành công hoặc hiển thị đúng menu.
