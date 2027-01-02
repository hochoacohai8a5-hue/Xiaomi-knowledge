# Redmi Note 12 4G • Vì sao cửa sổ mở từ icon nhưng lại thu về nơi khác?

[English](tapas.md) · [Software Tier Gates](README.md) · [Dữ liệu và cách kiểm chứng](../../data/software-tier-gates/tapas/README.md) · [Animation](animation.md)

**Ngày 02/01/2027.** Máy thử duy nhất là Redmi Note 12 4G (`tapas`) 4 GB RAM, 128 GB lưu trữ, Snapdragon 685, Global OS2.0.208.0.VMTMIXM, Android 15, API 35. Máy dùng HyperUnlocked, điều hướng cử chỉ, Launcher hệ thống và người dùng 0. Cả khi cài MiuiHome của Xiaomi 14T, log vẫn được ghi trên Redmi. Các thiết bị khác chỉ cung cấp mẫu phần mềm để đối chiếu.

**Kết quả.** Đã khôi phục hiệu ứng icon bay vào vị trí lúc mở khóa trên 11727. Trên 11770, can thiệp riêng vào hình học giúp mở app từ icon. Còn bốn lượt vuốt muộn ở `pace` mất đích icon. Riêng `multi` từng khiến người thử không thoát được app khi chuyển nhanh A → B → C. Không dùng cấu hình này hằng ngày. Kho không phát hành APK thử nghiệm. [Tự build và triển khai bằng Tapas Kitchen](../../tools/tapas-kitchen/README.vi.md) với bốn profile rút gọn. Mã mới chưa chạy trên điện thoại thật.

## Từ SystemUI đến ba cách xếp hạng trong Launcher

Người thử xác nhận bật **Screenshot Blur**. Ảnh chụp cho thấy nền mờ, mất nền tối sau thông báo và nhiều ô chưa kích hoạt. Nội dung thông báo, biểu tượng và các ô xanh vẫn hiện. Người thử mô tả nền mờ tĩnh. Ảnh tĩnh không xác định được nền có cập nhật theo thời gian thực hay nguyên nhân mất nền từng ô. Chưa có phép thử đối chứng tắt tùy chọn này. Ảnh task dùng trong chuyển cảnh Launcher là cơ chế riêng.

| Đầu vào | ROM tapas 208 gốc | [Máy đang chạy](../../data/software-tier-gates/tapas/inputs.tsv) |
| --- | --- | --- |
| `ro.config.low_ram.threshold_gb` | 8 | 0 |
| `ro.config.low_ram.middle.threshold_gb` | Không thấy trong các tệp đã đọc | 0 |
| `persist.sys.hyper_transition` / `_v` | true / 2 | true / 3 |
| Thuộc tính CPU / GPU của Computility | 1 / 1 | 6 / 6 |
| Mức do Launcher báo | Xem [dữ liệu ROM](../../data/software-tier-gates/tapas/roms.json) | `sDeviceLevel=1`, CPU/GPU 2/2, Folme 2, Computility 6 (2025) |

Phiên bản HyperUnlocked trên máy chưa được xác nhận. [Tệp cấu hình tham chiếu](https://github.com/ukriu/HyperUnlocked/blob/cec73a281ebca9b52badbbe15f8847b240e725b5/module/all.prop) chỉ dùng để đối chiếu. `animate_settings_status=null` chưa đủ kết luận animation đã tắt. `miui_home_animation_rate=0` là khóa khác. Mức 1 theo RAM đủ kích hoạt điều kiện Low, dù hai ngưỡng thuộc tính đã về 0. Log không cho thấy máy cạn RAM.

## Diễn biến trên MiuiHome 11727

Đọc [các mốc đã lọc](../../data/software-tier-gates/tapas/trace.tsv) theo từng giai đoạn. Khối đầu do script chuyển log sang tiếng Việt. Các mốc sau ghi theo PID và nhãn của tiến trình.

1. **00:41, mở khóa về Home.** `UnlockAnimationStateMachine.setPrepare` xét hai lần, cờ hiển thị riêng đúng nhưng điều kiện tổng sai. `onUserPresent` đến sau. Trong `Launcher.shouldShowUserPresentAnimation`, +0x04 xét Low/Lite/Special và +0x0a xét tốc độ. Mức 2 chặn hiệu ứng. Home còn phải sẵn sàng, ngoài chế độ chỉnh sửa và đúng trạng thái cửa sổ. Cả `prepairUserPersentAnimation` và `showPresent` đều kiểm tra. Mã Fly vẫn nằm trong APK. Hiệu ứng này khác [chuyển động hình nền khóa](../animation-history/animation-viewpoint.vi.md).
2. **Chạm B khi A đang thu nhỏ.** Lúc 00:41:26.840 có `Icon click another App.`, hủy spring và kết thúc trực tiếp. Đến .898 Fast Launch mới bị từ chối, .932 tạo `WindowElement` thường. Khi chạm lại đúng View của A, `HomeState.onIconClick` còn đường đảo chiều. Khi chạm icon khác, `launchIconView` xét callback ở +0x28, yêu cầu hủy tại +0x4d hoặc +0x61 và có thể yêu cầu mở B trực tiếp tại +0x72. `onLauncherStartActivity` xét Fast Launch sau đó. B mở ngay chưa đủ chứng minh dùng Fast Launch.
3. **09:37, phạm vi Vector.** Giao diện quản lý không hiện Launcher. `dev.xk.tapasmotion` đã bật nhưng danh sách phạm vi trống. Sau khi thêm `com.miui.home/0` bằng Vector CLI, kiểm tra lại và khởi động lại Home, PID 17475 báo `FAST allowed=true` và `FLY allowed=true`. Người thử xác nhận nhìn thấy Fly. Chế độ `native` của module đã can thiệp các điều kiện này.
4. **09:40–09:43, thử parallel.** Tapas Motion 1.0.0-lab tạm bỏ tham chiếu hiện hành để B tiếp quản, giữ A để quan sát. Cả [9 lượt](../../data/software-tier-gates/tapas/parallel.tsv) đều có mẫu hai đối tượng đang chạy. Mốc đầu tiên sau probe cách 51–182 ms. Đây là thời điểm lấy mẫu, không đo thời lượng hai cửa sổ cùng hiện. Video riêng ở giây 3,011 và 9,248 còn icon cũ phía trên cửa sổ tiếp theo. Khung 6,354 cũng thuộc cùng phiên. Người thử chủ động force-stop Home. PID 4436 trở lại `native` với hai cảnh báo caller tùy chọn và trạng thái READY. Không có căn cứ kết luận Launcher tự crash.

## Sáu ROM Global, hai cách bàn giao cửa sổ

| Thiết bị | Bản Global | Ngày build UTC | MiuiHome 5.39.40 | Có nhánh quản lý phần tử cũ |
| --- | --- | --- | --- | --- |
| Xiaomi 14 · houji | OS2.0.205.0.VNCMIXM | 16/10/2025 | 11674 | Có |
| Redmi Note 12 4G · tapas | OS2.0.203.0.VMTMIXM | 06/11/2025 | 11707 | Không |
| tapas | OS2.0.204.0.VMTMIXM | 17/12/2025 | 11718 | Không |
| Xiaomi 14T · degas | OS2.0.208.0.VNEMIXM | 17/12/2025 | 11770 | Có |
| tapas | OS2.0.208.0.VMTMIXM | 20/07/2026 | 11727 | Không |
| tapas | OS2.0.210.0.VMTMIXM | 22/10/2026 | 11727 | Không |

Cùng ngày 17/12/2025, 11718 và 11770 có cách quản lý khác nhau. Hai APK 11727 trùng từng byte. Module thử khóa theo đúng ROM 208 nên vẫn loại 210. Sáu bản đều đặt phiên bản chuyển cảnh 2 trong product. Cả 2 và 3 đều qua kiểm tra ≥2 của `WindowTransitionCallbackHelper.isHyperTransitionSupport`.

- [Các vị trí DEX](../../data/software-tier-gates/tapas/handoff.tsv) cho thấy hai APK Xiaomi 14 và 14T có `ENABLE_MUTI_WINDOWELEMENT`, đúng chính tả trong mã. `StateManager.<clinit>` tính cờ một lần theo `!isUseSimpleAnim() && !isLowLevelOrLiteDevice()`. Mỗi lần chuyển còn điều kiện riêng.
- Với hai icon khác nhau đủ điều kiện, `launchIconView` lưu yêu cầu B, rồi `StateManager.cancelAnim` quyết định hủy đầy đủ hay chỉ hủy chuyển động surface. `cancelSurfaceAnimOnly` có thể tắt listener cũ, chuyển ảnh task cho icon nổi và sắp xếp kết thúc surface theo giao dịch View, kèm timeout.
- `setToOld` đưa phần tử cũ vào `windowElementOldList`. Launcher có mã tái sử dụng và sắp lại lớp. Hình A thu nhỏ vẫn có thể hiện sau khi surface thật đã kết thúc. Hai spring cùng chạy chưa chứng minh đúng thứ tự vẽ, quyền giữ buffer hoặc thời điểm dọn.
- Bốn APK Redmi đều thiếu nhóm khai báo này. Thử nghiệm 11727 bỏ qua hủy A mà không tái tạo đầy đủ việc bàn giao. Muốn quy một khung hình lỗi cho lớp cụ thể cần trace các layer.

## Thử MiuiHome 14T trên nền Redmi

Hai lần sao lưu đầu dừng trước khi thay Launcher. Lần đầu không đọc được archive. Lần sau giả định sai rằng có thư mục `databases`. Home lúc đó vẫn là 11727. Quy trình sửa chỉ lấy các đường dẫn tồn tại, tạo archive tạm rồi kiểm tra bản tải về. Người thử xác nhận đã cài 11770 dưới dạng cập nhật. Chưa có thử nghiệm khôi phục dữ liệu toàn phần.

Trước khi bật hook riêng, cửa sổ chỉ zoom hoặc mờ dần quanh tâm. [Mười vị trí rẽ nhánh trên mỗi APK](../../data/software-tier-gates/tapas/geometry.tsv) giải thích vì sao. Bốn hàm đầu thuộc `WindowAnimParamsProvider`. Độ lệch hex tính theo đơn vị 16 bit.

| Hàm | 11727 | 11770 |
| --- | --- | --- |
| `getOpeningWindowsAnimParams` | 74, 98, 140 | 85, A9, 151 |
| `getQuickOpeningWindowsAnimParams` | 68, 7A, FC | 54, 66, EB |
| `getOpeningWindowsFromElementAnimParams` | 6B, 86 | 6B, 86 |
| `getClosingShortcutIcon` | 1D | 1D |
| `NavStubView.findClosingShortcutIcon` | 0B | 0B |

11727 gọi `isUseSimpleOpenCloseAnim` ở cả mười vị trí. 11770 xét Low/Lite ở chín vị trí và thêm Special ở vị trí cuối. Khi bị chặn, Launcher có đường mở từ 92% quanh tâm hoặc bỏ tra icon khi đóng. `simple=false` theo Folme và `low=true` vẫn cùng tồn tại.

| Phiên 11770 | Điều quan sát được |
| --- | --- |
| 12:03 · PID 17187 | Sáu lượt mở có khung đầu 172 × 172 px, có View và `ignoreIcon=false`. Fly qua kiểm tra. Thiếu READY để gắn chính xác profile. |
| 12:04 · PID 21222 · v1.1 multi | Cờ multi và hook Fast đều bật. Người thử chỉ thấy tốc độ bất thường ở đây và có lúc không thoát được app khi chuyển nhanh A → B → C. Đoạn log kết thúc tại READY. |
| 12:21 · PID 13192 · v1.2 pace | Không ép Fast và multi. Chỉnh tham số spring nhưng vẫn mất đích bốn lần. |
| 12:31 · PID 23052 · v1.2 pair | Đã bật cờ multi, không ép Fast. Vẫn có từ chối Low/Lite. Cả hai lượt dock đều tìm được đích. Mốc xét Fast lần sau cách lần tìm đích A 1.059 ms. Không xác nhận hai cửa sổ cùng hiển thị. Script thử 25 giây đã bắt đầu trở về icon nhưng thiếu READY cuối. |

Bản multi 1.1 thay đổi đồng thời Fast Launch, ActivityOptions, độ trong suốt và xử lý nhiều phần tử. Trên 11770, phần tử Fast có thể bỏ qua một kiểm tra surface của đường thường. Đây là hướng điều tra sự cố kẹt. Việc khởi động lại SystemUI giúp thoát kẹt theo lời người thử chưa xác định được thành phần gây lỗi.

## Diễn giải 18 lượt đóng

[Bảng thời gian và ID của từng lượt](../../data/software-tier-gates/tapas/events.tsv)

Thời gian trong bảng tính từ dòng `PACE OPEN_FROM_HOME` tới `ICON_CLOSE_NAV`. Hai dòng này đánh dấu lúc thiết lập spring mở và lúc đã tìm xong icon đóng. Chúng không đo lúc ngón tay chạm, thời điểm app vẽ xong hay thời lượng thực của chuyển cảnh. Mỗi nhóm bắt đầu bằng một dòng `ICON_OPEN`. Các lần đảo chiều tiếp theo cùng nhóm thiếu dòng `ICON_OPEN` mới.

| Nhóm | Profile | Tâm icon khi mở (x, y) | Khoảng cách hai mốc (ms) | ID spring mở → đóng | target | Y suy ra (px) |
|---|---|---|---|---|---|---|
| 1 | pace | 416, 1644 | 1295 | 29608976 → 86692270 | false | 800 |
| 2 | pace | 416, 1644 | 1179 | 201212621 → 205102269 | false | 800 |
| 3 | pace | 416, 1641 | 553, 329, 268, 257, 263, 272 | cùng 31476905 | true × 6 | 1641 |
| 4 | pace | 671, 1391 | 1611 | 27010588 → 84994413 | false | 800 |
| 5 | pace | 668, 1387 | 506, 377, 325, 298, 338, 346 | cùng 180686396 | true × 6 | 1387 |
| 6 | pace | 416, 1644 | 1347 | 66449889 → 187550453 | false | 800 |
| 7 | pair | 159, 2122 | 424 | cùng 41716720 | true | 2122 |
| 8 | pair | 416, 2125 | 1653 | 252841258 → 211026282 | true | 2122 |

Hai nhóm 3 và 5 cho tổng cộng 12 lần trả về true, nhưng chỉ có hai chuỗi theo lần mở ban đầu. Việc cùng vị trí trên trang Home vừa có true vừa có false phù hợp với tác động của trạng thái lúc vuốt. Chưa biết tên hai app nên không thể xác nhận mỗi vị trí luôn thuộc cùng một component.

Người thử xác nhận hai icon dock là Google Phone và Google Messages. Log không gắn tên app với từng cột. Nhóm 8 trực tiếp bác bỏ quy tắc “đổi ID spring thì mất icon”. So sánh dock với trang Home còn lẫn khác biệt app, thời điểm, profile và PID. Chưa có chứng cứ để kết luận dock luôn đúng hay `pair` đã chữa lỗi.

Ở phiên 12:03, một mốc tìm đích thành công cách một mốc mở 7,467 giây trong cùng PID. Không có đủ thông tin task để coi hai mốc này là một cặp đã xác minh.

## Đọc chính xác mốc mà TapasMotion v1.2 ghi

Trong `Motion.java`, mục cuối của `icons()` là `NavStubView.findClosingShortcutIcon(ClosingAppInfo)`. `route()` gắn nhãn `ICON_CLOSE_NAV` và `iconTrace()` ghi kết quả của phép thử `result != null`. Lỗi ném ra ngoài sẽ ghi `error`. Bản thân MiuiHome vẫn có thể bắt lỗi nội bộ rồi trả về null.

- `target=true` có nghĩa hàm trả về một đối tượng `LaunchAppAndBackHomeAnimTarget`. Chỉ riêng cờ này chưa xác định icon có đúng ứng dụng hay khung hình có được hiển thị. Tọa độ đối chiếu cho thêm bằng chứng.
- `target=false` có nghĩa hàm này trả về null. Cửa sổ ứng dụng vẫn có thể được điều khiển, thu nhỏ và kết thúc. Cờ này không đo tình trạng SurfaceControl, WM Shell hay bộ nhớ.
- `bypass=1` ghi một lần hook trả false cho `isLowLevelOrLiteDevice()` trong phạm vi lời gọi. Cả hai kết quả đều có 1. Bản 11770 kiểm tra tiếp cờ tĩnh `isSpecialDeviceUsingLowLevelAnim()`. Thành công và thất bại trong cùng PID khiến cờ tĩnh đó không giải thích được sự thay đổi.
- `id` là `System.identityHashCode` của `RectFSpringAnim`. Chỉ so trong cùng tiến trình. Các giá trị trùng nhau liên tiếp phù hợp với tái sử dụng spring. Nó không định danh app, task hay view.
- `pace` và `pair` đều báo `fastHook=false`. Trong lượt dock còn có `FastLaunchUtils: isLowLevelOrLiteDevice`. Không dùng kết quả này làm bằng chứng Fast Launch đã được mở hay hai cửa sổ chồng hình thành công.

## Thứ tự quyết định trong hai APK

Các offset sau là hệ 16, tính theo đơn vị 16 bit từ đầu dãy lệnh từng phương thức. Chỉ xét vuốt app toàn màn hình dọc về Home.

| Bước | MiuiHome 11727 | MiuiHome 11770 |
|---|---|---|
| Chọn task | `onPointerEvent` gọi `getRunningTaskForGesture(ZZ)` tại +0xb1 | Thêm `startRecentsAnimationPre` và `checkRunningTaskValidity`. Khi `isPre()` đúng, bỏ lượt đọc mới trong hàm kiểm tra. Khi sai, gọi lại tại +0x1e |
| Lấy component | `initRunningTaskRelativeInfo` đọc `baseActivity` tại +0x32 | Đường thường đọc cùng trường tại +0x55. Thêm phương án dùng package và user của Fast Launch khi task không hợp lệ và Fast Launch hoạt động |
| Gọi tìm đích | `startAppToHomeAnim()` gọi `findClosingAnimTarget(false)` tại +0x08 | `performAppToHome()` truyền null. `startAppToHomeAnim(target)` gọi `findBackAnimTarget` tại +0x07. Giá trị null dẫn đến cùng hàm tìm đích |
| Kiểm tra cấu hình ở `findClosingShortcutIcon` +0x0b | `isUseSimpleOpenCloseAnim()` | `isLowLevelOrLiteDeviceOrSpecialDevice()` |
| Tra icon tại +0x43 | `CloseShortcutIconUtils.getCloseShortcutIcon(component,user,launcher)` | Cùng lời gọi và logic tra icon |
| Cập nhật chuyển động | `WindowElement.animTo` chuyển cho `WindowAnimImplementorDispatcher`. Nhánh local kiểm tra `isRunningAndNotRequestEndOrCancel`. Tham số dùng `SpringParamsProvider` | `WindowElement.animTo` kiểm tra `isRunning()` tại +0x5c. Gọi `runningAnimUpdate` tại +0x62 hoặc `animResetReady` tại +0x66. `RectFSpringAnim` tính tham số trực tiếp |

**Điểm tách theo thời gian đã tìm được trong mã.** Khi không dùng Fast Launch, `StateManager.notHasHome()` phụ thuộc `windowElement.isReusefulOpeningAnimRunning()`. Điều kiện gồm `hasRecentTransition`, spring đang chạy và loại chuyển động đang mở. Cả hai APK chuyển giá trị phủ định của `notHasHome()` vào `RecentsModel.getRunningTaskForGesture(containHome, true)`. Khi `containHome=false`, Launcher loại Home khỏi danh sách ứng viên. Khi `containHome=true`, Home được phép ở lại. Cả hai vẫn lọc các task không thích hợp khác. Cho phép Home ở lại không đảm bảo Home sẽ được chọn.

Riêng 11770, `onTouchEvent` có thể gọi `startRecentsAnimationPre()` lúc nhận sự kiện nhấn. Ngay đầu hàm, có `WindowElement` thì bỏ qua chuẩn bị trước. Khi hết phần tử đó, hàm mới đi tiếp qua các kiểm tra về chia màn hình, thao tác nhầm, thanh cử chỉ, task và trạng thái Recents. Nếu thành công, nó lưu task và gọi `setPre(true)`. Kiểm tra phía sau có thể sử dụng kết quả đã lưu. Đây là khác biệt đáng đo bằng log. Chưa có dòng `setPre` của bốn lần lỗi.

**Vì sao “còn cache icon khi vuốt nhanh” chưa giải thích được log.** 11770 hỗ trợ trả ngay một target được truyền vào `findBackAnimTarget`. Nhưng đường vuốt thường của `GestureStateMachine$AppDragState` gọi bản không đối số. Các dòng `ICON_CLOSE_NAV` ở cả hai nhóm cho thấy hàm tìm icon đã thực sự chạy. Tái sử dụng spring diễn ra sau bước tìm đích. Trong 11770, `runningAnimUpdate` chuyển hình chữ nhật mới vào `updateAllAnimValues`. Khi phải khởi tạo lại, `animResetReady` gọi `reset` rồi đặt kiểu chuyển động. Một spring mới vẫn dùng được tọa độ icon hợp lệ.

## Khoanh vùng nơi mất icon

`findClosingAnimTarget(false)` giống nhau trong hai APK. Đến được lời gọi `findClosingShortcutIcon` tại +0x45 nghĩa là đã qua các nhánh trả sớm như đi về tâm màn hình, element animation, thiếu `ClosingAppInfo` hoặc đổi bố cục SOSC. Lượt này cũng chưa tìm được widget phù hợp. Trong chính hàm tìm icon, `bypass=1` khớp với việc đã qua kiểm tra launcher và `needFindClosingShortcutIcon()` trước +0x0b.

Các bước sau phân biệt những nguyên nhân còn lại.

1. `getClosingApp` chọn component và user. Bình thường dùng `mRunningTaskComponentName` lấy từ `baseActivity`. Khi package là `com.miui.home`, dùng `getLastLaunchComponentName()`. Đường đặc biệt của Recents dùng task key. `ClosingAppInfo` có thể tồn tại dù component bên trong null. `isAppPair` của Xiaomi kiểm tra windowing mode 6. Tên này độc lập với profile `pair` của module.
2. Với icon thông thường, `CloseShortcutIconUtils` từ chối component không hợp lệ hoặc trạng thái đa cửa sổ giữa hệ thống và layout chưa đồng nhất. Hàm có xử lý component liên quan. Trong khối khởi tạo có quy tắc cho `com.android.contacts`. Chưa thấy quy tắc ở đây ưu tiên riêng Google Phone hoặc Google Messages.
3. `Launcher.getShowingShortcutIcon` có thể loại yêu cầu trong khi tải workspace, chỉnh sửa, hiển thị màn hình phụ hoặc feed. Khi mở ngăn ứng dụng, Launcher tra trong ngăn đó. Đường Home thường tra đúng component, user và loại item 1, 14, 0, loại icon cặp. Nếu không có, thử lại theo package với tên class rỗng. Khi nhiều ứng viên, chọn theo thời gian mở gần nhất rồi mới kiểm tra vị trí. Khi không có kết quả và không ở chế độ drawer, còn lượt dùng `getLastLaunchApp()`. Vì vậy chỉ đổi tên activity trong cùng package chưa đủ để kết luận.
4. Icon trang Home thường có `container=-100`. Ở +0x14c, Launcher kiểm tra `Workspace.isIdInCurrentScreen(screenId)`. Bản thông thường của `CurrentIndexMediatorImpl` so chỉ số trang với `mCurrentScreenIndex`. Với dock `container=-101` và `mEditingState=7`, +0x13d lấy thẳng `getBuddyIcon()`, bỏ kiểm tra screenId. Một shortcut cùng app trên một trang khác cũng đáng kiểm tra khi log báo nhiều ứng viên. Chưa có bằng chứng máy thử có icon trùng.
5. `getShowingItem` lưu `mClosingShortcutIcon`. Giá trị Bitmap trả về có thể null ngay cả khi đã lưu đúng icon. `getClosingShortcutIcon` kiểm tra `isTargetAttachedToWindow()`. `CloseShortcutIconUtils` loại shortcut đang tự sắp xếp. Trường hợp đọc vị trí ném lỗi có mốc `can't get closingIcon location` rồi quay về hình dự phòng.

Hai biến `mLastLaunchApp` và `mLastLaunchComponentName` khác nhau. `clearLastLaunchApp()` trong `onResumeAfterCheckCreatedFlag` xóa biến đầu. Không thấy bộ đếm 1 giây xóa cả hai ở đường này. Không thể dùng sự khác nhau giữa mốc 553 và 1179 ms để suy ra một timeout cố định.

## Kiểm chứng bằng hình học và spring

Bản 11770 có hai bước chỉnh spring. Nhánh Low đặt response mở ở 0,18 và đóng ở 0,405. Ở đường đầy đủ với tốc độ 1, mở dùng 0,32. Bước sau còn nhân tỷ lệ thiết bị. Log pace ghi 0,32 → 0,256 → 0,32 cho lượt mở. Giá trị ở giữa là kết quả trước hiệu chỉnh ngay trong lần đo đó.

Khi mất đích, `findClosingShortcutIcon` gọi `DeviceConfig.getClosingAppDefaultDisappearRect` tại +0x4f, hoặc +0x6d trong nhánh bắt lỗi. Khi có đích, +0x59 đọc `getAnimTargetOriginalLocation()`. Với màn hình dọc 1080 × 2400, toàn màn hình, không xoay và không chia đôi, hình dự phòng có cạnh 1080/15 = 72 px, tâm (540, 800), tức `Rect(504, 764 - 576, 836)`. Đây là tọa độ suy từ mã.

Ở 11770, `RectFSpringAnim.setAnimParamByType` lấy tỉ lệ từ `mTargetRect.centerY()` chia chiều cao tại +0x30 đến +0x3b. Nhánh đầy đủ của `CLOSE_TO_HOME` nội suy tham số response đầu tiên tại +0xcb đến +0xe9. Đặt g là `getGestureAnimMagicSpeed()`, H là chiều cao màn hình.

```text
firstInput = g × (0.45 + 0.05 × clamp(Y / H, 0, 1))
Y ≈ 48000 × (firstInput − 0.45)    khi H = 2400, g = 1
```

| firstInput | Tâm Y suy ra | So khớp |
|---|---|---|
| 0.46666667 | 800 | 4 lần false, cùng đích dự phòng dù hai vị trí icon khác nhau |
| 0.48418748 | 1641 | Tâm icon y=1555…1727 |
| 0.47889584 | 1387 | Tâm icon y=1301…1473 |
| 0.49420834 | 2122 | Dock y=2036…2208, chênh 3 px với lượt thứ hai |

Lượt `pair` in `magicSpeed=1.0`. Lượt `pace` không in trực tiếp giá trị đó trong phần log đã lọc. Dùng g = 1 cho kết quả khớp hai tâm icon và điểm dự phòng. Đây là kiểm tra chéo, không phải phép đo trực tiếp từng frame. Phép đảo chỉ cho Y. X và kích thước của hình dự phòng đến từ mã. Các giá trị response là tham số spring, không phải số giây hay mili giây của toàn bộ animation. Thay đổi 0.8 trong `getModifyResponse` đã diễn ra sau khi tìm đích.

## Đối chiếu hai ROM gốc

Xem [22 tệp trích xuất](../../data/software-tier-gates/tapas/files.tsv) và [100 chữ ký phương thức](../../data/software-tier-gates/tapas/methods.tsv).

| Thuộc tính | Redmi Note 12 4G, tapas | Xiaomi 14T, degas |
|---|---|---|
| Bản Global | OS2.0.208.0.VMTMIXM | OS2.0.208.0.VNEMIXM |
| Ngày build system | 20/07/2026 | 17/12/2025 |
| Android, API | 15, 35 | 15, 35 |
| Bản vá | 01/07/2026 | 01/12/2025 |
| MiuiHome | RELEASE-5.39.40.11727-12151939 | RELEASE-5.39.40.11770-11031659 |
| SHA-256 MiuiHome | `f834c5ad3970c453ad0fd29a64bc00e1ece46e751d6b93641baed271db072223` | `f588d408d7941d204114653715832d46f5f19d9d942dd49df8ecfa831a8a119b` |
| hyper_transition / hyper_transition_v trong prop | true / 2 | true / 2 |
| ro.config.low_ram.threshold_gb | 8 | Không thấy trong 4 tệp prop đã đọc |
| persist.sys.computility.cpulevel / gpulevel | 1 / 1 | Không thấy trong 4 tệp prop đã đọc |

Các giá trị gốc khác kết quả đo trên tapas sau HyperUnlocked, gồm threshold 0, phiên bản transition 3, CPU/GPU 6/6. Không suy mức thực tế của máy 14T từ việc thiếu khóa prop.

- Cả hai `miui-framework.jar` đều dùng `miui.os.Build.getDeviceLevelForAnimation()` với mức 1 khi TOTAL_RAM ≤ 4, mức 2 khi trên 4 đến 8, mức 3 khi trên 8. MiuiHome còn có danh sách máy riêng. Trên máy thử đã đo raw=1. 11727 tra `SIMPLE_OPEN_CLOSE` theo Computility mức 1 hoặc danh sách spring, breeze, sky, light. Mức 6 trên tapas qua được kiểm tra đó. 11770 trực tiếp tra Low/Lite/Special ở bước đóng. Điều này giải thích mức ảnh hưởng của RAM trước khi can thiệp. Dung lượng lưu trữ 128 GB không tham gia nhánh này.
- Trong `services.jar`, `ActivityTaskSupervisor$TaskInfoHelper.fillAndReturnTop` khởi tạo baseActivity rỗng rồi duyệt activity. `accept` bỏ qua bản ghi đang finishing, chép `mActivityComponent` vào `baseActivity` tại +0x1c mỗi lần và giữ bản ghi đầu tiên cho top. Hai ROM trùng phần này. `baseActivity`, `topActivity` và intent của icon là các nguồn riêng.
- `ActivityManagerWrapper.getTasksUnlock` của Launcher thử API qua reflection rồi có đường dự phòng. Trong `miui-services.jar`, `ActivityTaskManagerServiceImpl.getTasksUnlock` dùng danh sách task lưu sẵn khi đủ điều kiện, nếu không thì gọi getTasks. Hai bản trùng phần lấy, ghi cache và tạo thông tin task. `TaskInfo` trong `framework.jar` đọc và ghi hai phía qua Parcel giống nhau ở các hàm đã kiểm tra. Mã giao dịch Binder bên proxy của `getTasksUnlock` khác 135 và 134. Cài bản cập nhật MiuiHome vẫn sử dụng proxy và dịch vụ gốc của tapas.
- `Task.fillTaskInfo` bản ba đối số có khác biệt liên quan `topActivityInMiuiSizeCompat`. Bước lấy baseActivity ở trước đó giữ nguyên. `ActivityTaskManagerService.getTasks` có thêm phần ghi debug trên degas. Trong MiuiSystemUI, `RecentTasksController.getTopRunningTask`, `getRecentTasks` và `OverviewProxyService.startConnectionToCurrentUser` trùng mã đã giải. `Transitions.onTransitionReady` khác tên lớp ProtoLog sinh tự động trong phần so sánh. Không có cơ sở từ các hàm này để thay SystemUI hay ghép framework khác máy.

## Phép kiểm tra còn thiếu

Giữ nguyên một ứng dụng đã mở trước, một icon, một trang Home, cùng PID và profile đơn ổn định. Xen kẽ vuốt sớm và vuốt sau khi chờ 2–3 giây. Đợi Home ổn định giữa các lần thử. So sánh trạng thái chuẩn bị Recents, task ID, component, user và kết quả tra icon. Khi các đầu vào trùng nhau, cần đo số shortcut, container, trang, buddy View, tình trạng gắn vào cửa sổ và tự sắp xếp. Chỉ thay vị trí trong lượt đối chứng riêng, tránh tạo icon trùng. Không cần tái hiện lỗi kẹt multi.

Xem [cách đọc log và kiểm chứng](../../data/software-tier-gates/tapas/README.md) và [các báo cáo công khai](../sources.md#redmi-note-12-4g). Chưa tìm được bản sửa công khai kiểm chứng cùng lúc mọi điều kiện trên đúng cấu hình này. Không đủ bằng chứng kết luận tất cả máy 4 GB đều mắc các lỗi quan sát được.
