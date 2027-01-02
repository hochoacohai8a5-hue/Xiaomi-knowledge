# Animation Viewpoint khi mở khóa về ứng dụng

[Animation History](README.md) · [English and DEX locations](animation-viewpoint.md) · [Danh sách 95 ROM](../../data/animation-history/viewpoint/roms.tsv)

[Thử bản mod trên tapas Global 208](../../xiaomi%20modified/animation/animation%20viewpoint/README.vi.md)

**Redmi Note 11S từng phóng ứng dụng từ 95% lên 100% như Redmi Note 11. Đến giữa vòng đời, Xiaomi đảo chiều chuyển động trên nhánh `fleur`.** Ứng dụng bắt đầu ở mức **109,99755859375%** rồi thu về 100% trong 300 ms, lấy tâm cửa sổ làm mốc.

Trong Xiaomi Knowledge, *Animation Viewpoint* là chuyển động của cửa sổ ứng dụng khi mở khóa trở lại ứng dụng đang chạy toàn màn hình. Khi kiểm tra, hãy giữ nguyên ứng dụng ở phía trước, khóa máy rồi mở khóa. Về Home, mở ứng dụng từ icon, xem hiệu ứng vân tay và xem hình nền là những phép thử riêng.

## Một biến thể chỉ thấy trên fleur trong mẫu

Trong 95 ROM gốc thuộc 10 tên mã, **22 ROM chứa cùng một tệp `lock_screen_behind_enter_subtle.xml` thu từ 109,99755859375% về 100%. Cả 22 đều thuộc `fleur`**, nhánh firmware dùng chung cho Redmi Note 11S và POCO M4 Pro 4G. Kết luận này giới hạn ở các tên mã đã kiểm tra. Chưa có căn cứ khẳng định chỉ một mẫu máy bán lẻ duy nhất trong lịch sử Xiaomi từng dùng hiệu ứng này.

[Đối chiếu từng ROM](../../data/animation-history/viewpoint/resources.tsv) cho thấy 46 bản chứa biến thể phóng từ khoảng 95%, 23 bản trượt lên kèm hiện dần và 4 bản MIUI 9–10 chưa có tệp `_subtle`. Đây là số lượng tài nguyên trong firmware. Phải kiểm tra thêm đường chạy để biết cửa sổ được xử lý thế nào.

| Mốc build UTC | ROM | Dữ liệu của `_subtle` |
| --- | --- | --- |
| 19/01/2022 | `V13.0.4.0.RKEMIXM` · Android 11 | Trượt lên khoảng 5% chiều cao khung cha và hiện dần. Trễ 80 ms, chạy 233 ms. |
| 12/07/2022 | `V13.0.5.0.SKEMIXM` · Android 12 | Phóng từ khoảng 95% lên 100%. |
| 25/05/2023 | `V14.0.3.0.TKEMIXM` · Android 13 | Quay lại trượt lên và hiện dần. |
| **02/06/2023** | `V14.0.1.0.TKETRXM` · Thổ Nhĩ Kỳ | Bản thu nhỏ sớm nhất trong mẫu. |
| 05/07/2023 | `V14.0.4.0.TKEEUXM` · EEA | Thu nhỏ. Bản 14.0.3 ngày 22/05 còn trượt. |
| **12/07/2023** | `V14.0.4.0.TKEMIXM` · Global | Bản Global đầu tiên đã kiểm tra có hiệu ứng thu nhỏ. |
| 19/02 đến 06/12/2024 | `OS1.0.1.0.TKEMIXM` đến `OS1.0.9.0.TKEMIXM` | Cả tám bản HyperOS 1 Global trong mẫu giữ nguyên tệp nhị phân. |

[Bảy khu vực](animation-viewpoint.md#where-the-change-first-appears) cùng có biến thể này. Các bản Global 14.0.4, 14.0.5, 14.0.6 và tám bản HyperOS 1 dùng chung SHA-256 của XML. Khoảng 18 tháng giữa hai mốc đầu và cuối cho thấy hiệu ứng tồn tại qua nhiều đợt phát hành. Chưa xác định Xiaomi bắt đầu viết mã khi nào hoặc vì sao họ chọn hướng này.

## Xác định nơi đảo chiều

Trên `fleur` Global, từ MIUI 14.0.3 sang 14.0.4, **chỉ một trong chín XML khóa màn hình được kiểm tra thay đổi**. Hai hàm chọn animation trong `TransitionAnimation` giữ nguyên chuỗi lệnh sau khi phân giải tham chiếu DEX. Cùng ID `0x010a006f` nay nạp phép thu nhỏ thay cho phép trượt.

Khi so hai thiết bị trên HyperOS 1 Android 13, sự khác biệt nằm ngay ở tỷ lệ xuất phát.

| Thuộc tính | Redmi Note 11S · `fleur` | Redmi Note 11 · `spes` |
| --- | --- | --- |
| ROM | `OS1.0.9.0.TKEMIXM` | `OS1.0.8.0.TGCMIXM` |
| Tỷ lệ X và Y ban đầu | 109,99755859375% | 95,00000476837158203125% |
| Đích, tâm và thời lượng | 100%, tâm 50% / 50%, 300 ms | 100%, tâm 50% / 50%, 300 ms |
| Hướng | Thu nhỏ về tâm | Phóng lớn từ tâm |

Cả hai ROM [khai báo](../../data/animation-history/viewpoint/properties.tsv) `persist.wm.enable_remote_keyguard_animation=0`. Trên đường xử lý cục bộ, SystemUI gửi cờ 8 khi trở về ứng dụng, cờ 2 khi về Launcher. `KeyguardController.convertTransitFlags` giữ bit 8 và thêm cờ nền `0x100`. Đầu vào 8 cho đầu ra `0x108`. Bit 2 bỏ qua animation cửa sổ, bit 1 ưu tiên hiệu ứng vào bảng thông báo, còn bit 8 chọn `_subtle` khi đi tới nhánh đó.

[18 phương thức SystemUI](../../data/animation-history/viewpoint/methods.tsv) được so sánh có cùng hash của bản liệt kê lệnh đã phân giải. Hai DEX chứa chúng vẫn có hash khác nhau. Trong `framework.jar`, cả hai máy cùng chọn `_subtle`, nhưng `spes` còn gọi `setHasRoundedCorners(true)` tại `+0020` sau khi nạp animation. Lệnh này liên quan đến góc bo. Hai hệ số scale trong XML quyết định hướng chuyển động.

## Vì sao phải giữ số 109,99755859375%

| Trường | Từ dữ liệu AXML | Ý nghĩa |
| --- | --- | --- |
| `fleur` · `fromXScale` và `fromYScale` | `0x008ccc20` | 109,99755859375% kích thước cửa sổ |
| Mi 8 · `fromYDelta` | `0x008ccc21` | 109,99755859375% **chiều cao khung cha** theo phương dọc |
| Mi 9 · `fromXScale` và `fromYScale` | `0x00999920` | 119,9981689453125% kích thước cửa sổ |

Với `0x008ccc20`, phần trị là 36044, mẫu số là 32768. Phép tính `36044 × 100 / 32768` cho giá trị chính xác trong [bảng dữ liệu AXML](../../data/animation-history/viewpoint/values.tsv). Androguard 4.1.3 in ra `109.997568%` vì dùng hệ số gần đúng. Cách ghi 110% đã làm tròn. Không thể suy ngược chính xác chuỗi mà lập trình viên gõ trong XML nguồn.

Mi 9 và `fleur` cùng thu nhỏ nhưng mức đầu lệch **10,0006103515625 điểm phần trăm**. Biên độ trên `fleur` bằng khoảng một nửa, thời lượng ngắn hơn 100 ms. Mi 9 dùng `_scale.xml`. Tệp đó vẫn tồn tại song song với `_subtle.xml` trên cả 91 ROM đời sau, kể cả `spes`. Chưa có bằng chứng `fleur` kế thừa mã của Mi 9.

## Các mốc lịch sử cần tách riêng

- **MIUI 9 và 10.** Mi 6 và Mi 8 chưa có `_scale` hay `_subtle`. Trên Mi 9 ngày 09/03/2019, mở khóa nhanh bằng vân tay dưới màn hình ngoài Doze đi qua mode 2. Android 9 loại bit 8, trả về 0, cho phép nhánh cửa sổ vào nạp `_scale` trong 400 ms. Mode 1 khi Doze gửi 2. Redmi Note 8 Pro có cùng XML nhưng đường thông thường gửi 2 nên không chạy phép thu này.
- **MIUI 12.5 và 13.** `rosemary` đã trượt kèm hiện dần ngày 06/04/2021, rồi có mẫu phóng từ 95% ngày 09/05/2022. Riêng ngày 21/06/2022, hai bản `spes` Global MIUI 13 vẫn khác nhau. Android 11 trượt, Android 12 phóng lớn. Sang Android 13, `rosemary` quay về trượt, `spes` giữ hướng phóng lớn và `fleur` đổi chiều.
- **HyperOS 1 Android 14.** Cả sáu mẫu trên `redwood`, `tapas` và `degas` vẫn có XML 95%. Tuy nhiên `onAnimationStart` báo hoàn tất tại `+0005` trước khi gọi `startKeyguardExitAnimation` tại `+0013`. Kết quả phù hợp với quan sát mất Viewpoint. Chưa kiểm tra mọi SKU Xiaomi.
- **HyperOS 2 Android 14 và 15.** Trên `redwood` cùng Android 14, XML giữ nguyên nhưng nhánh báo hoàn tất sớm nay kiểm tra Launcher. Khi đủ điều kiện, `doUnLockAppAnima` dùng Folme điều khiển scale khoảng 95% → 100% và alpha trên bề mặt ứng dụng. Không lấy 300 ms của XML làm thời lượng Folme.
- **HyperOS 3 và 4 trên Xiaomi 14T.** Nhánh đã đọc bắt đầu gần 95% khi `mBiometricUnlockInScreenOff` đúng và `mBiometricFullAodUnlockInScreenOff` sai. Các trường hợp còn lại trên nhánh đó bắt đầu gần 97%. Đích vẫn là 100%.

## Kiểm tra lại

Từ thư mục gốc của repo, lệnh đầu kiểm tra bảng dữ liệu hoàn toàn ngoại tuyến. Lệnh thứ hai so sánh các XML trong APK gốc và giải mã giá trị nhị phân với Androguard 4.1.3.

```sh
python3 tools/viewpoint.py
python3 tools/viewpoint.py /path/to/framework-res.apk --build OS1.0.9.0.TKEMIXM --decode
```

Khi thử trên máy, ghi riêng phiên bản ROM, cách mở khóa, trạng thái màn hình, AOD, overlay và giá trị thực của `adb shell getprop persist.wm.enable_remote_keyguard_animation`. Chọn hai điểm cố định trong ứng dụng. Khoảng cách tăng khi phóng lớn, giảm khi thu nhỏ và giữ nguyên khi chỉ dịch chuyển. Dùng Home làm đối chứng. [Bộ dữ liệu](../../data/animation-history/viewpoint/README.md) ghi kết quả phân tích tĩnh, chưa đo từng khung hình trên máy.
