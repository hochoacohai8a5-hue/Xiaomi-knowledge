# Tự build và triển khai MiuiHome 11727 hoặc 11770 trên Redmi Note 12 4G

[English](README.md) · [Phân tích 6 ROM](../../docs/software-tier-gates/tapas.vi.md) · [Log trên máy thật](../../data/software-tier-gates/tapas/README.md) · [Mã điều khiển ADB](phone.py)

**Bắt đầu với 11727 nếu mục tiêu là Fly lúc mở khóa.** Bạn giữ MiuiHome của Redmi. 11770 chỉ cần thiết ở đây khi muốn nghiên cứu cách Launcher của Xiaomi 14T tìm icon và điều chỉnh spring trên cùng nền Redmi. Việc cập nhật Launcher có rủi ro mất bố cục. Cả hai đường đều giữ nguyên ROM 208 và cấu hình HyperUnlocked hiện có.

**Tình trạng ngày 02/01/2027.** Người thử đã quan sát Fly trên 11727 và thu log hình học cùng spring trên 11770 bằng các bản Tapas Motion cũ. Tapas Kitchen là bản mã nguồn rút gọn mới. Đã build và kiểm tra chữ ký bốn APK module, chạy mô phỏng JVM và kiểm thử bộ điều khiển với ADB giả lập. **Chưa cài bản Kitchen này trên điện thoại thật.** Không có bản sửa đã xác nhận cho mất đích lúc vuốt muộn hoặc kẹt A → B → C.

| MiuiHome đang chạy | Chọn trước | Bước thử riêng sau đó | Không được suy ra |
| --- | --- | --- | --- |
| `11727` của tapas · `/product/priv-app/MiuiHome/MiuiHome.apk` | `fly` chỉ xét hiệu ứng mở khóa về Home | `native` thêm Fast Launch và một số hàm liên quan | Fast được chấp nhận chưa chứng minh hai cửa sổ cùng hiện |
| `11770` của degas · bản cập nhật `/data/app/…/base.apk` trên tapas | `icon` giữ Fly và mở đường tra icon ở 5 hàm | `pace` thêm điều chỉnh response cho hai loại spring | Bỏ hệ số tốc độ chưa khôi phục icon bị mất |

## 1. Kiểm tra máy và chuẩn bị kitchen

- Máy đích duy nhất là `tapas` 4 GB, user 0, Global `OS2.0.208.0.VMTMIXM`, Android 15 API 35, MiuiHome mặc định, cử chỉ toàn màn hình. 128 GB chỉ là dung lượng lưu trữ của mẫu. Không triển khai lên `topaz`, Xiaomi 14T, máy 6/8 GB hoặc ROM 210. APK 11727 trùng trên 208 và 210, framework nằm ngoài APK.
- Cần ADB đã ủy quyền và cài APK được, root hoạt động với `su -M`, Vector có CLI và hỗ trợ Xposed API 82. Chuẩn bị trước một đường ADB độc lập với giao diện Home. Ghi lại bố cục, widget và thư mục. Bảo đảm còn vào được Cài đặt hoặc trình quản lý root khi Home lỗi. Chỉ đổi Launcher trên máy thử một người dùng chấp nhận mất bố cục.
- Chạy lệnh trong **Bash trên máy Linux x86-64**, Python 3.11+, Java 21 có `keytool`. Không chạy `aapt2` Linux x86-64 trực tiếp trong Termux ARM64. Khi dùng SSH, mở phiên tới máy build. Không `source` script. Chạy từng khối riêng và dừng khi có lỗi. `set +e` chỉ giữ phiên shell sống, không biến lỗi thành thành công.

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

Với bản clone có sẵn, cập nhật bằng `git pull --ff-only` rồi vào `tools/tapas-kitchen`. Các khối bên dưới đều chạy tại đó. Khi ADB có nhiều máy, đặt `export ANDROID_SERIAL='…'` cho đúng máy trước khi kiểm tra. Không đăng serial. Lệnh `check` chỉ đọc. Nó so cả APK đang hoạt động và APK gốc, tên phiên bản, mã phiên bản, đường dẫn và SHA-256. Nó chưa xác nhận Vector đã nạp hook.

```bash
adb shell dumpsys activity com.miui.home/.launcher.Launcher |
  grep -E 'sDeviceLevel:|sDeviceLevelFromFolme:|sComputilityLevel:|sDeviceLevelTransitionAnimRatio:|sCurrentAnimationRate:'
adb shell "su -M -c 'id'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'"
python3 phone.py status
```

**Không chồng hook.** Tắt module cũ `dev.xk.tapasmotion` và `dev.xk.tapasmotion.donor` đang enabled trong Vector cùng các hook khác sửa chuyển cảnh Home. Để nguyên HyperUnlocked. Khi giao diện Vector không liệt kê module cũ, chạy riêng dòng tương ứng với gói đã xác định. Sau đó xác nhận đã tắt. Trường hợp bắt đầu từ một profile cũ gây kẹt, tắt profile đó trước khi khởi động lại Home.

```bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.tapasmotion'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.tapasmotion.donor'"
python3 phone.py status
```

Sau khi đã tắt module cũ, làm mới tiến trình để loại hook còn nằm trong bộ nhớ.

```bash
adb shell "su -M -c 'am force-stop --user 0 com.miui.home'" &&
adb shell am start --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME -p com.miui.home
```

## 2. Lấy đúng APK nguyên bản

Chỉ cần APK của nhánh muốn build. [Hai URL OTA Global và SHA-256](../../data/software-tier-gates/tapas/roms.json) được ghi theo mã ROM đầy đủ. `prepare.sh` sao chép đầu vào vào thư mục tạm, kiểm tra SHA-256 và các tham chiếu DEX rồi mới tạo `out/input/11727.apk` hoặc `out/input/11770.apk`. Nó không sửa file trong kitchen của bạn.

| Mẫu | Phiên bản | SHA-256 |
| --- | --- | --- |
| tapas 208 · 539411727 | RELEASE-5.39.40.11727-12151939 | `f834c5ad3970c453ad0fd29a64bc00e1ece46e751d6b93641baed271db072223` |
| degas 208 · 539411770 | RELEASE-5.39.40.11770-11031659 | `f588d408d7941d204114653715832d46f5f19d9d942dd49df8ecfa831a8a119b` |

**Từ điện thoại.** Lệnh đầu dùng được cả khi 11770 đang chạy vì nó đọc bản gốc trên product. Khối thứ hai chỉ dành cho máy đã có đúng file 14T trong Download.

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

**11770 đã cài, file trong Download không còn.** Dùng khi `check` báo `11770 update`. Lấy trực tiếp APK đang hoạt động. Không kéo thư mục dữ liệu cá nhân.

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

**Từ ROM đã bung.** Thay đường dẫn bằng thư mục chứa `priv-app/MiuiHome/MiuiHome.apk`. Có thể đưa thẳng đường dẫn APK nguyên bản vào cùng lệnh.

```bash
bash prepare.sh 11727 "$HOME/roms/tapas-208/product"
bash prepare.sh 11770 "$HOME/roms/degas-208/product"
```

**Từ OTA đầy đủ hoặc product.img thô.** Chỉ cần làm khi chưa có APK. Cài [payload-dumper-go](https://github.com/ssut/payload-dumper-go) trong PATH khi đọc ZIP hoặc `payload.bin`. Lệnh chỉ yêu cầu phân vùng product. Dùng [fsck.erofs](https://manpages.debian.org/trixie/erofs-utils/fsck.erofs.1.en.html) cho EROFS hoặc debugfs ở chế độ đọc cho ext4. Cần đủ dung lượng cho ảnh phân vùng và dữ liệu bung. Không dùng OTA delta, super.img hoặc sparse image trực tiếp. Đường ZIP/ảnh là hướng dẫn theo công cụ upstream, chưa chạy hết với hai OTA trong lần kiểm thử này. Đã chạy với APK và cây product.

```bash
sudo apt-get install erofs-utils e2fsprogs
bash prepare.sh 11727 "$HOME/roms/tapas-208-full.zip"
bash prepare.sh 11770 "$HOME/roms/degas-208-full.zip"
```

## 3. Nhánh A · Giữ 11727

`Launcher.shouldShowUserPresentAnimation` vẫn xét điều kiện khác của Xiaomi. [Mã 11727](src/11727/Motion.java) chỉ cho kết quả Low/Lite là false bên trong lời gọi đã chọn trên cùng luồng. Khi ra khỏi hàm, kể cả khi ném lỗi, hook trả ngữ cảnh về trạng thái trước đó. `native` thêm `FastLaunchUtils$Companion.isSupportFastLaunch` và các hàm phụ tùy khả năng tìm thấy. Profile này vẫn có hook.

**Build trên PC.** Lần đầu tải toolchain và đối chiếu [SHA-256](buildtools/SHA256SUMS). Mã chỉ được ký cho module mới. Khóa cục bộ và mật khẩu ở `~/.local/share/tapas-kitchen/`. Giữ riêng, sao lưu an toàn để cài đè các profile cùng chữ ký. Không gửi thư mục này cho người khác.

```bash
bash build.sh fly out/input/11727.apk &&
bash build.sh native out/input/11727.apk &&
python3 tests/smoke.py 11727 out/input/11727.apk
```

**Cài thử Fly trước.** Sau READY, ở Home, tắt màn hình, chờ ba giây, mở khóa về đúng trang rồi kiểm tra icon có bay vào vị trí.

```bash
python3 phone.py apply fly && python3 phone.py status
```

**Chỉ tiếp tục khi Home ổn định.** Để thử Fast Launch, cài profile dưới đây. Mở một app từ icon, chờ rồi vuốt về. Thử thêm một lượt chạm lại đúng icon đó trong lúc thu nhỏ.

```bash
python3 phone.py apply native && python3 phone.py status
```

`FLY allowed=true bypass=1` cho biết nhánh đã qua điều kiện. Xác nhận bằng mắt. `FAST allowed=true` chỉ cho biết quyết định của Fast Launch. Trên 11727, cú chạm icon khác có thể đã kết thúc A trước lúc Launcher hỏi Fast. Bốn APK tapas được khảo sát thiếu nhóm xử lý phần tử cũ của 14T. Dừng tại đây khi chỉ cần Fly hoặc Fast.

## 4. Nhánh B · Dùng 11770 trên nền tapas 208

[Mã 11770](src/11770/Motion.java) xử lý ba hàm mở và hai hàm tìm đích đóng trong `WindowAnimParamsProvider` cùng `NavStubView`. 11727 xét `isUseSimpleOpenCloseAnim` ở 10 vị trí đã khảo sát. 11770 xét Low/Lite trực tiếp ở 9 vị trí và thêm Special ở vị trí cuối. Chỉ đổi APK có thể làm cửa sổ zoom từ tâm. `icon` không bật Fast. `pace` thêm `setAnimParamByType` và `getModifyResponse` trên cùng spring cho `OPEN_FROM_HOME` và `CLOSE_TO_HOME`.

**Build xong trước khi đổi Home.**

```bash
bash build.sh icon out/input/11770.apk &&
bash build.sh pace out/input/11770.apk &&
python3 tests/smoke.py 11770 out/input/11770.apk
```

**Đã chạy 11770 thì bỏ qua bước cập nhật.** Khi chuyển từ 11727, tắt Kitchen bằng `python3 phone.py off` nếu đang bật. Kiểm tra lại `status`. Chỉ cập nhật khi đã có phương án phục hồi bố cục riêng. `--accept-layout-risk` là xác nhận rằng bố cục và widget có thể mất.

```bash
python3 phone.py update out/input/11770.apk --accept-layout-risk &&
python3 phone.py check
```

Script kiểm tra khả năng gỡ bản cập nhật theo tên gói và máy một user, rồi sao lưu trước. Nó dùng `adb install -r` với APK Xiaomi đúng hash. Sau đó phải thấy `11770 update`. Kiểm tra thủ công Home, Recents, widget và cử chỉ trước khi bật hook. Khi Package Manager từ chối chữ ký, dừng ở đó.

**Cài icon.** Chọn đúng một icon có sẵn trên một trang. Mở và vuốt về Home. Thử lần nữa với cùng icon nhưng đợi 2–3 giây trước khi vuốt.

```bash
python3 phone.py apply icon && python3 phone.py status
```

**Chỉ thử pace khi cần tách vấn đề tốc độ.** Đợi Home ổn định giữa hai lượt. Dùng cùng ứng dụng và trang. Ghi riêng trường hợp ở dock.

```bash
python3 phone.py apply pace && python3 phone.py status
```

Không dùng `pace` để sửa `target=false`. Với hệ số 0,8, ví dụ lịch sử là `0.32 → 0.256 → 0.32`. Đây là tham số response của spring. Thời lượng hoàn tất phụ thuộc thêm vận tốc và ngưỡng kết thúc. Bộ điều chỉnh giữ giá trị 0, giới hạn mức bù và bỏ qua loại chuyển động khác.

## 5. Đọc log, xử lý scope và xác nhận

`apply` kiểm tra APK đang chạy, RAM, HOME và hai module cũ. Nó cài module tự build, đối chiếu SHA-256 trên máy, bật Vector, thêm `com.miui.home/0` khi scope trống, đọc lại rồi khởi động lại Home. Nó yêu cầu PID mới với `READY` đúng profile, chờ thêm hai giây và kiểm tra PID. Khi lỗi ở giai đoạn kích hoạt, nó thử tắt module. Mất ADB, SSH hoặc tiến trình bị giết sẽ làm gián đoạn bước này. Luôn đọc lại trạng thái. Profile được biên dịch vào APK, force-stop Home đơn thuần không đổi profile.

```bash
python3 phone.py status
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope ls dev.xk.tapaskitchen'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls -e'"
```

Khi UI Vector không hiện Launcher, `apply` đã dùng CLI. Chỉ dùng lệnh bổ sung sau khi xác nhận module Kitchen đã cài, đúng profile và scope trống. Sau đó chạy lại `apply` cho đúng profile để kiểm tra từ đầu. Không chạy `scope set` lên module khác vì nó thay cả danh sách.

```bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli scope add dev.xk.tapaskitchen com.miui.home/0'"
```

Theo dõi tại cửa sổ thứ hai. Nhấn Ctrl+C để dừng. Bộ lọc theo PID phải chạy lại sau khi đổi profile. Giữ log riêng vì tên package và activity có thể xuất hiện.

```bash
adb logcat -b main -v threadtime -T 1 TapasKitchen:I '*:S'
```

```bash
bash ../tapas-target-read.sh history
bash ../tapas-target-read.sh live
```

| Dấu hiệu | Cách xử lý |
| --- | --- |
| `Success`, enabled nhưng scope rỗng hoặc thiếu READY | Chưa xác nhận hook. Xem scope, hash module, PID và cảnh báo Vector. Không dùng log của PID cũ. |
| `SKIP raw`, `SKIP target` hoặc `SKIP simple=true` | So lại ROM, APK, RAM và Folme. Giữ nguyên kiểm tra. Không ép toàn hệ thống lên mức cao. |
| `ICON_OPEN` có `targetView=true` và `ignoreIcon=false` | Đối chiếu khung đầu với vị trí icon. Kiểm tra chiều đóng riêng. |
| `ICON_CLOSE_NAV bypass=1 target=false` | Đã qua nhánh Low. Hàm trả về null. Kiểm tra task, component, user, trang hiện tại và View còn gắn. Bốn mẫu muộn cũ khớp Y dự phòng 800 px ở màn 1080 × 2400. Chưa chứng minh timeout cố định. |
| `multi=false` | Kitchen không chủ động mở nhánh multi. Đây là thông báo cấu hình module, không đo trạng thái mọi lớp của hệ thống. |

## 6. Tắt, gỡ và quay về 11727

**Tắt hook trước.** Thao tác này giữ nguyên bản Launcher đang chạy. Khi muốn gỡ luôn, dùng lệnh thứ hai chỉ cho Kitchen sau khi tắt thành công.

```bash
python3 phone.py off && python3 phone.py status
```

```bash
adb uninstall dev.xk.tapaskitchen
```

**Khi Home bị kẹt và bộ điều khiển lỗi**, dùng ADB độc lập. Xem kết quả tắt và xác minh Kitchen hiện disabled trước khi chạy khối khởi động Home ở mục 1. Với module cũ, dùng chính xác tên gói cũ trong mục 1. Không chủ động làm sập SystemUI.

```bash
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules disable dev.xk.tapaskitchen'"
adb shell "su -M -c '/data/adb/modules/zygisk_vector/cli modules ls'"
```

**Gỡ riêng bản cập nhật MiuiHome**, chỉ khi đang có 11770 trên nền 11727, các module đã tắt và bạn chấp nhận rủi ro dữ liệu. Sau lệnh phải thấy `11727 factory`, đúng SHA-256, kiểm tra Home và Recents. Khi cần Fly, cài lại profile `fly` của nhánh A.

```bash
python3 phone.py rollback --accept-layout-risk && python3 phone.py check
```

Cả `update` và `rollback` đều tạo archive riêng trong `~/.local/share/tapas-kitchen/backups/`. Script dò thư mục thực sự tồn tại trong user_de và user, tạo tar tạm trên máy rồi dùng `adb pull`, so SHA-256, kiểm tra XML và header SQLite của database Launcher ở DE. Thiếu thư mục CE là tình huống từng gặp. Tệp tar lỗi, thiếu database DE hoặc không có prefs đều làm dừng thao tác. **Bản sao trực tiếp khi Home còn chạy không bảo đảm giao dịch SQLite nhất quán. Chưa thử khôi phục toàn bộ.** Không chép đè database khác phiên bản hay giải nén tar trực tiếp vào /data.

## Vì sao không làm các cách sau

| Thao tác | Hậu quả hoặc giới hạn |
| --- | --- |
| Đổi toàn cục `sDeviceLevel`, ghi đè prop hoặc tắt mọi kiểm tra Low | Ảnh hưởng cả các lời gọi ngoài phạm vi. Mẫu thật đã có Computility 6, Folme 2, raw 1 cùng lúc. |
| Xóa lệnh hủy A, ép `ENABLE_MUTI_WINDOWELEMENT` hoặc chạy lại A → B → C | 11727 thiếu cơ chế bàn giao. 11770 còn phải xử lý callback, bitmap, surface và danh sách phần tử cũ. Đã có lần không thoát được app. Bản pair trước chỉ có gate mở, chưa ghi đủ chuỗi bàn giao. |
| Ký lại MiuiHome, ghi chồng /product hoặc ghép SystemUI, services.jar từ 14T | Làm thay đổi chữ ký, đường cập nhật hoặc quan hệ client–service. Cùng số 208 vẫn khác mã ROM và nhánh framework. |
| Dùng `pm clear`, gỡ gói Home của user 0 hoặc bỏ tên gói khi gỡ cập nhật | Có thể xóa bố cục, mất Home cho user hoặc gỡ cập nhật của toàn bộ ứng dụng hệ thống. |
| Dùng `set -e` ngay trong SSH, nạp script bằng `source` hoặc coi timer 25 giây là cơ chế cứu hộ | Lệnh lỗi từng kết thúc phiên. Timer trên máy điều khiển không chạy được khi mất tiến trình hoặc mất kết nối. |

Tham khảo [Vector CLI](https://github.com/JingMatrix/Vector/blob/7afa2b83a37c53403fb06b95045e5875344dd52c/daemon/src/main/kotlin/org/matrix/vector/daemon/Cli.kt), [xử lý scope](https://github.com/JingMatrix/Vector/blob/7afa2b83a37c53403fb06b95045e5875344dd52c/daemon/src/main/kotlin/org/matrix/vector/daemon/ipc/CliHandler.kt), [Package Manager của AOSP](https://android.googlesource.com/platform/frameworks/base.git/+/3b88497957c0c6c8645d35bdf55099d0bb98b4ec/services/core/java/com/android/server/pm/PackageManagerShellCommand.java). Bộ điều khiển dùng định dạng bảng Vector như phiên đã ghi.

### LSPosed thủ công khi không có Vector CLI

Chỉ dùng trên Launcher đã đúng phiên bản theo `check`. Bỏ qua các lệnh Vector và các lệnh `phone.py` cần Vector. Chọn đúng **một** lệnh cài ứng với profile vừa build. Kiểm tra mã băm trước khi cài. Không dùng quy trình này để đổi Launcher.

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

Trong LSPosed, chỉ bật `dev.xk.tapaskitchen` cho `com.miui.home` của user 0. Không chọn Android Framework hay SystemUI. Không thấy Home sau khi kiểm tra bộ lọc ứng dụng hệ thống thì dừng. Khởi động lại Home bằng khối ở mục 1, xác nhận PID đã đổi và tìm đúng READY. Khi gỡ, tắt trong LSPosed, khởi động lại Home rồi mới gỡ Kitchen. Phần này chưa được thử trên thiết bị.

```bash
(
  pid=$(adb shell pidof com.miui.home | tr -d '\r')
  [[ "$pid" =~ ^[0-9]+$ ]] || exit 1
  adb logcat -d -b main --pid="$pid" -v threadtime TapasKitchen:I '*:S'
)
```
