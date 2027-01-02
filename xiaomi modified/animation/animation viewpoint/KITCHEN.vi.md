# Tự build và kiểm chứng XK Viewpoint

[English](KITCHEN.md) · [Cài nhanh, thử và khôi phục](README.vi.md) · [Số liệu ROM gốc](../../../data/software-tier-gates/tapas/files.tsv)

Kitchen là thư mục làm việc trên máy Linux của bạn. Bạn sẽ tạo một APK Vector có khóa ký riêng và một bộ điều khiển ADB. Toàn bộ bước build chạy được khi chưa cắm điện thoại. Không cần đóng gói lại ROM.

## 1. Lấy source

Ví dụ cho Ubuntu x86_64 có JDK 21. Dùng bản JDK đầy đủ vì bộ test gọi trình biên dịch Java. Các bước sau chạy trong cùng thư mục dự án, trừ khi có lệnh cd.

~~~bash
sudo apt-get install git openjdk-21-jdk-headless python3 curl unzip openssl adb
git clone --branch xk-viewpoint-tapas208-v0.2.0 --single-branch https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge.git
cd 'Xiaomi-knowledge/xiaomi modified/animation/animation viewpoint'
java -version
git rev-parse HEAD
~~~

Ghi lại mã commit. Đọc [build-local.sh](build-local.sh), [script tải công cụ](source/buildtools/download.sh) và [hàm cài đặt](vp.sh) trước khi chạy. [Danh sách hash](source/buildtools/SHA256SUMS) cố định Android API 35, Xposed 82, ECJ, D8, AAPT2 và apksig. Khi nguồn tải đổi tệp, tìm lý do sai hash trước khi thay danh sách.

Tag dùng để đối chiếu v0.2.0 là [xk-viewpoint-tapas208-v0.2.0](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/tag/xk-viewpoint-tapas208-v0.2.0). Khi muốn lưu thay đổi riêng, tạo nhánh bằng lệnh bên dưới.

~~~bash
git switch -c my-viewpoint
~~~

## 2. Build và ký

~~~bash
bash build-local.sh
(cd out/local && sha256sum -c SHA256SUMS)
~~~

1. Test JVM kiểm tra phép biến đổi và cách chốt profile theo từng listener.
2. [build.sh](source/build.sh) biên dịch Java bằng ECJ, chuyển class sang DEX bằng D8, đóng tài nguyên bằng AAPT2 rồi ký và xác minh APK cho API 35. Xposed chỉ nằm trên classpath biên dịch.
3. Script tạo bộ cài riêng tại `out/local/` gồm APK, `vp.sh`, `read-stock.py` và `SHA256SUMS` rồi chạy test với ADB giả trên bộ tạm trước khi chép ra. Kiểm tra dòng PASS và ba dòng OK.
4. Giữ `source/out/private/viewpoint.p12` và mật khẩu riêng để cập nhật APK đã tự ký. Khi không truyền TAPAS_PASS, mật khẩu ngẫu nhiên nằm trong `source/out/private/local.pass`. Không tải thư mục private lên GitHub. Lần sau build lại trong cùng kitchen để dùng lại khóa.

Gói ký sẵn và bản tự build 0.2.0 cùng package. Android từ chối cài đè khi chứng chỉ khác. Trước khi đổi bên ký, lưu thông số, dùng `bash vp.sh off` từ bộ đang dùng, xác nhận đã tắt và reboot. Chỉ gỡ `dev.xk.viewpoint.tapas` khi chấp nhận mất tùy chọn panel. Sau đó cài lại bản bạn chọn. Bản 0.1.0 có package riêng nên dùng đường upgrade bình thường.

### Kiểm chứng độc lập

Tải cả [APK](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.apk) và [ZIP](https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge/releases/download/xk-viewpoint-tapas208-v0.2.0/XKViewpoint-tapas208-v0.2.0.zip) vào cùng một thư mục. Lệnh sau kiểm tra SHA-256 phát hành, APK trong ZIP và tệp nguồn, sau đó so từng mục giải nén trong hai APK. Hai khóa ký khác nhau tạo ra hash toàn tệp khác nhau. So sánh payload không xác nhận danh tính người ký.

~~~bash
python3 verify-release.py "$HOME/Downloads" --local-apk out/local/XKViewpoint-tapas208-v0.2.0.apk
~~~

## 3. Đọc máy đích trước khi cài

Cần tapas Global `OS2.0.208.0.VMTMIXM`, API 35, user 0, ADB, root và Vector đang chạy. Chọn đúng máy trước khi dùng ADB. Kiểm tra ở đây chỉ đọc.

~~~bash
bash out/local/vp.sh check
bash out/local/vp.sh rom
~~~

Xác nhận `com.android.systemui` phiên bản `20240808.0`, code `202408080` trên mẫu phân tích ngày 02/01/2027. [OTA Global](https://bn.d.miui.com/OS2.0.208.0.VMTMIXM/tapas_global-ota_full-OS2.0.208.0.VMTMIXM-user-15.0-fdaacf20e4.zip) chứa `MiuiSystemUI.apk` dài 60.417.845 byte với SHA-256 `7c5f1c8fc3ccff61e21b2845b7950d3e7f581cc869ec73528bd3337743a44437`. Kết quả mong đợi là `0.949999988079 + 0.0500000119209 × p`.

Muốn chạy test bằng chính APK trên máy, sau khi check đạt hãy lưu bản sao riêng ở thư mục bị Git bỏ qua. Khi đã có file, dùng đường dẫn tuyệt đối cho test JVM.

~~~bash
mkdir -p input
adb pull "$(adb shell pm path --user 0 com.android.systemui | tr -d '\r' | sed -n '1s/^package://p')" input/MiuiSystemUI.apk
python3 read-stock.py input/MiuiSystemUI.apk &&
bash source/tests/run.sh "$PWD/input/MiuiSystemUI.apk" &&
python3 source/tests/bridge.py "$PWD/input/MiuiSystemUI.apk"
~~~

Test bridge dùng đối tượng Android giả để kiểm tra giao thức panel, lệnh sai và lỗi ghi. Kết quả này chưa xác nhận ART, broadcast trên ROM thật hay khung hình hiển thị.

## 4. Nạp module

Sau khi check đạt, dùng `bash out/local/vp.sh upgrade`. Chờ `Scope OK`, lưu công việc và chạy `adb reboot` một lần. Sau khi ADB kết nối lại, mỗi lệnh dưới đây dùng cho một lượt thử riêng.

~~~bash
cd out/local
bash vp.sh status
bash vp.sh stock
~~~

Khóa và mở về Cài đặt. Đổi nóng bằng `bash vp.sh custom 125 50 35 1.5`. Đối chiếu cùng PID, mã lệnh, BEGIN và SCALE theo [quy trình thử](README.vi.md). Với v0.2.0, key là `xk_viewpoint_tapas208_v2`, tag là `XKViewpoint2`. Panel chỉ gửi yêu cầu tới SystemUI, nơi có receiver yêu cầu quyền riêng theo chữ ký. CLI có thể dùng độc lập.

## Vector CLI

Đây là đường thủ công thay cho upgrade. Dùng trong `out/local` hoặc thư mục ZIP đã giải nén. Kiểm tra hash trước. Bỏ lệnh disable khi không có 0.1.0, bỏ scope add khi đã có đúng dòng.

~~~bash
sha256sum -c SHA256SUMS && bash vp.sh check && adb install -r --user 0 XKViewpoint-tapas208-v0.2.0.apk
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.viewpoint'"
adb shell "su -M -c 'settings --user 0 put secure xk_viewpoint_tapas208_v2 stock'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules enable dev.xk.viewpoint.tapas'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope add dev.xk.viewpoint.tapas com.android.systemui/0'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope ls dev.xk.viewpoint.tapas'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'" | grep dev.xk.viewpoint
~~~

Khi chỉ có APK, đối chiếu hash với [RELEASE.sha256](RELEASE.sha256), kiểm tra máy và SystemUI thủ công theo bước 3 rồi dùng phần `adb install` của dòng đầu. Dừng ở lệnh lỗi. Xác nhận chỉ bản mới enabled với đúng SystemUI user 0 trước khi reboot. Lệnh ghi thô sau khi nạp là `adb shell "su -M -c 'settings --user 0 put secure xk_viewpoint_tapas208_v2 custom:115:50:35:1.25'"`. Đường này không chờ ACK.

## 5. Tự thay đổi và hiểu giới hạn

| Chỗ sửa từ thư mục dự án | Thao tác và lý do |
| --- | --- |
| [Profile.java](source/src/dev/xk/viewpoint/Profile.java) | Để thử một đường cong mới, sửa nhánh power trong remap. Giữ điểm cuối bằng 1. Với scale đầu 125% và nửa tiến độ còn lại, power 1 cho 112,5%, power 2 cho 106,25%. Thêm ca test mốc giữa trước khi build. |
| [Panel.java](source/src/dev/xk/viewpoint/Panel.java) và [vp.sh](vp.sh) | Đồng bộ min, max, bước thanh kéo và bộ kiểm tra đầu vào với Profile. Đổi riêng UI sẽ khiến CLI hoặc module từ chối dữ liệu. |
| [Stock.java](source/src/dev/xk/viewpoint/Stock.java) và [read-stock.py](read-stock.py) | Đọc hằng số trên worker sau khi xác nhận hash. Frame nhìn thấy đầu tiên thường đã có tiến độ, lấy frame đó làm mốc sẽ sai biên độ. |
| [Tapas208.java](source/src/dev/xk/viewpoint/Tapas208.java) và [ViewpointMatrix.java](source/src/dev/xk/viewpoint/ViewpointMatrix.java) | Chỉ thay Matrix identity của listener mới. Hook Matrix hoặc SurfaceControl toàn cục sẽ chạm cả những cửa sổ và chuyển động khác. |
| [ProfileObserver.java](source/src/dev/xk/viewpoint/ProfileObserver.java) | Đọc Settings khi thay đổi và chốt giá trị khi tạo listener. Đọc từng frame sẽ thêm việc vào vòng render và đổi cấu hình giữa lượt có thể làm giật hình. |

**Chuyển sang ROM khác.** Trên mẫu này, `classes2.dex` chứa `KeyguardViewMediator$$ExternalSyntheticLambda18.run` tại `0x16f658`. Nó tạo Matrix tại `+0xd9`, gọi constructor 9 tham số của `KeyguardUnlockAnimationController$doUnLockAppAnima$animConfig$1` tại `+0x13d`. Trong `onUpdate` ở `0x16dd94`, các lệnh `+0x27…+0x2e` tính scale, `+0x43` gọi setScale, `+0x68` đặt matrix và `+0x82` apply. Offset đầu là byte của code_item. Dấu cộng tính theo đơn vị 16 bit từ đầu dãy lệnh.

Không thay mỗi hash hoặc sao chép offset sang ROM khác. Trích APK của bạn, xác định lại nhánh thực thi, signature, toán hạng, pivot, nơi apply, đường hủy và trả surface. Viết adapter riêng và test lỗi nhận dạng. Chỉnh XML framework đơn lẻ có thể không chạm nhánh remote này. Bật thêm scope Launcher hoặc system_server cũng không sửa được chọn sai listener. Giữ nguyên xác thực, callback hoàn tất và cơ chế bảo vệ cửa sổ. Khi thử lỗi, dùng [quy trình khôi phục](README.vi.md) thay vì lặp lệnh kill SystemUI.
