# Xiaomi 14T trên HyperOS 4 · Vì sao cùng máy lại khác hiệu ứng?

[English](degas.md) · [Software Tier Gates](README.md) · [Lịch sử 14T](../devices/xiaomi-14t.md) · [Nguồn và mã băm](../../data/software-tier-gates/degas/sources.tsv) · [Các lệnh ARM64](../../data/software-tier-gates/degas/arm64-1383.tsv)

**Ngày 02/01/2027 · Xiaomi 14T Global (`degas`), Dimensity 8300-Ultra (`mt6897`), Android 17 / API 37.** Chủ máy báo đã nâng ba mức CPU/GPU/thiết bị của Computility V2 từ `2/2/2` lên `4/4/4`. Bản quay cho thấy Zalith Launcher xoay trong khi co giãn, kể cả khi có hai cửa sổ nổi. Ảnh cài đặt xác nhận Stack đã được chọn. Trên Launcher 1383, cả hai phép kiểm tra đều đọc **mức thiết bị V2**. Mức 3 đã qua ngưỡng. Độ mờ của Home là một quyết định riêng.

## Tại sao đây là vấn đề rất nghiêm trọng?

**Đánh giá của dự án về trải nghiệm và độ tin cậy của cấu hình.** Một giá trị phân hạng chi phối cả cách mở ứng dụng ngang lẫn quyền chọn bố cục đa nhiệm. Khi hạng xuống dưới ngưỡng, Launcher còn có đường ghi đè lựa chọn đã lưu. Người dùng nâng hạng trở lại vẫn có thể phải chọn lại Stack. Hai máy cùng tên và cùng số phiên bản HyperOS vì thế không đủ làm mẫu đối chứng cho nhau.

Phạm vi tiềm tàng rộng vì hai phép so sánh trong 1383 dùng hạng thiết bị chung, không cần danh sách cấm riêng cho `degas`. Một bản cập nhật Launcher mang cùng logic sang nhiều mẫu có D dưới 3 sẽ khiến chúng cùng trượt bước này. Những máy đã hỗ trợ Stack trước cập nhật còn có nguy cơ mất lựa chọn cũ. **Chưa có số liệu về bao nhiêu mẫu đã mất tính năng.** Trong bốn cấu hình ROM bên dưới, chỉ 14T nằm dưới ngưỡng. Không dùng bốn mẫu này để ước tính tỷ lệ toàn thị trường.

## Ba nguồn hình ảnh trả lời ba câu hỏi

### 1. Hai máy khác nhau ở đâu?

[Video TikTok “same phone, different runtime”](https://www.tiktok.com/@howtoputpictureon/video/7726163693360221492) dài khoảng 15 giây, ghép hai đoạn được giới thiệu là Xiaomi 14T. Các mốc dưới đây tính theo trình phát. Hãy nhìn vào **icon và widget phía sau cửa sổ đang thu nhỏ**, vì bản thân hình nền đã có vùng mờ.

| Mốc | Dấu hiệu quan sát được |
| --- | --- |
| Khoảng 0–4 giây, máy thứ nhất | Khi Điện thoại và Tin nhắn thu về, vẫn nhận ra rõ các icon, tên thư mục và đồng hồ phía sau. Trang giới thiệu hiện 4.0.2.0. |
| Khoảng 5–11 giây, máy thứ hai | Trong chuyển cảnh của Android 17 Easter egg và Thời tiết, cửa sổ phía trước vẫn rõ còn lưới icon Home mờ mạnh. Khi về Home, các icon rõ trở lại. |
| Khoảng 11–15 giây | Trang giới thiệu của máy thứ hai hiện Xiaomi 14T, `4.0.2.0.XNEMIXM.D02` và Android 17. |

Đoạn ghép cho thấy khác biệt về blur trong lúc chuyển cảnh. Hai phía dùng ứng dụng và bố cục khác nhau. Thiếu mã APK, giá trị V2 và trạng thái blur của máy thứ nhất. Không thể gán cho máy đó D = 2, xác định chính xác phiên bản Launcher, hoặc dùng clip để so FPS. Cũng không có căn cứ gán cho đoạn TikTok đúng trạng thái V2 của hai video Zalith.

Trong 1383, [G043–G046](../launcher/catalog.md#g043) tách hỗ trợ `persist.sys.background_blur_supported`, giá trị `secure/background_blur_enable`, các điều kiện blur ba lớp và blur cửa sổ. [G067–G071](../launcher/catalog.md#g067) còn xét khả năng vật liệu và `material_style`. Nhìn thấy blur chưa đủ để nhận diện Soft Glass hay kết luận máy đã qua ngưỡng xoay.

### 2. Ứng dụng ngang xoay như thế nào?

Hai video gốc được ghi ở trạng thái có xoay theo báo cáo của chủ máy. Mốc thời gian tính riêng từ đầu mỗi tệp. Chúng không tạo thành cặp trước và sau.

| Nguồn | Mốc | Điều nhìn thấy |
| --- | --- | --- |
| S · `1000164960.mp4` | 2,01–2,35 giây | Hộp thoại của Zalith Launcher nằm trong cửa sổ đang thu và đổi góc. Lưới Home giữ hướng dọc. Không có cửa sổ nổi. |
| S | 2,51–3,01 giây | Cửa sổ lớn lên, thu lại rồi mở lớn tiếp khi người dùng đảo thao tác. |
| S | 5,18–5,52 giây | Tại 5,354 giây, biểu tượng Z đã hiện và vẫn nghiêng. Sau đó nó đứng thẳng trở lại trong ô. |
| L · `1000164959.mp4` | 5,95–6,45 giây | Tại 6,202 giây, nội dung Zalith gần xoay một phần tư vòng. Hai cửa sổ nổi của trình phát và Instagram nghiêng ít hơn. Home vẫn dọc. Một phép xoay chung toàn màn hình không giải thích được ba hướng đồng thời. |
| L | 14,012 giây | Trang Giới thiệu điện thoại xác nhận Xiaomi 14T, `4.0.2.0.XNEMIXM.D02`, Android 17 `CP2A.260605.016`. |

### 3. Stack đã được mở đến đâu?

Ảnh R chụp trang **Arrange items in Recents** có đủ Vertically, Horizontally và Stack. Viền và chữ màu xanh xác nhận **Stack đang được chọn**. Hai cửa sổ nổi trong L thuộc một tình huống khác. Chưa có bản quay cuộn thẻ Recents hoặc bản ghi chuyển lựa chọn từ 2 về 1 trên máy này.

## Hai ngưỡng trong cùng APK

ROM `OS4.0.2.0.XNEMIXM` đóng gói [MiuiHome 8.01.03.348](../../data/roms/bundled-launchers.tsv). Bản được chủ máy báo đang dùng là `com.miui.home`, `RELEASE-8.01.03.1383-261207-12101349-R`, mã phiên bản `801031383`. Mẫu APK 1383 đối chiếu trực tiếp khớp [SHA-256 trong kho](../../data/launcher/builds.tsv). Chưa có mã băm lấy trực tiếp từ máy trong video.

Gọi **D** là mức thiết bị mà Launcher đọc từ `persist.sys.computilityV2.devicelevel` khi khởi tạo. Rust đọc khóa tại `0x26964d` trong `libapp_launcher.so`, chỉ giữ 1–4, ngoài dải trả −1. Trong `libapp.so`, `DeviceLevelV2.initialize` lưu mức này ở `+0x13` tại `0x1f5bc8c`. Kết quả API Computility V2 nằm riêng ở `+0x1f`. Xem [G010–G011](../launcher/catalog.md#g010). `2026` là phiên bản V2. Cặp CPU/GPU V1 và khóa cũ `deviceLevelList` không thay thế D.

| Quyết định trong 1383 | Vị trí trong `libapp.so` | Kết quả |
| --- | --- | --- |
| [G041 · Xoay ngang](../launcher/catalog.md#g041) | `isLandscapeAppRotationEnabled` tại `0xa5b110`, `CMP X1, #3` tại `0xa5b160`, `CSEL GE` tại `0xa5b16c` | D = 3 hoặc 4 qua bước này. Sau đó còn xét hướng Home, tác vụ và loại chuyển cảnh. |
| [G028 · Stack](../launcher/catalog.md#g028) | `supportsStackStyle` gọi `isHighOrAbove` tại `0xa7d798`, so với 3 tại `0xa7d81c`, chọn theo GE tại `0xa7d828` | Cùng ngưỡng, sau đó xét điện thoại hoặc ngoại lệ Q18. 14T đi theo nhánh điện thoại. [Lite](../launcher/catalog.md#g029) có chính sách riêng. |

| CPU / GPU / D của V2 | Xoay, bước D | Stack, bước D | Căn cứ |
| --- | --- | --- | --- |
| 2 / 2 / 2 | Trượt | Trượt | Giá trị ROM 14T gốc, áp dụng phép kiểm tra của 1383 |
| 4 / 4 / 2 | Trượt | Trượt | Suy từ mã khi D vẫn là 2 |
| 2 / 2 / 3 | Qua | Qua | Suy từ mã khi D vẫn là 3 |
| 3 / 3 / 3 | Qua | Qua | Suy từ mã |
| 4 / 4 / 4 | Qua | Qua | Chủ máy báo đã đặt, hình ảnh xác nhận hai kết quả |

Việc thay đồng thời ba giá trị không tự tách được tác động từng biến. Chính hai phép đọc cùng trường trong APK xác định biến quyết định tại đây. Chưa đo riêng D = 3 trên 14T. Qua cùng ngưỡng không bảo đảm hai mức 3 và 4 cho kết quả đồ họa giống hệt nhau.

### Từ kiểm tra hạng đến góc xoay

Bốn vị trí trong `FolmeAnimationDriver` cùng gọi `_updateAnimationPropertiesRotationEnabled` ở `0x1ba0a84`. Chúng bao gồm mở (`startPush`, `0x1b98b30`), thu về (`startPop`, `0x1f880c0`), đang mở rồi thu (`reversePushToPop`, `0x1bac3cc`) và đang thu rồi mở lại (`reversePopToPush`, `0x1bada78`).

1. Tại `0x1ba0ac8`, Launcher gọi `isHeroRotationAnimationEnabled`. Hàm này kiểm tra G041 tại `0x1ba10d0` và trả sớm khi trượt. Trong nhánh cập nhật, cờ xoay nằm ở độ lệch 115.
2. Khi cờ tắt, `_updateAnimationProperties` đặt góc bề mặt và góc icon về 0 tại `0x1b95770` và `0x1b957ec`. Khi bật, hai lời gọi riêng tại `0x1b95768` và `0x1b957e4` tính hai góc. Một cặp nhánh dùng hệ số `1 − p` và `p` với cùng tham số tiến trình. Ứng dụng vẫn được phép nằm ngang khi mất hiệu ứng nối từ icon.
3. `SmallWindowCropAnimation._startFollowAnim` tính lại khung và góc riêng tại `0x1f9fb0c` và `0x1f9fbb8`. Khi G041 trượt, hai hàm giữ khung đầu vào và trả góc 0. Khi đi tiếp, mã tính góc đích theo bước 90°. `TopWindowCropController.setTargetParams` cũng kiểm tra G041 ở hai chỗ.
4. `sfRotationAnimationEnabled` gọi G041 rồi ghi đè kết quả thành false tại `0xa5b100`. Tên hàm không đủ để quy hiệu ứng cho riêng SurfaceFlinger. Đây là phân tích tĩnh, chưa có nhật ký chứng minh từng lời gọi đã chạy trong video.

### Vì sao Stack có thể mất cả sau khi nâng lại V2?

`task_stack_view_layout_style = 2` là **lựa chọn Stack**. `devicelevel = 2` là **hạng Mid**. Trên nhánh điện thoại thông thường, `_normalizeTaskStackViewLayoutStyle` kiểm tra hỗ trợ tại `0x1ccb320`. Khi lựa chọn 2 không còn hợp lệ, mã có thể ghi 1 (Horizontally) bằng `Settings.putInt` ở `0x1ccb37c`. Đọc D và lựa chọn hiện hành riêng rẽ để phân biệt mất quyền chọn với mất lựa chọn đã lưu.

Chủ máy mô tả chuyển cảnh ở D = 2 giống HyperOS 3.1. Trong APK tham chiếu 2408, `isSupportLandscapeBreakable` xét máy gập và hiệu ứng đơn giản. `isSupportHorizontalInterrupt` còn xét cờ ngắt riêng. Bộ chọn Stack cũ dùng MIUIX Computility ≥ 5 và hai cờ máy gập. Xem [G114](../launcher/catalog.md#g114) và [G121–G122](../launcher/catalog.md#g121). Sự tương đồng thị giác chưa chứng minh 1383 dùng lại mã 3.1.

## Đối chiếu ROM và cách kiểm chứng

| Thiết bị | ROM | V1 CPU/GPU | V2 CPU/GPU/D | Chỉ xét bước D của 1383 |
| --- | --- | --- | --- | --- |
| Xiaomi 14T | `OS4.0.2.0.XNEMIXM` | 4/4 | 2/2/2 | Trượt |
| Xiaomi 14T Pro | `OS4.0.2.0.XNNEUXM` | 5/5 | 3/3/3 | Qua |
| Xiaomi 17T | `OS4.0.8.0.XPTMIXM` | 4/4 | 3/3/3 | Qua |
| Xiaomi 17 | `OS4.0.6.0.XPCMIXM` | 6/6 | 4/4/4 | Qua |

[Nguồn thuộc tính](../../data/software-tier-gates/properties.tsv) ghi ba ROM 14T, 14T Pro và 17. Dữ liệu 17T đến từ báo cáo lưu trữ C, mục 02 và 05. 14T và 17T cùng có `hyper_transition=true` và `hyper_transition_v=2`. Bản 348 của 14T so Stack với 3 tại `0xa073e0`. Báo cáo C xác định phép so tương ứng trong 9258 của 17T tại `0xa33628` bằng khớp mã. Không suy ra đường xoay của các APK này từ địa chỉ của 1383.

Chạy từ thư mục gốc của kho với Python 3.11 trở lên. Lệnh đầu dùng tệp APK có sẵn trên máy tính. Lệnh sau chỉ đọc thông tin qua ADB trên điện thoại đã cấp quyền.

```sh
python3 tools/check_degas_1383.py /path/to/MiuiHome-1383.apk
bash tools/collect-14t.sh
```

Để kiểm chứng trên từng mẫu, ghi phiên bản ROM, Launcher, V1, ba trường V2, trạng thái blur và bố cục trước và sau cập nhật. Giữ nguyên ứng dụng, hướng Home, cử chỉ và tốc độ hiệu ứng. Quay lần mở trọn vẹn, đảo thao tác, lặp lại với cửa sổ nổi rồi mở Recents để kiểm tra cả bộ chọn lẫn bố cục thực. Trong thử nghiệm có kiểm soát, so D = 2, 3 và 4 sau khi Launcher đã đọc lại trạng thái. Ghi nhận mọi giá trị khác thay đổi cùng D. Không cần root để thu thập dữ liệu bằng lệnh trên.

[Chi tiết kiểm tra ngoại tuyến](../../data/software-tier-gates/degas/README.md) · [Mã kiểm tra](../../tools/check_degas_1383.py) · [Phân biệt V1, V2 và Folme](../framework/device-levels.md) · [SurfaceFlinger](surfaceflinger.md#what-changes-between-releases)
