# Xiaomi 14T · Khôi phục mức CPU/GPU 3/3 cho animation bằng ADB

[English](xiaomi-14t-animation.md) · [Đối chiếu ROM 14T](../devices/xiaomi-14t.md) · [Cách phân hạng thiết bị](../framework/device-levels.md)

Hướng dẫn này dành cho **Xiaomi 14T (`degas`)** bị giản lược chuyển cảnh và có **toàn bộ giá trị `Settings.System.deviceLevelList` đúng bằng `v:1,c:2,g:2`**. Bạn sẽ đưa hai mức CPU và GPU về `3/3` như trong năm bản Global HyperOS 1 đã khảo sát. Thay đổi này áp dụng cho người dùng Android hiện tại và có thể ảnh hưởng đến nhiều thành phần cùng đọc khóa. Quy tắc tạo lại giá trị mặc định trong ROM vẫn giữ nguyên.

**Mục tiêu đầu tiên là đọc lại được `v:1,c:3,g:3` sau khi khởi động lại.** Sau đó bạn kiểm tra riêng từng hiệu ứng. Hiện chưa có phép thử đối chứng trên máy thật chạy Global `OS4.0.2.0.XNEMIXM` kèm Launcher `8.01.03.348`. Cách này cần ROM cho phép ADB ghi khóa. Bạn không cần root, mở khóa bootloader, đặt lại máy hay cài APK.

## Kết nối điện thoại

1. Tải [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Mở cửa sổ dòng lệnh trên máy tính bạn tin cậy. Dùng `adb` khi đã thêm vào PATH. Khi mở ngay trong thư mục vừa giải nén, thay `adb` bằng `.\adb.exe` trên Windows PowerShell hoặc `./adb` trên macOS và Linux.
2. Trên 14T, vào **Cài đặt → Giới thiệu điện thoại**. Chạm **Phiên bản hệ điều hành** 7 lần. Vào **Cài đặt bổ sung → Tùy chọn nhà phát triển** và bật **Gỡ lỗi USB**. Xem [hướng dẫn của Xiaomi](https://www.mi.com/global/support/faq/details/KA-503361/) và [tài liệu ADB của Android](https://developer.android.com/tools/adb).
3. Nối cáp USB, mở khóa điện thoại và xác nhận cho máy tính này gỡ lỗi. Chạy lệnh dưới đây trên máy tính.

```sh
adb devices
```

Chỉ tiếp tục khi danh sách có đúng một điện thoại ở trạng thái `device`. Với `unauthorized`, kiểm tra hộp thoại trên điện thoại. Với `offline` hoặc danh sách trống, kiểm tra kết nối và cáp truyền dữ liệu. Đừng đăng số sê-ri lên mạng.

Bạn chọn **làm thủ công** theo các bước dưới đây hoặc dùng [công cụ Python](#dùng-python). Chạy từng khối lệnh riêng. Công cụ Python tự sao lưu trước khi ghi.

## 1. Đọc và lưu giá trị gốc

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell am get-current-user
adb shell "settings --user current get system deviceLevelList"
```

Chép đủ bốn dòng kết quả vào ghi chú riêng trước khi sửa. Giữ nguyên điện thoại và người dùng Android trong suốt quá trình. Ghi thêm phiên bản Trình khởi chạy hệ thống trong phần Thông tin ứng dụng. Thử mở hai ứng dụng theo bước 3 ngay bây giờ để có mốc so sánh.

| Kết quả | Việc cần làm |
| --- | --- |
| Mã máy khác `degas`, kể cả 14T Pro (`rothko`), hoặc chưa xác định được người dùng hay bản ROM | Dừng. Hướng dẫn này chỉ dành cho 14T. |
| Đúng `v:1,c:2,g:2` | Lưu giá trị gốc rồi làm tiếp. |
| Đúng `v:1,c:3,g:3` | Dừng. Máy đã ở mức cao của cơ chế cũ. Bỏ qua cả bước hoàn tác. |
| `null`, trống, lỗi, mức khác hoặc nhiều mục | Dừng và giữ nguyên toàn bộ chuỗi. |

**Tại sao phải dừng?** Lệnh `put` thay toàn bộ chuỗi. Với danh sách `v:1,c:2,g:2;v:2,c:3,g:3`, ghi đè bằng một mục sẽ làm mất mục phiên bản 2. Trong `v:1,c:3,g:3`, `v` là phiên bản mục, `c` là mức CPU, `g` là mức GPU. Dùng dấu phẩy giữa các trường. `v` không biểu thị RAM. [Cả 10 bản MiuiBooster](../../data/roms/locations.tsv) đều chấp nhận các mức `c` và `g` từ 1 đến 3.

## 2. Ghi 3/3 và đọc lại ngay

Chỉ chạy khi bạn vừa xác nhận máy có duy nhất mục `2/2` ở bước 1. Giữ dấu ngoặc kép để PowerShell chuyển nguyên câu lệnh chứa dấu phẩy cho điện thoại. Bạn chỉ sửa bảng **System** của người dùng hiện tại. Giữ nguyên Global, Secure, tỉ lệ hoạt ảnh và các thuộc tính hệ thống.

```sh
adb shell "settings --user current put system deviceLevelList v:1,c:3,g:3"
adb shell "settings --user current get system deviceLevelList"
```

Dòng cuối phải trả về **`v:1,c:3,g:3`**. Lệnh `put` chạy xong không in gì vẫn chưa đủ để kết luận. Gặp `SecurityException`, `Permission denial`, lỗi quyền ghi hoặc kết quả khác dự kiến thì dừng và đọc lại. Đừng cấp thêm quyền cho ứng dụng lạ, xóa dữ liệu Launcher hoặc ép ghi lại mỗi lần khởi động.

**ADB nhận máy nhưng không ghi được?** ROM vẫn có thể chặn quyền ghi bảng System. [Một báo cáo trên Redmi Note 9](https://github.com/shamanec/GADS/issues/284) đề cập tùy chọn riêng **Gỡ lỗi USB (Cài đặt bảo mật)** khi sửa khóa xoay màn hình. Báo cáo đó chưa kiểm chứng trường hợp 14T và khóa này. Cứ để các quyền bổ sung ở trạng thái tắt. Khi bị từ chối, ghi lại nguyên văn lỗi và phiên bản ROM.

## 3. Khởi động lại và so sánh

Lưu công việc đang mở, khởi động lại điện thoại bình thường, mở khóa rồi kết nối lại ADB. Kiểm tra đúng người dùng ở bước 1.

```sh
adb shell am get-current-user
adb shell "settings --user current get system deviceLevelList"
```

Lặp lại cùng một thao tác trước và sau khi sửa. Mở trước hai ứng dụng mỗi ứng dụng một lần. Từ màn hình chính, mở A bằng biểu tượng, vuốt về Home rồi mở B ngay khi A còn đang thu nhỏ. Lặp lại 5 lần. Giữ nguyên chế độ điều hướng, tốc độ hoạt ảnh, tần số quét, chế độ tiết kiệm pin và phiên bản Launcher. Ghi riêng **A có thu về đúng biểu tượng không** và **B có mở mượt khi A chưa đóng xong không**.

| Sau khi khởi động lại | Kết luận |
| --- | --- |
| Vẫn `3/3` và chuyển cảnh cải thiện qua nhiều lần thử | Máy giữ giá trị mới. Bạn có thể hoàn tác về `2/2` rồi thử lại để kiểm tra mức độ ảnh hưởng. |
| Vẫn `3/3` nhưng giao diện không đổi | Đã ghi thành công. [Điều kiện khác trong Launcher](../launcher/catalog.md) vẫn có thể giữ nguyên kiểu chuyển cảnh. |
| Cùng người dùng nhưng trở về `2/2` | Máy không giữ giá trị mới. Ghi lại bản ROM và hai lần đọc. Chừng đó chưa xác định được tiến trình nào đã ghi lại. |
| Khác người dùng, lỗi hoặc danh sách lạ | Dừng và kiểm tra lại hồ sơ người dùng cùng bản sao lưu. |

Khi HyperOS 4 vẫn giữ `3/3` nhưng chuyển cảnh không đổi, bạn có thể đọc thêm hai thuộc tính sau.

```sh
adb shell getprop ro.product.cpulevel
adb shell getprop ro.product.gpulevel
```

Trong [hàm đọc mức của MiuiBooster trên HyperOS 4](../framework/device-levels.md), giá trị không âm được ưu tiên cho thành phần tương ứng. Dòng trống nghĩa là lệnh không trả về mức ghi đè cụ thể. Launcher vẫn còn các điều kiện khác.

## 4. Hoàn tác khi đã sửa thủ công

Chỉ chạy khi **chính bạn đã đổi từ `v:1,c:2,g:2` ở bước 2** và sau khi chạy lại các lệnh ở bước 1, bạn xác nhận đúng máy, bản ROM, người dùng và giá trị hiện tại vẫn là `v:1,c:3,g:3`. Máy đã về `2/2` thì bỏ qua. Xóa khóa sẽ khiến hệ thống đi theo nhánh khởi tạo khác.

```sh
adb shell "settings --user current put system deviceLevelList v:1,c:2,g:2"
adb shell "settings --user current get system deviceLevelList"
```

Xác nhận `v:1,c:2,g:2` ngay sau khi ghi và sau một lần khởi động lại. Khi làm xong, tắt Gỡ lỗi USB và thu hồi quyền gỡ lỗi đã cấp khi không còn dùng.

## Dùng Python

Đây là cách thay cho các bước ghi thủ công. Dùng [degas_level.py](../../tools/degas_level.py) với Python 3.11 trở lên và `adb` trong PATH. Chạy từ thư mục gốc của repo. Mặc định công cụ chỉ đọc. Giữ cùng cách kết nối USB ở mọi bước.

```sh
python3 tools/degas_level.py status
```

Khi giá trị gốc khớp bước 1, chạy lệnh dưới một lần. Công cụ lưu và kiểm tra `work/degas-before.json` trước khi ghi. Tệp này gắn với mã băm của số sê-ri ADB, người dùng và bản ROM. Giữ tệp riêng tư. Công cụ dừng khi bản sao không khớp. Với điện thoại khác, dùng cùng một đường dẫn riêng như `--backup work/another-14t.json` ở mọi bước.

```sh
python3 tools/degas_level.py apply
```

Tự khởi động lại điện thoại, kiểm tra giá trị đã lưu bằng lệnh sau rồi thử chuyển cảnh như bước 3.

```sh
python3 tools/degas_level.py verify
```

Khi cần hoàn tác bằng đúng bản sao lưu, chạy riêng lệnh dưới đây. Sau đó khởi động lại và dùng `status` để xác nhận `2/2`.

```sh
python3 tools/degas_level.py restore
```

Công cụ không tự khởi động lại điện thoại. Gặp lỗi thì đọc `status` trước khi quyết định bước tiếp theo. [Các bài kiểm thử](../../tests/test_degas_level.py) dùng ADB mô phỏng, chưa xác nhận quyền ghi hoặc thay đổi giao diện trên máy thật.

## Vì sao có hiệu ứng thay đổi và có hiệu ứng vẫn thiếu?

- [Dữ liệu ROM Global của 14T](../devices/xiaomi-14t.md) cho thấy ngoại lệ `degas` biến mất giữa hai mẫu `OS1.0.8.0.UNEMIXM` và `OS2.0.2.0.VNEMIXM`. Các mẫu sau tạo lại khóa bị thiếu ở mức `2/2`. Một mục `3/3` hợp lệ đã lưu có thể được giữ lại. Kiểm tra lại sau OTA hoặc sau khi đặt lại máy.
- Trên Launcher `5.39.31.10335` đi kèm ROM, nâng cả hai trường khiến mức thấp hơn sau quy đổi tăng từ 1 lên 2. Trong nhánh đã phân tích, `isUseSimpleAnim()` đổi từ true sang false khi không có điều kiện ghi đè.
- Trên HyperOS 4 Global, đường đọc cũ vẫn còn. MiuiBooster cũng kiểm tra `ro.product.cpulevel` và `ro.product.gpulevel`. Lệnh trên giữ nguyên Computility V1 `4/4` và mức thiết bị V2 `2` trong mẫu ROM. Đa nhiệm xếp chồng trên Launcher 348 yêu cầu V2 ≥ 3. Lệnh này không bật [Kết cấu nâng cao](../devices/advanced-textures.md) hay Soft Glass.
- [Một người dùng 14T](https://www.reddit.com/r/HyperOS/comments/1q8g0v3/) cho biết sửa Global trước không có tác dụng, sau khi sửa System thì chuyển cảnh đỡ giật. [Người khác](https://www.reddit.com/r/Xiaomi/comments/1rgmfsp/) mở ứng dụng liên tiếp mượt hơn nhưng vẫn thiếu hiệu ứng biểu tượng. Cả hai báo cáo đều thiếu phép thử đối chứng. Xem [nguồn lệnh và tài liệu kỹ thuật](../sources.md#adb-and-the-14t-workaround).
