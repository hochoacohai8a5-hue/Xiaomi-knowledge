# Tự kích hoạt menu nguồn mới trên bản MIUI chưa hỗ trợ

[Menu nguồn](../README.md) · [English](README.md) / **Tiếng Việt** · [Lịch sử](../ui%20history/README.vi.md) · [Mã nguồn để build](../../../tools/power-menu/README.md) · [Cách cứu máy](#hoàn-tác)

> [!WARNING]
> **Module 0.1.0 chưa được thử trên điện thoại thật.** Thử nghiệm giới hạn ở 11 bản Global cụ thể. Hook lỗi có thể làm mất menu nguồn, khiến SystemUI liên tục khởi động lại hoặc gây bootloop ở `system_server` trên Android 11. Hãy đọc [phần hoàn tác](#hoàn-tác) trước khi cài. Dùng máy phụ đã sao lưu và đã kiểm tra được cách vô hiệu hóa module từ bên ngoài Android. Cơ chế một lần khởi động không bảo đảm cứu được máy.

Trong tài liệu này, “chưa hỗ trợ” nghĩa là ROM đã có thanh trượt gốc của Xiaomi nhưng mã lựa chọn giao diện vẫn đi đến menu bốn nút. Máy đã hiện thanh trượt thì dừng tại đây. ROM thiếu plugin, provider bị vô hiệu hóa hoặc firmware chưa khảo sát cần được phân tích riêng. Hướng dẫn không yêu cầu hạ ROM hay thực hiện mở khóa bootloader.

## Bảng thao tác terminal

Dùng Bash trên PC Linux x86-64 và chỉ kết nối một máy đã cấp quyền ADB. Mỗi bước có điều kiện riêng để đi tiếp. **Không dán toàn bộ hướng dẫn thành một script chạy liên tục.** Repo cung cấp mã nguồn để bạn tự build, ký APK LSPosed và đóng gói module root riêng.

| Bước | Nơi thao tác | Cần kiểm tra trước khi đi tiếp |
| --- | --- | --- |
| 1 | Terminal PC | `python3 tools/verify.py` chạy thành công và có Java 21 |
| 2 | PC → Android qua ADB | `control.sh check` báo khớp SHA-256 và có `PROFILE=…` |
| 3 | Trình soạn thảo và terminal | Xác định đúng implementation và chỉ một scope LSPosed |
| 4 | Terminal PC | Build cả hai tệp, kiểm tra chữ ký APK, cấu trúc ZIP và kết quả mô phỏng |
| 5 | ADB, LSPosed và trình quản lý root | Cài APK và module điều khiển, reboot rồi xác nhận `off` |
| 6 | ADB | Quan sát một lần khởi động, đối chiếu log `XKMenu` với giao diện gốc |
| 7 | ADB và điện thoại | Chỉ bật thử khi kết quả quan sát khớp. Mở và đóng menu hai lần |
| 8 | ADB hoặc recovery | Hoàn tác, vô hiệu hóa, gỡ và xác nhận máy trở về menu gốc |

## 1. Chuẩn bị PC và điện thoại

Ví dụ dưới đây dùng Debian hoặc Ubuntu. Dùng gói tương đương khi tên gói trên bản phân phối khác. Lưu mã commit mà Git in ra để đối chiếu kết quả sau này.

```bash
sudo apt update
sudo apt install git curl zip unzip python3 openjdk-21-jdk-headless adb
git clone https://github.com/hochoacohai8a5-hue/Xiaomi-knowledge.git
cd Xiaomi-knowledge
git rev-parse HEAD
python3 tools/verify.py
cd tools/power-menu
java -version
adb version
```

Máy cần có root đang hoạt động và [LSPosed](https://github.com/LSPosed/LSPosed) hỗ trợ API Xposed cũ. Với Magisk, bật Zygisk. Với KernelSU, dùng một triển khai Zygisk tương thích và thành phần mount thư mục `system/` nếu phiên bản đang dùng áp dụng [kiến trúc metamodule](https://kernelsu.org/guide/module.html). Dùng quy trình khởi động đầy đủ. Tránh late-load, chế độ ẩn mount khỏi tiến trình đích và các module cùng can thiệp menu nguồn.

Kiểm tra `su` hỗ trợ `-M` và cấp quyền root cho ADB shell trong trình quản lý root. Trên [Magisk](https://topjohnwu.github.io/Magisk/tools.html), tùy chọn này chạy lệnh trong mount namespace toàn cục. Dừng khi chưa có root hoặc chưa kiểm tra được đường cứu máy. Lệnh ADB trong recovery nằm ở bước 8.

## 2. Đối chiếu firmware đang chạy

Giữ terminal trong thư mục `tools/power-menu`. Đoạn sau chép hai tệp văn bản vào một thư mục tạm riêng trên máy và chạy kiểm tra chỉ đọc bằng ADB shell thông thường.

```bash
adb devices -l
adb shell 'getprop ro.build.version.incremental; getprop ro.build.version.sdk; getprop ro.product.mod_device'
adb shell 'pm path --user 0 com.android.systemui; pm path --user 0 miui.systemui.plugin'
adb shell "su -M -c 'id'"
adb shell 'mkdir -p /data/local/tmp/xk_menu_preflight'
adb push module/control.sh module/profiles.txt /data/local/tmp/xk_menu_preflight/
adb shell 'sh /data/local/tmp/xk_menu_preflight/control.sh check'
```

Lệnh `id` phải báo `uid=0`. Bước đối chiếu cần hai dòng `MATCH`, thêm một dòng cho `services.jar` trên Android 11, sau đó là `PROFILE=…`. So sánh với [profiles.txt](../../../tools/power-menu/module/profiles.txt) và [bảng ROM đầy đủ](../../../data/power-menu/roms.tsv). Lỗi quyền đọc nghĩa là tệp chưa được xác minh. Dừng khi có `STOP`, APK tách thành nhiều tệp hoặc plugin đã cập nhật riêng trong `/data/app`. Không sửa mã băm để ép khớp.

| Nhánh | Mã ROM bộ điều khiển chấp nhận | Chỉ chọn scope này |
| --- | --- | --- |
| `direct11` | `mojito V12.5.5.0.RKGMIXM` | System Framework (`android`, system_server) |
| `policy11` | `venus V12.5.11.0.RKBMIXM`, `spes V13.0.16.0.RGCMIXM` | System Framework |
| `loader12` | `spes V13.0.12.0.SGCMIXM`, `mojito V14.0.9.0.SKGMIXM`, `fleur V13.0.9.0.SKEMIXM`, `fog V13.0.8.0.SGEMIXM` | System UI (`com.android.systemui`) |
| `loader13` | `fleur V14.0.3.0.TKEMIXM`, `spes V14.0.2.0.TGCMIXM`, `tapas V14.0.7.0.TMTMIXM` và `V14.0.14.0.TMTMIXM` | System UI |

Android 12L, HyperOS và mọi mã ROM khác nằm ngoài danh sách. Không chọn `miui.systemui.plugin` làm scope. Thành phần nạp plugin mới là nơi đưa ra quyết định.

## 3. Tự thiết kế APK hook theo từng nhánh

“Vector” ở đây là vị trí can thiệp trong đường gọi. APK thử nghiệm tìm cách đưa yêu cầu tới giao diện có sẵn của Xiaomi. Bạn không cần viết lại thanh trượt. Bắt đầu bằng cách đọc các tệp theo trình tự thực thi.

```bash
cat app/AndroidManifest.xml app/assets/xposed_init
cat app/src/Entry.java app/src/Profiles.java
cat app/src/Policy.java app/src/Loader.java
cat module/module.prop module/control.sh module/post-fs-data.sh
cut -d' ' -f1-4 module/profiles.txt
```

1. **Khai báo điểm vào.** [AndroidManifest.xml](../../../tools/power-menu/app/AndroidManifest.xml) khai báo gói độc lập `dev.xk.miuimenu`, không có biểu tượng launcher, kèm metadata Xposed. [assets/xposed_init](../../../tools/power-menu/app/assets/xposed_init) ghi tên lớp triển khai `IXposedHookLoadPackage`. Khi tự làm bản riêng, giữ tên lớp nhất quán.
2. **Lọc trước khi đăng ký hook.** [Entry.java](../../../tools/power-menu/app/src/Entry.java) đối chiếu SDK, gói, tiến trình, tệp cấu hình và [danh sách ROM biên dịch vào APK](../../../tools/power-menu/app/src/Profiles.java). Ghi log nhánh trước, từ chối tổ hợp lạ. Phần kiểm tra mã băm do module điều khiển đảm nhiệm.
3. **Làm từng nhánh riêng.** Chọn callback theo bảng dưới. Khi thiếu trường, sai trạng thái hoặc không đọc được phương thức, giữ đường gốc. Không loại kết quả gốc chỉ vì hook đã chạy.
4. **Giới hạn thời gian tác động.** Theo dõi yêu cầu riêng trên từng luồng, xóa trạng thái khi thoát và gỡ hook tạm. Ghi nhận thành phần thực sự được chọn độc lập với kết quả nạp plugin.
5. **Tách bộ điều khiển khởi động.** [control.sh](../../../tools/power-menu/module/control.sh) kiểm tra các tệp đang dùng khi cài và khi tạo yêu cầu. [post-fs-data.sh](../../../tools/power-menu/module/post-fs-data.sh) ghi `off`, đọc và xóa yêu cầu một lần, kiểm tra lại mã ROM, SDK và thuộc tính máy rồi chuẩn bị `/system/etc/xk_miui_menu_v1` trước khi mount. Giai đoạn này không tính lại mã băm. Không đổi ROM hoặc plugin sau khi tạo yêu cầu.

| Nhánh | Cách bản thử tìm đường tới plugin | Dự phòng và rủi ro |
| --- | --- | --- |
| [direct11](../../../tools/power-menu/app/src/Policy.java) | Theo dõi yêu cầu đồng bộ từ `PhoneWindowManager`. Khi vào `MiuiGlobalActions.showDialog`, kiểm tra máy đã mở khóa, đã thiết lập, provider cho phép, status bar đang hoạt động và vị trí listener còn trống. Tạo một bộ điều phối bằng lớp `GlobalActions` có sẵn rồi gọi hộp thoại của nó. | Rủi ro cao nhất. Listener mới có thể tồn tại suốt chu kỳ khởi động. Khi hết thời gian chờ, bộ điều phối có thể mở `LegacyGlobalActions` của Android thay cho bốn nút MIUI ban đầu. |
| [policy11](../../../tools/power-menu/app/src/Policy.java) | Chờ `GlobalActions` lưu trạng thái rồi bắt lời gọi đồng bộ sang menu cũ. Kiểm tra khóa thiết bị và chính sách hệ thống, giữ thông báo Find Device, đặt lại tác vụ chờ gốc 5 giây và gọi provider hiện có để yêu cầu SystemUI hiển thị. | Khi hết thời gian chờ, lời gọi dự phòng nằm ngoài yêu cầu đầu tiên và vẫn mở được bốn nút MIUI. ACK hủy tác vụ chờ nhưng chưa cho biết giao diện nào xuất hiện. |
| [loader12](../../../tools/power-menu/app/src/Loader.java) | Trong `PluginInstanceManager$PluginHandler.handleLoadPlugin`, theo dõi đúng thành phần Xiaomi và luồng hiện tại. Sau khi `isEnabled` thành công và cờ quốc tế bật, chỉ đổi kết quả lần đọc `getClassName()` đầu tiên khớp điều kiện. Lần đọc ở `0x0054` cần trả về tên lớp thật. | Khi không nạp được plugin, SystemUI còn giao diện mặc định. Đổi nhầm lần đọc tên có thể làm hỏng việc nạp lớp. |
| [loader13](../../../tools/power-menu/app/src/Loader.java) | Áp dụng cùng nguyên tắc trong `PluginActionManager.loadPluginComponent` của bốn build còn chặn. Gỡ hook tạm khi hàm nạp kết thúc. | Phương thức phải trả về một `PluginInstance` thật. Nạp thành công rồi vẫn cần SystemUI chọn đúng thành phần. |

`miui.systemui.globalactions.MenuPlugin` chỉ là chuỗi tạm cho phép so sánh vùng. APK không cài lớp nào mang tên đó. Phiên bản 0.1.0 bắt **lần đọc đầu tiên đủ điều kiện**, không định vị chính xác lệnh DEX lúc chạy. ART tối ưu nội tuyến, thứ tự lời gọi thay đổi hoặc module khác đọc cùng đối tượng đều có thể khiến hook bỏ lỡ hoặc tác động quá sớm. Các bước kiểm tra quyền và phiên bản plugin vẫn được giữ. Giới hạn chỉ thử khi đã mở khóa của Android 11 không áp dụng cho Android 12/13. Trên hai nhánh này, plugin được chọn lúc nạp và có thể ảnh hưởng cả màn hình khóa trong chu kỳ đó.

### Tùy chọn tự tạo APK chỉ quan sát

Để làm một APK từ chối mọi yêu cầu thay đổi giao diện, chạy đoạn sửa sau đúng một lần trong **bản sao mã nguồn sạch riêng** trước khi build. Nó giữ nguyên chế độ quan sát và thoát trước khi đăng ký hook thử giao diện. Xem phần thay đổi bằng Git. Bỏ qua bước tùy chọn này khi build bản tham chiếu.

```bash
python3 - <<'PY'
from pathlib import Path
p = Path('app/src/Entry.java')
s = p.read_text()
mark = 'if (!trial && !"observe".equals(x[0])) return;'
assert s.count(mark) == 1
p.write_text(s.replace(mark, mark + '\n            if (trial) { info("LOCAL observe-only build"); return; }'))
PY
git diff -- app/src/Entry.java
```

Với bản chỉ quan sát, làm đến hết bước 6 rồi gỡ theo bước 8. Muốn thử giao diện, build bản tham chiếu chưa chỉnh sửa trong thư mục riêng rồi cài và quan sát lại. Mỗi lần build tạo một khóa ký mới.

Khi nghiên cứu ROM khác, trước tiên dùng trình đọc DEX cục bộ để xác định bên gọi và plugin, đối chiếu [các vị trí quyết định](../../../data/power-menu/routes.tsv), kiểm tra đường kiểm tra quyền và nơi nhận tác vụ dự phòng, rồi mô phỏng cấu hình mới. Hai danh sách ROM, bài thử và mã xử lý nhánh phải khớp. Chỉ thêm mã phiên bản chưa đủ để xác lập tương thích.

## 4. Build và kiểm tra hai tệp đầu ra

Đọc [fetch-tools.sh](../../../tools/power-menu/fetch-tools.sh) và [build.sh](../../../tools/power-menu/build.sh) trước khi chạy. Script tải công cụ kiểm tra mã băm cố định của Android Build Tools 34, API 33, ECJ và Xposed API 82. Script build biên dịch Java, dùng D8 chuyển sang DEX, dùng aapt đóng gói manifest cùng assets rồi ký cục bộ bằng apksigner.

```bash
bash fetch-tools.sh
python3 tests/control_test.py
python3 tests/java_test.py
bash build.sh
(cd out && sha256sum -c SHA256SUMS)
java -jar .tool/android-14/lib/apksigner.jar verify --verbose --print-certs out/XKMenu.apk
unzip -p out/XKMenu.apk assets/xposed_init
unzip -Z1 out/XKMenu-Control.zip
```

Kết quả cần có 11 cấu hình mô phỏng, 48 tình huống callback, APK vượt kiểm tra chữ ký, điểm vào `dev.xk.miuimenu.Entry` và `module.prop` ở gốc ZIP. Bài thử trên PC dùng các dịch vụ Android giả lập. Chúng chưa tái hiện tối ưu ART, SELinux, quá trình khởi động framework hay kết quả trên màn hình. Script xóa khóa ký tạm sau khi build. Nếu chữ ký khác, cần gỡ APK thử nghiệm cũ trước khi cài bản mới.

## 5. Cài ở trạng thái tắt

```bash
adb install out/XKMenu.apk
adb shell 'pm path dev.xk.miuimenu'
adb push out/XKMenu-Control.zip /sdcard/Download/XKMenu-Control.zip
```

Bật **XK MIUI Menu Trial** trong LSPosed và chỉ chọn scope ở bước 2. APK không có biểu tượng launcher. Trong Magisk hoặc KernelSU Manager, chỉ cài **`XKMenu-Control.zip`** ở Download. Không flash ZIP chứa mã nguồn, APK hoặc gói điều khiển này trong recovery.

Riêng Magisk, bạn có thể chọn lệnh terminal dưới đây thay cho thao tác cài ZIP bằng trình quản lý. Chỉ cài một lần.

```bash
adb shell "su -M -c 'magisk --install-module /sdcard/Download/XKMenu-Control.zip'"
```

Sau khi cài thành công, khởi động lại máy.

```bash
adb reboot
```

Đợi Android khởi động xong rồi mở khóa. Kiểm tra trạng thái `off` và cấu hình khớp ROM.

```bash
adb shell "su -M -c 'cat /system/etc/xk_miui_menu_v1'"
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh check'"
```

Nếu thiếu tệp, kiểm tra cơ chế mount. Root shell đọc được tệp chưa chứng minh rằng tiến trình đích cũng đọc được. Kiểm tra log LSPosed và namespace của tiến trình trước khi tiếp tục.

## 6. Quan sát một lần khởi động đầy đủ

```bash
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh observe'" && adb reboot
```

Sau khi mở khóa, gọi menu nguồn như bình thường, đóng lại rồi đọc log ngay. Plugin có thể đã được nạp từ sớm trong quá trình khởi động.

```bash
adb shell "su -M -c 'cat /system/etc/xk_miui_menu_v1'"
adb logcat -b all -d -v threadtime -s XKMenu:I
```

| Nhánh | Kết quả cần thấy trước khi thử |
| --- | --- |
| Android 11 | `INIT observe`, `READY policy` đúng nhánh và `ELIGIBLE direct11` hoặc `ELIGIBLE policy11`. Menu bốn nút vẫn hiện. |
| Android 12/13 | `ELIGIBLE enabled=true international=true`, `LOADER end checked=true read=false result=null` và `SELECTED` kết thúc bằng `GlobalActionsImpl` khi mở menu bốn nút. |

Chế độ quan sát vẫn đăng ký callback. Dừng khi thiếu `INIT`, thấy `STOCK`, `SKIP`, `SELECTED unavailable`, crash hoặc đường gọi bất ngờ. Kiểm tra scope, APK gốc, quyền nhìn thấy mount và xung đột hook. Chỉ riêng kết quả null chưa chứng minh được nguyên nhân là kiểm tra vùng.

## 7. Thử thanh trượt gốc trong một chu kỳ khởi động

Chỉ dùng bản tham chiếu. Lưu công việc trước khi thử và giữ máy ở trạng thái đã mở khóa khi kiểm tra.

```bash
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh trial'" && adb reboot
```

Mở menu, đóng lại mà không kéo nút đến hai đầu rồi thử thêm một lần. Kéo hết hành trình có thể tắt hoặc khởi động lại máy thật. Chờ hơn 5 giây để kiểm tra có hộp thoại thứ hai hiện ra hay không.

```bash
adb shell "su -M -c 'cat /system/etc/xk_miui_menu_v1'"
adb logcat -b all -d -v threadtime -s XKMenu:I
```

Trên Android 12/13, tìm `read=true`, kết quả nạp khác null và `SELECTED miui.systemui.globalactions.GlobalActionsPlugin`. Trên Android 11, tìm `FORWARDED` và `ACK`. Xác nhận bằng mắt rằng thanh trượt xuất hiện, mở lại được, đóng được và không có crash. Xem là thất bại khi có hai menu, giao diện dự phòng bất ngờ, SystemUI khởi động lại hoặc thiếu callback. Chỉ chia sẻ kết quả sau khi đã xóa thông tin cá nhân.

## Hoàn tác

### 8. Trở về giao diện gốc và gỡ module

**Chỉ hủy yêu cầu đang chờ.** Chạy trước khi khởi động lại. Lệnh này không gỡ các callback đã đăng ký trong tiến trình hiện tại.

```bash
adb shell "su -M -c 'sh /data/adb/modules/xk_miui_menu/control.sh cancel'"
```

**Trở về bình thường.** Khi không có yêu cầu mới, khởi động lại đầy đủ rồi kiểm tra `off` và menu cũ. Chỉ khởi động lại SystemUI hoặc userspace chưa đủ.

```bash
adb reboot
```

Đợi Android sẵn sàng rồi chạy hai lệnh kiểm tra cuối bước 5. Nếu script điều khiển không chạy trong lần boot đó, cấu hình cũ có thể vẫn còn.

**Vô hiệu hóa và gỡ.** Tắt APK trong LSPosed. Vô hiệu hóa module điều khiển và khởi động lại trước khi gỡ.

```bash
adb shell "su -M -c 'touch /data/adb/modules/xk_miui_menu/disable'" && adb reboot
```

Sau khi máy khởi động ổn định, gỡ module điều khiển trong Magisk hoặc KernelSU Manager. Gỡ APK thử nghiệm và xóa đúng các tệp tạm đã chép.

```bash
adb uninstall dev.xk.miuimenu
adb shell 'rm -f /data/local/tmp/xk_menu_preflight/control.sh /data/local/tmp/xk_menu_preflight/profiles.txt /sdcard/Download/XKMenu-Control.zip'
```

Khởi động lại thêm một lần sau khi gỡ rồi chạy các lệnh dưới đây. Kết quả mong đợi là `1` cho trạng thái khởi động, không có đường dẫn APK và hai đường dẫn kiểm tra đều biến mất. Lệnh `ls` cuối báo không tìm thấy tệp là đúng sau khi gỡ sạch. Kiểm tra lại menu gốc.

```bash
adb shell 'getprop sys.boot_completed; pm path dev.xk.miuimenu'
adb shell "su -M -c 'ls -ld /data/adb/modules/xk_miui_menu /system/etc/xk_miui_menu_v1'"
```

**Android không khởi động được.** Khi khởi động lại đầy đủ vẫn thất bại, dùng recovery đã có ADB root và giải mã, mount được `/data`. Xác nhận quyền root và đúng thư mục ở lệnh đầu rồi mới dùng lệnh thứ hai. Không dùng `su` trong recovery và không tạo thư mục nếu không thấy module.

```bash
adb shell 'id; ls -ld /data/adb/modules/xk_miui_menu'
adb shell 'test -d /data/adb/modules/xk_miui_menu && touch /data/adb/modules/xk_miui_menu/disable' && adb reboot
```

Khi recovery không đọc được thư mục, dùng phương án cứu máy của đúng nền tảng root đang cài, chẳng hạn [Safe Mode của KernelSU](https://kernelsu.org/guide/rescue-from-bootloop.html). Tránh xóa dữ liệu người dùng hoặc gỡ toàn bộ module khác chỉ để xử lý riêng gói này.

## Vì sao các cách khác có tác dụng hoặc gây rủi ro?

| Phương pháp | Điều kiện và hệ quả |
| --- | --- |
| OTA chính thức đúng máy và vùng | Ưu tiên khi bản cập nhật được hỗ trợ đã gỡ giới hạn, như trường hợp `fleur`. Phải đối chiếu đúng mã ROM. |
| Cập nhật plugin tương thích | Giúp sửa lỗi bên trong plugin khi SystemUI cho phép nạp. Cặp APK trùng nhau trên `spes` và `tapas` cho thấy cách này không xóa được điều kiện chặn của SystemUI. Bản thử không nhận APK cập nhật riêng. |
| Theme MAML hoặc hộp thoại thay thế | Có thể đổi hình thức menu cũ. Trông giống thanh trượt vẫn chưa chứng minh plugin Xiaomi đã chạy. |
| Đổi vùng, ngôn ngữ hoặc SetEdit | Nhánh đã kiểm tra đọc thuộc tính ROM và tên lớp. Không tìm thấy công tắc Settings tương đương trong các đường gọi này. |
| Giả thuộc tính toàn máy hoặc đổi cờ cho cả tiến trình | Nhiều dịch vụ đọc chung cờ. Ngay cả khi đổi tạm, mã chạy đồng thời vẫn có thể đọc nhầm giá trị. Không nên đổi nhận diện cả bản ROM. |
| Chép SystemUI hoặc services.jar của máy khác, vá địa chỉ cố định, tắt kiểm tra chữ ký hoặc SELinux | ID tài nguyên, API, bố cục lớp và khóa ký nền tảng có thể khác. Hậu quả gồm mất khả năng khởi động hoặc suy yếu bảo vệ hệ thống. Không dùng các cách này. |

[Mã nguồn và bài thử](../../../tools/power-menu/README.md) · [Bằng chứng từ ROM](../../../data/power-menu/README.md) · [Tài liệu tham chiếu](../../../docs/sources.md#power-menu)
