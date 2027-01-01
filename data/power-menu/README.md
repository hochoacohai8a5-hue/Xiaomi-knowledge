# MIUI power menu evidence · Dữ liệu menu nguồn

[Project](../../README.md) · [History](../../ui/ui%20power%20menu/ui%20history/README.md) · [Lịch sử](../../ui/ui%20power%20menu/ui%20history/README.vi.md) · [Sources](../../docs/sources.md#power-menu)

**Snapshot · 1 January 2027.** Two UTF-8 tab-separated tables join on the complete `rom` value. Treat version strings and digests as text. All 26 rows are Global MIXM recovery builds on six codenames. The November 2020 beta appears in the history only.

| Table | Fields and interpretation |
| --- | --- |
| [roms.tsv](roms.tsv) | Retail name, codename, release, Android SDK, UTC build date from OTA `post-timestamp`, shipped property, package versions, artifact SHA-256 values, partitions, theme location, host list resource, OTA fingerprint and public recovery URL. The four `OS1.` archives record `V816.` in their OTA fingerprints. Both forms and any multi-valued fingerprint are preserved. The OTA links lead to multi-gigabyte archives. |
| [routes.tsv](routes.tsv) | One decision site per build. `international_flag` is the read in the deciding method. `class_read` identifies the class-name comparison input. `legacy_call_or_reject` is the direct legacy call, international branch or null return, depending on the route. `package_read` is the next package lookup in the host. Values use hexadecimal DEX code units (16 bits) relative to that method. Blank cells mean unrecorded or inapplicable. |

### Reading the results

- `direct11` and `policy11` decide in `services.jar`. The latter reads `miui.os.Build` from `miuisystemsdk@boot.jar`. `loader12` and `loader13` decide in `MiuiSystemUI.apk` and read `miuix.os.Build`. `plugin` denotes a host without this rejection in the inspected loader. UI predictions assume normal component state, permissions and version compatibility.
- The displayed `default_or_legacy` is the legacy path in Android 11 or the SystemUI default on later builds. A separately created coordinator on `mojito` can take a different timeout path.
- `host_sha256` and `plugin_sha256` cover the entire preinstalled APKs. `powermenu_sha256` covers the theme ZIP and `manifest_xml_sha256` covers the uncompressed XML. `services_sha256` is recorded for 12 builds and `miuisystemsdk_sha256` for two. The Android 14 product property was not recorded, so the field stays empty.
- The audit combined stored ROM parts and byte ranges from Xiaomi's CDN. Selected OTA operation data was checked against the corresponding payload SHA-256, then files were read from ext4 or EROFS. This does not authenticate a complete recovery ZIP or establish the behavior of an updated phone.

### Reproduce the comparison

From the repository root run `python3 tools/verify.py`. It checks the tables, key transitions, full paired hashes, trial profiles and the data manifest without downloading firmware. To inspect a specific build independently, match the recovery metadata against the fingerprint, extract the listed partitions locally and compare the file hashes. Inspect the DEX in the recorded method, the component declared for `com.android.systemui.action.PLUGIN_GLOBAL_ACTIONS`, and the contents of `powermenu` including `strings/strings_fr_FR.xml`. Keep proprietary files local.

### Cách đọc bảng

Dùng toàn bộ mã `rom` để nối hai bảng. Cột `build_utc` là ngày build, còn `predicted_ui` là dự đoán từ mã gốc. `grid` là bốn nút, `slider` là thanh trượt. Ô trống nghĩa là chưa ghi nhận hoặc không áp dụng. Địa chỉ tính theo đơn vị DEX 16 bit từ đầu phương thức. Lệnh `python3 tools/verify.py` kiểm tra tính nhất quán của dữ liệu và cấu hình module. Lệnh này không chạy ROM hay kiểm thử trên điện thoại.

[Experimental source and test limits](../../tools/power-menu/README.md) · [Hướng dẫn thử và gỡ](../../ui/ui%20power%20menu/get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.vi.md)
