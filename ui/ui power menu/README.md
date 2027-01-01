# UI Power Menu · Menu nguồn MIUI

[UI](../README.md) · [Project](../../README.md) · [26 Global ROMs](../../data/power-menu/README.md)

| | English | Tiếng Việt |
| --- | --- | --- |
| 01 | [UI history](ui%20history/README.md) | [Lịch sử từ MIUI 12 Beta đến HyperOS 1](ui%20history/README.vi.md) |
| 02 | [Get the new power menu on unsupported devices](get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.md) | [Tự thiết kế, build, cài thử và gỡ module](get%20new%20power%20ui%20menu%20on%20unsupported%20devices/README.vi.md) |

**Which menu do you see?** The grid has airplane mode, silent mode, reboot and power off. The vertical slider puts power off above the handle and reboot below it. Seeing either design alone cannot identify a ROM.

**Máy đang dùng giao diện nào?** Menu cũ có bốn nút. Thanh trượt mới kéo lên để tắt nguồn, kéo xuống để khởi động lại. Cả 26 ROM khảo sát đều chứa tài nguyên cũ và mã dựng thanh trượt. Muốn biết giao diện dự kiến, hãy tra mã ROM đầy đủ trong [bảng đường gọi](../../data/power-menu/routes.tsv).

> [!WARNING]
> The [0.1.0 experiment](../../tools/power-menu/README.md) has never been tested on a physical phone. Android 11 hooks run in `system_server` and can cause a boot loop.
>
> Module 0.1.0 chưa thử trên điện thoại thật. Lỗi ở nhánh Android 11 có thể làm máy khởi động lặp.
