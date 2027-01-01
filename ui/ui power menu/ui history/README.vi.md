# Lịch sử menu nguồn từ MIUI 12 Beta đến HyperOS 1

[Menu nguồn](../README.md) · [English](README.md) / **Tiếng Việt** · [26 bản ROM](../../../data/power-menu/roms.tsv) · [Vị trí lệnh DEX](../../../data/power-menu/routes.tsv)

**Redmi Note 11S đổi menu ngay trong vòng đời MIUI 14.** Trên bản Global `V14.0.3.0.TKEMIXM`, SystemUI từ chối plugin thanh trượt. Sang `V14.0.4.0.TKEMIXM`, cùng phương thức ấy đi tiếp đến bước kiểm tra gói. Cả hai đều chạy Android 13, đều ghi phiên bản SystemUI là `20220714.0` và giữ nguyên tệp giao diện bốn nút.

Vì thế, muốn xác định menu của một máy cần xem cả mã ROM và logic của thành phần gọi menu. Chỉ biết phiên bản Android, MIUI hoặc plugin vẫn thiếu dữ kiện.

> [!NOTE]
> Mốc beta dựa trên bài viết cùng thời. Kết quả **11 bản dự kiến hiện bốn nút và 15 bản dự kiến hiện thanh trượt** đến từ phân tích tĩnh 26 ROM Global, giả định các thành phần gốc hoạt động bình thường. [Module thử nghiệm](../get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.vi.md) **chưa được thử trên điện thoại thật**.

## Hai kiểu giao diện

| Bốn nút | Thanh trượt dọc |
| --- | --- |
| Hàng trên có chế độ máy bay và im lặng. Hàng dưới có khởi động lại và tắt nguồn. Bốn nhãn tiếng Pháp là `Mode Avion`, `Silencieux`, `Redémarrer` và `Éteindre`. | Kéo nút giữa lên để tắt máy, kéo xuống để khởi động lại. Hai nút máy bay và im lặng không còn trên thanh này. |
| `MiuiGlobalActions` đọc gói giao diện MAML tại `/system/media/theme/default/powermenu`. Tệp `manifest.xml` quy định vị trí bốn nhãn. Phân vùng thực sự chứa gói thay đổi theo ROM. | Gói `miui.systemui.plugin` khai báo lớp `miui.systemui.globalactions.GlobalActionsPlugin`. Phương thức `showGlobalActions()` mở `MiuiGlobalActionsDialog` và hộp thoại tạo `SliderView`. |

Cả 26 ROM đều có bốn nhãn cũ và mã dựng thanh trượt. Để dùng thanh trượt, yêu cầu mở menu còn phải tới SystemUI, qua provider đang hoạt động và được SystemUI chấp nhận khi chọn plugin.

## Dòng thời gian phát hành

Ngày trong bảng lấy từ thời điểm build UTC ghi trong OTA. Ngày máy thực sự nhận bản cập nhật có thể muộn hơn. Các mốc chỉ giới hạn trong mẫu đã khảo sát.

| Giai đoạn | Bằng chứng và giới hạn |
| --- | --- |
| Tháng 11/2020 · MIUI 12 Beta | [AnTuTu](https://www.antutu.com/doc/123611) mô tả hai thao tác kéo ở bản `20.11.17`. [MIUIPolska](https://miuipolska.pl/nowy-wyglad-menu-zasilania-oraz-sterowania-glosnoscia-w-miui/) ghi nhận Xiaomi giới hạn kích hoạt, Android 10 lúc ấy chưa được hỗ trợ và Xiaomi.eu đã sửa giới hạn cho bản beta của họ. Nhóm nghiên cứu chưa trích bản beta này nên chưa biết nó có dùng cùng điều kiện với ROM Global đời sau hay không. |
| 2021–2022 · MIUI 12.5 và 13 trên Android 11 | Mi 11 `V12.5.11.0.RKBMIXM` và Redmi Note 11 `V13.0.16.0.RGCMIXM` đưa bản quốc tế về bốn nút. Redmi Note 10 `V12.5.5.0.RKGMIXM` gọi thẳng menu cũ. |
| 2023–2024 · Android 12 | Bốn bản Android 12 trên `spes`, `mojito`, `fleur` và `fog` đều lọc thành phần menu tại SystemUI. Redmi Note 10 `V14.0.9.0.SKGMIXM` build ngày 16/06/2024 vẫn còn điều kiện này. |
| 2023 · MIUI 14 trên Android 13 | Một số máy được gỡ giới hạn qua bản cập nhật nhỏ. Những máy khác vẫn giữ giới hạn dù chạy cùng đời Android. |
| HyperOS 1 | Cả bốn bản trên ba tên mã đã bỏ điều kiện chặn trong hàm nạp được khảo sát. Đây là bằng chứng cho xu hướng đồng bộ trong mẫu. Chưa đủ dữ liệu để kết luận cho mọi máy và mọi vùng. |

### Các mốc theo thiết bị

| Thiết bị | Bản bốn nút cuối trong cặp đối chiếu | Bản thanh trượt sớm nhất trong mẫu của máy |
| --- | --- | --- |
| Redmi 10C · `fog` | `V13.0.8.0.SGEMIXM` · 11/05/2023 · Android 12 | `V14.0.2.0.TGEMIXM` · 09/06/2023 · Android 13 |
| Redmi Note 11S 4G · `fleur` | `V14.0.3.0.TKEMIXM` · 25/05/2023 | `V14.0.4.0.TKEMIXM` · 12/07/2023 |
| Redmi Note 11 · `spes` | `V14.0.2.0.TGCMIXM` · 27/05/2023 | `V14.0.3.0.TGCMIXM` · 21/07/2023 |
| Redmi Note 12 4G · `tapas` | `V14.0.14.0.TMTMIXM` · 07/09/2023. Bản `V14.0.7.0.TMTMIXM` cũng chặn. | `OS1.0.2.0.UMTMIXM` · 10/12/2023 · Android 14 |

Hai cặp `fleur` và `spes` giữ nguyên Android 13 ở cả hai phía. Với `fog` và `tapas`, cả nền Android cũng thay đổi. Hai cặp đó chưa xác định được chính xác bản đầu tiên Xiaomi bắt đầu phát hành giao diện mới.

### Cùng một APK plugin, hai kết quả

| MIUI 14 Global · Android 13 | Redmi Note 11 · `spes` | Redmi Note 12 4G · `tapas` |
| --- | --- | --- |
| Mã ROM | `V14.0.4.0.TGCMIXM` | `V14.0.14.0.TMTMIXM` |
| Phiên bản plugin | `14.0.1.54.0` | `14.0.1.54.0` |
| Đầu SHA-256 plugin | `3d495ab01473` | `3d495ab01473` |
| Đầu SHA-256 tệp giao diện | `0e30d76f9905` | `0e30d76f9905` |
| Đầu SHA-256 SystemUI | `02f91ddfe5` | `c7f61c6983` |
| Quyết định của SystemUI | Tiếp tục kiểm tra gói | Loại GlobalActions trên bản quốc tế |
| Giao diện dự kiến | Thanh trượt | Bốn nút |

[Bảng ROM](../../../data/power-menu/roms.tsv) ghi đầy đủ hai cặp mã băm trùng khớp của plugin và giao diện cũ. Cập nhật riêng plugin không xóa được điều kiện nằm trong SystemUI. Nhánh quyết định này không đọc điểm hiệu năng hay `deviceLevelList`. Mã cho thấy điều kiện được áp dụng ở đâu, còn động cơ nội bộ của Xiaomi vẫn chưa được xác nhận.

## Bốn cách hệ thống đi đến menu cũ

| Tên trong mã thử nghiệm | Nơi quyết định trong mẫu | Cơ chế |
| --- | --- | --- |
| `direct11` · SDK 30 | `services.jar` · `PhoneWindowManager.showGlobalActionsInternal` | `mojito` tạo `MiuiGlobalActions` tại `0x0004` rồi gọi ở `0x0019`. Chỉ sửa `GlobalActions.showDialog` sẽ bỏ sót lời gọi ban đầu. |
| `policy11` · SDK 30 | `services.jar` · `GlobalActions.showDialog` | Trên `spes` và `venus`, framework kiểm tra provider rồi đọc `miui.os.Build.IS_INTERNATIONAL_BUILD` tại `0x0016`. Lệnh rẽ nhánh ở `0x0018` đưa bản quốc tế về menu cũ. |
| `loader12` · SDK 31 | `MiuiSystemUI.apk` · `PluginInstanceManager$PluginHandler.handleLoadPlugin` | SystemUI đọc `miuix.os.Build.IS_INTERNATIONAL_BUILD` ở `0x003f`, đọc tên lớp tại `0x0043` rồi trả về null ở `0x004f` khi khớp. Lần đọc sau ở `0x0054` dùng tên thật để nạp lớp. |
| `loader13` · SDK 33 | `MiuiSystemUI.apk` · `PluginActionManager.loadPluginComponent` | Ba vị trí tương ứng là `0x002b`, `0x002f` và `0x003b`. Ở bản `fleur` mới hơn, lệnh tại `0x002b` đã chuyển sang đọc tên gói. |

Bốn tên trên phân biệt các đường đi tới menu cũ. Những dòng `plugin` trong bảng dữ liệu là nhóm đối chiếu được phép nạp plugin. Địa chỉ DEX tính theo đơn vị 16 bit từ đầu từng phương thức. Không dùng chúng làm địa chỉ vá byte chung cho các ROM.

```mermaid
flowchart TD
    A[Yêu cầu mở menu nguồn] --> B{Framework chọn đường nào?}
    B -->|Gọi thẳng hoặc bản quốc tế| C[Bốn nút trong system_server]
    B -->|Provider| D[SystemUI chọn GlobalActions]
    D --> E{Nạp được plugin thanh trượt?}
    E -->|Có| F[GlobalActionsPlugin và SliderView]
    E -->|Không| G[Giao diện mặc định của bản ROM]
    G -->|Các mẫu Android 12 và 13| H[Bốn nút trong SystemUI]
    G -->|Mẫu HyperOS Android 14| I[GlobalActionsDialogLite]
```

Sơ đồ thể hiện đường gọi bình thường. Khi provider mất kết nối hoặc chậm phản hồi, framework còn có cơ chế dự phòng. Trên `policy11`, nhánh provider đặt thời gian chờ 5 giây. `onGlobalActionsShown()` hủy tác vụ chờ. Nhận callback này vẫn chưa biết giao diện nào đã được vẽ.

### SystemUI thực sự kiểm tra gì?

Mã giả dưới đây ghép hai vị trí trong các bản Android 12 và 13 có điều kiện chặn. Phép kiểm tra diễn ra sau khi thành phần được xác nhận đang bật và trước các bước kiểm tra gói còn lại.

```java
boolean international = modDevice.contains("_global");  // ro.product.mod_device
if (international && component.getClassName().contains("GlobalActions")) {
    return null;
}
```

Tên lớp khớp chuỗi `GlobalActions` dù cả gói đã có trong danh sách plugin được phép. Đổi ngôn ngữ hoặc vùng trong Settings không thay đổi thuộc tính ROM mà đoạn này đọc.

### HyperOS 1 vẫn có hai giao diện dự phòng

Ba bản Android 13 gồm `fleur OS1.0.1.0.TKEMIXM`, `fleur OS1.0.9.0.TKEMIXM` và `spes OS1.0.5.0.TGCMIXM` giữ `MiuiGlobalActions` làm mặc định trong SystemUI. Bản Android 14 `tapas OS1.0.2.0.UMTMIXM` dùng `GlobalActionsDialogLite`. Cả bốn vẫn chứa tệp giao diện cũ. Khi plugin lỗi, hai máy vốn hiển thị cùng thanh trượt có thể đi theo hai đường khác nhau.

Khi tra ROM, cần giữ cả hai cách ghi. Cả bốn tên gói OTA bắt đầu bằng `OS1.` nhưng fingerprint trong metadata dùng `V816.`. Chẳng hạn, gói `OS1.0.5.0.TGCMIXM` của `spes` ghi `V816.0.5.0.TGCMIXM` trong fingerprint.

[Kiểm tra dữ liệu ngoại tuyến](../../../data/power-menu/README.md) · [Nguồn và đối chiếu AOSP](../../../docs/sources.md#power-menu) · [Tự build và thử trong một chu kỳ khởi động](../get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.vi.md)
