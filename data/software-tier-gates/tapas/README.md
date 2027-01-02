# Redmi Note 12 4G • Evidence from 2 January 2027

[English analysis](../../../docs/software-tier-gates/tapas.md) · [Phân tích tiếng Việt](../../../docs/software-tier-gates/tapas.vi.md) · [Sources](../../../docs/sources.md#redmi-note-12-4g) · [Data index](../../README.md)

**One device, two Launcher installations.** Only the owner’s 4/128 GB `tapas` ran these trials. Global Android 15 build `OS2.0.208.0.VMTMIXM` stayed installed throughout. MiuiHome 11727 was bundled. The 11770 update came from `degas`. The firmware comparison includes four other OTA records. All timestamps below are device wall time as displayed. There is no mapping from recording playback time to these clocks.

**Một máy, hai bản Launcher.** Phiên 11727 và 11770 đều chạy trên Redmi với nền ROM 208 và HyperUnlocked. Các mẫu khác chỉ để đối chiếu mã. Mốc trong video riêng không đồng bộ với đồng hồ logcat. Kho chỉ lưu dữ liệu đã chọn và kiểm tra riêng tư. Không có bản sao lưu, ảnh riêng, APK hoặc khóa ký.

## Read the trace • Đọc log

| File | Evidence / Dữ liệu |
| --- | --- |
| [inputs.tsv](inputs.tsv) | Owner's pre-hook readings after HyperUnlocked. `null` is literal settings output. Các mức RAM, Folme và Computility được ghi trước khi bật Tapas Motion. |
| [console.txt](console.txt) | Selected scope, mode, backup and attempted restore output. Comments mark omissions. Gỡ thông tin kết nối và đường dẫn cá nhân. Thông báo cài thành công chưa xác nhận profile sau cùng. |
| [trace.tsv](trace.tsv) | 112 selected lines, separated by stage and PID. `trace` is a Vietnamese filter summary. Other lines retain message text without priority, TID or repeated headers. Dấu gạch ngang nghĩa là thiếu PID. Tên giai đoạn mô tả thao tác, không thay cho READY. |
| [parallel.tsv](parallel.tsv) | All nine 11727 lab trials. `both_ms` and `inactive_ms` are elapsed values emitted by the module. The first simultaneous sample gives no frame count. Hai cột thời gian tính từ đầu lượt thử, không đo số khung hình. |
| [events.tsv](events.tsv) | All 18 close pairs with spring telemetry in the supplied 11770 pace/pair excerpts. Each group starts with one ICON_OPEN. Later rows may reverse the same spring. 12 lần vuốt nhanh chỉ thuộc hai chuỗi. Các lượt icon 12:03 thiếu PACE, không gộp vào 18 lượt. |

A, B and C label distinct app launches. The lab mode named `native` still changes Fly and Fast eligibility. `parallel` was a temporary experiment on 11727. `multi` and `pair` were different configurations on 11770. `pair` does not refer to Xiaomi’s split-screen app pair. The 11727 package was `dev.xk.tapasmotion`. The donor tests used `dev.xk.tapasmotion.donor`. The owner confirmed the initial Vector scope via the CLI at `/data/adb/modules/zygisk_vector/cli`. An enabled module with an empty scope had no Home target.

`log_delta_ms` measures `open_from_home` to `icon_close_nav`. The `close_to_home` setup follows. `spring_id_*` is an object identity hash, local to a process. `target` means a non-null return, not a verified frame. The 18 closing setups all reported one bypass, eight response calls and no setup error. `estimated_target_y_at_magic_1` uses the first unscaled response in the full branch. Speed 1 was logged for pair and assumed for pace. Do not use the inverse for other branches.

Ví dụ với lần đầu ở pace, 12:21:40.263 trừ 12:21:38.968 bằng 1.295 ms. Từ `0.46666667` suy ra Y xấp xỉ 800 px trên màn hình cao 2400 px. Lần cuối ở dock đổi ID sau 1.653 ms nhưng vẫn trả về đích. Không đặt ngưỡng thời gian từ tập mẫu này.

## Read the binaries • Đối chiếu mã

| File | Scope / Phạm vi |
| --- | --- |
| [roms.json](roms.json) | Six Global Xiaomi OTA URLs, SDK, dates, package versions, exact APK and DEX SHA-256, selected declarations and product properties. `XIG07\|degas` is preserved from metadata. Có sáu bản ROM nhưng chỉ năm mã băm APK khác nhau. |
| [ota-ranges.tsv](ota-ranges.tsv) | Payload operations retained for the initial six-ROM audit. `start_in_zip` and `length` are bytes. Operation digests were checked against the manifest. Đây là các phần trích xuất ban đầu, không phải danh sách đầy đủ cho lượt đọc JAR và SystemUI bổ sung hoặc xác minh chữ ký ZIP. |
| [comparison.tsv](comparison.tsv) | 27 selected method labels across six packages. A dash marks an absent method in this comparison. |
| [handoff.tsv](handoff.tsv) · [geometry.tsv](geometry.tsv) | 116 selected handoff-related references across six ROMs plus ten geometry call sites per 208 APK. `dex_offset_u16` is hexadecimal in 16-bit units from the first method instruction. Mỗi dòng gắn với bản ROM, hàm gọi, mã lệnh và đích. |
| [files.tsv](files.tsv) | 11 files per 208 build. Extraction names join partition and path with underscores. Includes four property files, device XML, MiuiHome, MiuiSystemUI and four framework/service JARs per side. |
| [methods.tsv](methods.tsv) | 69 MiuiHome signatures plus 31 system signatures across the two 208 builds. The side labels identify ROM samples even for system code. Hai phía được đặt tên theo phiên bản Launcher đóng gói. |

The decoded hashes use SHA-256 of UTF-8 instruction text joined by LF, including offsets, registers and symbolic operands from the Androguard 4.1.4-based reader. Decoding stops at data payloads. These indexes identify differences worth reading. Equal text does not establish identical switch data, callees, configuration or live behavior. Generated accessor names can change a digest without changing the result. The optional independent checker below verifies original APK/DEX bytes, selected members and actual references at the recorded offsets. It does not regenerate decoded text.

Các mã băm lệnh chỉ so phần đã giải mã. Không dùng để khẳng định hai ROM vận hành giống nhau. Các bảng khác nhau có phạm vi giao nhau, không cộng số hàm hoặc số thiết bị qua các bảng.

## Reproduce • Kiểm chứng

From the repository root with Python 3.11+ and no third-party dependencies. Hai lệnh đầu chỉ đọc bảng và chạy kiểm thử cục bộ.

```sh
python3 tools/verify_tapas.py
python3 -m unittest discover -s tests -p 'test_tapas.py'
```

Optional, with locally obtained, unmodified MiuiHome APKs. The input must match a known digest before DEX parsing. Both 11727 records are checked for a matching file. Tùy chọn này không tải hay cài đặt phần mềm.

```sh
python3 tools/check_tapas_apks.py /path/to/11727.apk /path/to/11770.apk
```

### Read-only observation • Quan sát không thay đổi máy

Use Bash from the repository root with one connected ADB device. Run as a separate script. Use only a stable single-window configuration. No profile switching, root, reinstallation, settings writes, clearing logcat or force-stop is required. The filter accepts threadtime logcat, **not** the published TSV. TapasMotion-specific fields exist only when compatible instrumentation is active. Missing messages cannot be interpreted as a failed gate.

```bash
bash tools/tapas-target-read.sh history
bash tools/tapas-target-read.sh live
```

Dòng đầu lọc bộ đệm theo PID hiện tại. Dòng sau theo dõi tới khi bấm Ctrl+C. Có thể dùng `history PID` cho một tiến trình cũ còn log, kiểm tra thời gian vì PID có thể được dùng lại. Dùng `offline < local-threadtime.txt` cho log riêng có sẵn. Script có thể in tên gói và activity. Xem lại và lược bỏ dữ liệu cá nhân trước khi chia sẻ. Bộ lọc đã được thử với ADB mô phỏng, chưa được xác nhận trên điện thoại.

**Do not reproduce the three-app stall.** The separate [Kitchen guide](../../../tools/tapas-kitchen/README.md) · [hướng dẫn triển khai](../../../tools/tapas-kitchen/README.vi.md) excludes all overlap experiments. The filter also accepts the new TapasKitchen tag. Tắt thử nghiệm song song trước khi đo lại. Không chủ động làm sập SystemUI. Khi dùng SSH, chạy script bằng Bash riêng để lỗi lệnh con không làm mất phiên shell.
