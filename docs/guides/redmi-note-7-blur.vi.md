# Redmi Note 7 Global · Khôi phục nền mờ của Trung tâm điều khiển trên MIUI 12.5

[English](redmi-note-7-blur.md) · [Phân tích SystemUI](../devices/redmi-note-7.md) · [Bảng thử tương tác tiếng Việt](../../reports/vi/Redmi-Note-7-Global-Control-Center.html)

Hướng dẫn này dành cho **Redmi Note 7 Global (`lavender`), MIUI `V12.5.1.0.QFGMIXM`, Android 10**. Khi kéo hết Trung tâm điều khiển, bạn chỉ thấy nền xám đặc. Bảng thông báo cũng có thể gặp tình trạng này.

**Chỉ cần thử đổi `v:1,c:2,g:1` thành `v:1,c:2,g:2`.** Bạn giữ nguyên mức CPU và nâng mức GPU từ 1 lên 2. Trong mã SystemUI của bản ROM này, cả hai bảng đều chuyển sang nhánh yêu cầu làm mờ nền (blur). Kết quả đến từ phân tích ROM và chạy lại các lệnh Dalvik. Chưa có phép thử đối chứng trên điện thoại thật để xác nhận hình ảnh hiển thị hay quyền ghi.

## Trước khi sửa

- Kiểm tra **Cài đặt → Giới thiệu điện thoại**. Đối chiếu đủ **12.5.1.0 (QFGMIXM)** và **Android 10**. Dùng tài khoản chủ máy ở không gian chính. Dừng khi khác bản, dùng ROM tùy biến, Không gian thứ hai hoặc SystemUI đã sửa. Chưa xác minh Android 11 và các bản MIUI khác.
- Mở một ảnh nhiều màu, có đường nét rõ. Giữ nguyên ảnh, chủ đề và kiểu Trung tâm điều khiển trong suốt phép thử. Với kiểu mới, lần lượt kéo từ mép trên bên phải và bên trái. Ghi lại nền từng bảng khi mở hết. Nền mờ vẫn hiện các mảng màu của ảnh, nền xám đặc che kín ảnh. Nền trong suốt mà chi tiết vẫn sắc nét cũng khác blur.
- Chọn **một** trong hai cách bên dưới. Bạn không cần tải ROM, flash máy, root hay mở khóa bootloader. Khóa này dùng chung cho nhiều thành phần. Thay đổi mức GPU còn có thể ảnh hưởng đến hiệu ứng khác.

### Đọc đúng giá trị rồi mới quyết định

Hai cách đều sửa `deviceLevelList` trong bảng **System**. Hãy lưu riêng phiên bản ROM và **toàn bộ chuỗi ban đầu** trước khi ghi. Lệnh ghi thay cả chuỗi.

| Giá trị đang lưu | Việc cần làm |
| --- | --- |
| Đúng một mục `v:1,c:2,g:1` | Tiếp tục khi bạn đã lưu giá trị gốc và thấy nền xám. |
| `v:1,c:2,g:2` hoặc `v:1,c:3,g:3` | Dừng. Mức GPU đã qua điều kiện này. Sau khi khởi động lại, nền vẫn xám thì cần kiểm tra thêm SystemUI và cơ chế hiển thị. |
| `null`, trống, lỗi, nhiều mục ngăn bằng dấu chấm phẩy hoặc bất kỳ giá trị nào khác | Dừng. Giữ nguyên khóa để tránh mất dữ liệu. Mức mặc định suy ra từ ROM chưa cho biết máy đang lưu gì. |

## Cách A · Dùng ADB trên máy tính

### 1. Kết nối và sao lưu

Tải [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Trên điện thoại, chạm 7 lần vào **Phiên bản MIUI** trong phần thông tin máy rồi vào **Cài đặt bổ sung → Tùy chọn nhà phát triển → Gỡ lỗi USB**. [Xiaomi hướng dẫn bật gỡ lỗi tại đây](https://www.mi.com/vn/support/article/KA-23100/).

Nối cáp dữ liệu và chỉ cho phép gỡ lỗi trên máy tính bạn tin cậy. Mở cửa sổ lệnh trong thư mục Platform-Tools. Khi `adb` chưa có trong PATH, thay `adb` bằng `.\adb.exe` trên Windows PowerShell hoặc `./adb` trên macOS và Linux.

```sh
adb devices
```

Chỉ tiếp tục khi có đúng một máy ở trạng thái `device`. Với `unauthorized`, mở khóa máy và kiểm tra hộp thoại cấp quyền. Giữ số sê-ri ở chế độ riêng tư.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell getprop ro.build.version.sdk
adb shell am get-current-user
adb shell "settings --user 0 get system deviceLevelList"
```

Lưu cả năm kết quả. Đối chiếu lần lượt với `lavender`, `V12.5.1.0.QFGMIXM`, `29`, `0` và `v:1,c:2,g:1`. **Dừng khi bất kỳ dòng nào khác.** Số `0` chỉ người dùng Android chính.

### 2. Đổi riêng mức GPU

Chạy khối này một lần. Giữ nguyên dấu ngoặc kép.

```sh
adb shell "settings --user 0 put system deviceLevelList v:1,c:2,g:2"
adb shell "settings --user 0 get system deviceLevelList"
```

Dòng cuối phải trả về `v:1,c:2,g:2`. Khi gặp `SecurityException`, `Permission denial` hoặc kết quả khác dự kiến, dừng và đọc lại khóa. Đừng ép ghi, xóa khóa hoặc cấp thêm quyền cho ứng dụng lạ.

### 3. Khởi động lại và kiểm tra

Lưu công việc, khởi động lại điện thoại bình thường rồi mở khóa. SystemUI lưu mức GPU vào `sGpu` khi khởi tạo lớp nên thay đổi trong Settings chưa chắc có hiệu lực ngay. Đọc lại sau khi máy khởi động xong.

```sh
adb shell am get-current-user
adb shell "settings --user 0 get system deviceLevelList"
```

Xác nhận `0` và `v:1,c:2,g:2`. Kéo từng bảng trên cùng ảnh đã dùng ban đầu và so sánh theo bảng cuối bài.

### 4. Hoàn tác bằng ADB

Chỉ thực hiện khi chính bạn đã sửa ở bước 2. Chạy lại năm lệnh đọc ở bước 1. Xác nhận đúng điện thoại, ROM, người dùng, bản sao gốc là `v:1,c:2,g:1` và giá trị hiện tại vẫn đúng bằng giá trị bạn vừa ghi. Máy đã về `2/1` thì bỏ qua. Gặp chuỗi khác thì dừng.

```sh
adb shell "settings --user 0 put system deviceLevelList v:1,c:2,g:1"
adb shell "settings --user 0 get system deviceLevelList"
```

Xác nhận `v:1,c:2,g:1` ngay sau khi ghi và sau một lần khởi động lại. So sánh lại cả hai bảng. Khi xong, tắt gỡ lỗi USB và thu hồi quyền gỡ lỗi cho máy tính khi không còn dùng.

## Cách B · Dùng SetEdit trên điện thoại

Dùng cách này khi bạn đã có bản SetEdit đáng tin cậy và ứng dụng được phép sửa bảng System. [Hướng dẫn cộng đồng năm 2021](https://xiaomiui.net/miui-12-miui-12-5-missing-gaussian-blur-on-control-center-290/) dùng `3/3`. Các bước dưới đây chỉ thay đổi mức GPU.

1. Chọn **System Table**. Tìm chính xác `deviceLevelList`. Lưu lại toàn bộ giá trị và đối chiếu bảng đầu bài. Thiếu khóa thì dừng, đừng tạo mới.
2. Chỉ khi giá trị gốc đúng bằng `v:1,c:2,g:1`, chọn **Edit Value**, nhập `v:1,c:2,g:2` rồi chọn **Save Changes**. Dừng khi bị từ chối quyền ghi.
3. Mở lại mục đó để kiểm tra, khởi động lại điện thoại rồi đọc lại lần nữa. Thử cả hai bảng trên cùng ảnh.
4. **Hoàn tác** trên cùng máy, bản ROM và người dùng. Khi giá trị vẫn đúng bằng giá trị bạn vừa ghi, dùng **Edit Value** để trả về bản sao gốc `v:1,c:2,g:1`, lưu, khởi động lại và kiểm tra.

## Đọc kết quả

| Sau khi khởi động lại | Kết luận |
| --- | --- |
| Giữ `2/2` và thấy nền mờ | Ghi riêng kết quả từng bảng. Hoàn tác về `2/1` rồi thử lại giúp kiểm tra tác động của thay đổi. |
| Giữ `2/2` nhưng một hoặc cả hai bảng vẫn xám | Máy đã lưu khóa. Kiểm tra lại phiên bản SystemUI, chủ đề và kiểu bảng. Tăng tiếp lên `3/3` vẫn đi cùng nhánh ở hai hàm đã phân tích. |
| Trở về `2/1` | Thay đổi không được giữ lại. Hai lần đọc chưa cho biết thành phần nào đã ghi lại khóa. |
| Gặp lỗi, chuỗi khác hoặc chuyển người dùng | Dừng và đối chiếu bản sao trước khi sửa tiếp. |

**Vì sao mẹo `3/3` cũng tác động đến blur?** Trong `v:1,c:3,g:3`, `v` là phiên bản bản ghi, `c` là mức CPU và `g` là mức GPU. Cả `g:2` lẫn `g:3` đều vượt qua phép kiểm tra GPU thấp. `v:1,c:3,g:1` vẫn cho nền xám. Viết nguyên văn `v1;c3;g3` sai cú pháp và khiến MiuiBooster dựng lại `2/1` trong phép thử. [Xem kết quả chạy lại cả hai bảng](../../data/software-tier-gates/lavender/branches.tsv).
