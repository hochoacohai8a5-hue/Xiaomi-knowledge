# Animation Viewpoint · XK Viewpoint 0.2.0

[Bản phát hành trên GitHub](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/tag/xk-viewpoint-tapas208-v0.2.0) · Chọn tệp ZIP có tên XKViewpoint để cài ngay. Hai gói Source code do GitHub tạo cần tự build.

[Xiaomi Modified](../../README.vi.md) · [English](README.md) · [Tự build tại kitchen](KITCHEN.vi.md) · [Lịch sử Viewpoint](../../../docs/animation-history/animation-viewpoint.vi.md)

**Đổi hướng zoom khi mở khóa về ứng dụng đang dùng.** Đang ở Cài đặt, bạn tắt màn hình rồi mở khóa lại. Với Stock, cửa sổ lớn dần từ 95%. Với Mi 9, cửa sổ thu từ gần 120% về kích thước thật. Bạn có thể đổi profile cho lượt tiếp theo mà không restart SystemUI.

**Bản thử nghiệm ngày 02/01/2027.** Chủ máy đã xác nhận Stock, Fleur và Mi 9 chạy đúng trên 0.1.0. Bản 0.2.0 thêm bộ đọc DEX, giao diện và Custom. Các phần mới đã qua kiểm tra ngoại tuyến và còn cần kiểm tra trên máy thật.

| Chọn cách dùng | Tải hoặc mở |
| --- | --- |
| Cài ngay, có kiểm tra máy và lệnh khôi phục | **[ZIP đầy đủ](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.zip)** |
| Đã quen Vector, muốn đặt scope thủ công | [APK ký sẵn](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.apk) · [Lệnh thủ công](KITCHEN.vi.md#vector-cli) |
| Xem hoặc tự chỉnh mã | [Kitchen](KITCHEN.vi.md) · [Java](source/src/dev/xk/viewpoint) · [Kiểm tra SHA-256](RELEASE.sha256) · [Thư mục phát hành](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/tree/7ae88f04d99f444b440fa8495e9f9beada2e2d0a/releases/xk-viewpoint-tapas208-v0.2.0) |

## 1. Xác nhận máy

Chỉ dùng trên **Redmi Note 12 4G, `tapas` Global `OS2.0.208.0.VMTMIXM`, Android 15 API 35, user 0**. Cần root, Vector và máy tính Linux có Bash, ADB, unzip và sha256sum. Dùng USB đã cấp quyền và thử root trước để còn tắt module khi giao diện gặp lỗi. Nếu có nhiều máy, chọn đúng `ANDROID_SERIAL`. Không có điều kiện RAM.

~~~bash
adb devices
adb shell "su -M -c 'id -u'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'"
~~~

Root phải trả về `0`. Script kiểm tra SHA-256 của APK SystemUI. Khi sai hash, dừng và đọc phần chuyển ROM trong [Kitchen](KITCHEN.vi.md).

## 2. Cài từ ZIP

Mở terminal ở thư mục chứa ZIP. Dùng thư mục giải nén mới để tránh lẫn script cũ. Dòng kiểm tra đầu tiên phải in `OK`. Khối này chỉ đọc và giải nén.

~~~bash
echo 'a47db40c9983cc18fa68672d85db9ce283d1a242ab0c5217fe134dc27115dcc0  XKViewpoint-tapas208-v0.2.0.zip' | sha256sum -c - &&
unzip XKViewpoint-tapas208-v0.2.0.zip -d "$HOME" &&
cd "$HOME/XKViewpoint-tapas208-v0.2.0" &&
bash vp.sh check
~~~

Chỉ chạy lệnh sau khi kiểm tra đạt.

~~~bash
bash vp.sh upgrade
~~~

Lệnh này dùng được cả khi cài mới. Nó cài `dev.xk.viewpoint.tapas`, đặt key mới về Stock, tắt `dev.xk.viewpoint` cũ nếu đang bật rồi bật bản mới và kiểm tra scope duy nhất `com.android.systemui/0`. Chứng chỉ hai bản khác nhau. APK và key của 0.1.0 vẫn còn để rollback. Nếu có lỗi giữa chừng, kiểm tra trạng thái hai module rồi mới reboot.

**Khi có `Scope OK`**, lưu công việc trên máy và chạy `adb reboot` một lần để SystemUI nạp mã mới. Sau khi mở khóa và ADB kết nối lại, chạy từ thư mục vừa giải nén.

~~~bash
bash vp.sh status
bash vp.sh panel
~~~

## 3. Chọn một profile

Trong XK Viewpoint, chọn profile, chạm hình để xem thử rồi nhấn **Áp dụng**. Chờ dòng trạng thái hiển thị profile và PID. Hình trong panel mô phỏng hình học. Nhịp thật phụ thuộc Folme và thời điểm màn hình sáng. Cũng có thể chạy từng lệnh bên dưới, khóa rồi mở về cùng một trang Cài đặt sau mỗi lệnh.

| Lệnh | Kết quả |
| --- | --- |
| `bash vp.sh rom` | Đọc hệ số từ APK đang cài bằng Python 3 trên máy tính, không đổi profile |
| `bash vp.sh stock` | Giữ Matrix gốc. Hệ số của bản 208 là 95% → 100% |
| `bash vp.sh rn11s4g` | 109,9976% → 100%. Lệnh `fleur` cũ vẫn dùng được |
| `bash vp.sh mi9` | 119,9982% → 100% |
| `bash vp.sh custom 100` | Giữ scale 100% để quan sát riêng alpha |
| `bash vp.sh custom 90 50 100` | Phóng từ giữa cạnh dưới |
| `bash vp.sh custom 125 50 35 1.5` | Thu nhỏ quanh điểm hơi cao hơn tâm và tiến về đích sớm hơn |

Cú pháp là `bash vp.sh custom SCALE [X Y [POWER]]`. Dùng dấu chấm thập phân và bỏ ký hiệu %. Scale đầu 70–150%, X và Y 0–100% tính từ trái và trên. Mặc định 50/50. Số mũ 0.5–3, mặc định 1. Tăng số mũ để giảm độ lệch nhanh hơn theo cùng tiến độ ROM. Điểm cuối luôn là 100%. Scale thấp và tâm lệch dễ làm lộ phần ngoài cửa sổ. Chỉ biên độ được lấy từ hai máy tham chiếu. Spring, alpha, crop, góc và thời lượng đi theo tapas.

## 4. Xác nhận trên máy

Mở terminal thứ hai, vào cùng thư mục rồi chạy `bash vp.sh log`. Dùng Ctrl+C để dừng. So sánh Stock → RN11S 4G → Mi 9 → Custom 100 → Stock với cùng app, độ sáng màn hình và cách mở khóa. Thử thêm khóa lại giữa chuyển động. Kiểm tra hình, độ mờ và cảm ứng khi kết thúc.

| Dấu hiệu | Cách đọc |
| --- | --- |
| `ROM` và `READY` | Đã đọc DEX và đăng ký hook. Log đầu phiên có thể đã trôi |
| `CONFIG` và `ACK` | Đúng mã lệnh và PID trước/sau khớp. So thêm PID giữa các lượt |
| `BEGIN` rồi `SCALE` cùng mã | Listener nhận profile và Matrix xử lý frame. Stock chỉ có `BEGIN … original` |
| Có ACK nhưng thiếu BEGIN | Kiểm tra có về Home, cửa sổ nổi, nhiều target hoặc ROM bỏ qua chuyển động qua `AnimUtils` |
| Panel thiếu xác nhận | Xem `PANEL`, `ERROR`, `SKIP` bằng `bash vp.sh status`. Thử CLI riêng |

Log Matrix chưa đo hình thực sự hiển thị. Khi báo lỗi, gửi mã ROM, phiên bản module, lệnh, PID, các dòng log liên quan và kết quả quan sát. Xóa serial, tài khoản và nội dung ứng dụng theo [hướng dẫn đóng góp](../../../CONTRIBUTING.md).

## 5. Khôi phục

- Trả zoom gốc ngay từ lượt tiếp theo bằng `bash vp.sh stock`.
- Tắt module mới và xóa key bằng `bash vp.sh off`. Reboot lúc thuận tiện để xả hook đã nạp.
- Muốn bật lại 0.1.0 còn APK và scope cũ, chạy `bash vp.sh rollback`. Chờ xác nhận rồi reboot.
- Khi màn đen, kẹt hình hoặc PID liên tục thay đổi, dừng thử. Dùng ADB đã cấp quyền để tắt bản mới kể cả khi không có PID SystemUI.

~~~bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.viewpoint.tapas'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'" | grep dev.xk.viewpoint
~~~

Xác nhận bản mới đã `disabled` trước khi reboot. Muốn gỡ hẳn sau đó, chạy `adb uninstall dev.xk.viewpoint.tapas`. Lệnh này xóa cả tùy chọn riêng của panel.
