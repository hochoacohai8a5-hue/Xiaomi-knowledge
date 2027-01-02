#!/usr/bin/env bash
# Host side only. Run as "bash vp.sh ...", do not source.
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then echo 'Dùng bash vp.sh <lệnh>'; return 2; fi
set -euo pipefail
cd "$(dirname "$0")"
mod=dev.xk.viewpoint.tapas
old=dev.xk.viewpoint
ui=com.android.systemui
cli=/data/adb/modules/zygisk_vector/cli
key=xk_viewpoint_tapas208_v2
apk=XKViewpoint-tapas208-v0.2.0.apk
expected=7c5f1c8fc3ccff61e21b2845b7950d3e7f581cc869ec73528bd3337743a44437
die(){ printf 'Lỗi: %s\n' "$*" >&2; exit 1; }
phone(){ adb shell "$@" | tr -d '\r'; }
rootcmd(){ phone "su -M -c '$*'"; }
vec(){ rootcmd "$cli $*"; }
read_key(){ rootcmd "settings --user 0 get secure $key"; }
write_key(){ rootcmd "settings --user 0 put secure $key $1"; }
getpid_ui(){
    local p
    p=$(phone "pidof $ui") || return 1
    [[ $p =~ ^[0-9]+$ ]] || return 1
    printf '%s\n' "$p"
}
logs(){ adb logcat -b main -d --pid="$1" -v threadtime 'XKViewpoint2:I' '*:S' | tr -d '\r'; }
target(){
    [[ $(phone 'getprop ro.product.device') == tapas &&
       $(phone 'getprop ro.build.version.incremental') == OS2.0.208.0.VMTMIXM &&
       $(phone 'getprop ro.build.version.sdk') == 35 &&
       $(phone 'am get-current-user') == 0 ]] || die 'Cần tapas Global 208, API 35, user 0.'
}
preflight(){
    local hash
    target
    [[ $(rootcmd 'id -u') == 0 ]] || die 'su -M chưa cấp root cho ADB.'
    rootcmd "test -x $cli" || die "Không tìm thấy $cli"
    vec modules ls >/dev/null || die 'Vector CLI không phản hồi.'
    path=$(phone "pm path --user 0 $ui" | awk '/^package:/{sub(/^package:/,"");print;exit}')
    [[ $path =~ ^/[A-Za-z0-9._/~+=-]+\.apk$ ]] || die 'Không xác định được đường dẫn APK SystemUI.'
    hash=$(rootcmd "sha256sum $path" | awk 'NR==1{print $1}')
    printf 'SystemUI %s\nSHA-256 %s\n' "$path" "$hash"
    [[ $hash == "$expected" ]] || die "SystemUI khác bản đã phân tích. Cần $expected"
    echo 'PASS tapas Global 208, Android 15, user 0, Vector, SHA-256.'
}
module_state(){
    vec modules ls | awk -v m="${1:-$mod}" '$1==m && $2~/^[0-9]+$/ && ($3=="enabled"||$3=="disabled"){print $3}'
}
scope_state(){
    local raw
    raw=$(vec scope ls "${1:-$mod}") || return 1
    printf '%s\n' "$raw" | awk -v app="$ui" '
        NF==0 || ($1=="APP_PACKAGE" && $2=="USER_ID") || /^[ -]+$/ || /^No records found\.$/ {next}
        NF==2 && $1==app && $2=="0" {good++;next}
        {bad++}
        END {if(bad || good>1)print "unexpected"; else print good==1?"ok":"empty"}'
}
install_module(){
    sha256sum -c SHA256SUMS
    preflight
    adb install -r --user 0 "$apk"
    local i
    for ((i=0;i<20;i++)); do
        if [[ -n $(module_state) ]]; then
            echo "Vector đã nhận $mod."
            return 0
        fi
        sleep 0.5
    done
    die 'Vector chưa liệt kê module. Kiểm tra modules ls trước khi bật.'
}
scope_module(){
    preflight
    local state
    state=$(scope_state)
    [[ $state == empty || $state == ok ]] || die 'Scope khác dự kiến. Kiểm tra Vector trước khi bật.'
    write_key stock
    [[ $(read_key) == stock ]] || die 'Không ghi được stock.'
    local legacy
    legacy=$(module_state "$old")
    case "$legacy" in
        enabled)
            vec modules disable "$old"
            [[ $(module_state "$old") == disabled ]] || die 'Chưa tắt được v0.1.0.'
            echo 'Đã tắt v0.1.0 trong Vector, giữ nguyên APK và profile cũ.'
            ;;
        disabled|"") ;;
        *) die 'Không nhận được trạng thái module cũ.' ;;
    esac
    vec modules enable "$mod"
    if [[ $(scope_state) == empty ]]; then vec scope add "$mod" "$ui/0"; fi
    vec scope ls "$mod"
    [[ $(scope_state) == ok && $(module_state) == enabled ]] || die 'Chưa xác nhận enabled và scope SystemUI/0.'
    echo 'Scope OK. Lần đầu hãy lưu công việc rồi tự chạy adb reboot.'
}
switch_profile(){
    local name=$1 payload=${2:-$1} val before after i data
    target
    before=$(getpid_ui) || die 'Không có một PID SystemUI. Dùng bash vp.sh off để tắt module.'
    val="$payload:$(date +%s)$RANDOM$RANDOM"
    write_key "$val"
    [[ $(read_key) == "$val" ]] || die 'Settings.Secure không trả đúng giá trị vừa ghi.'
    for ((i=0;i<15;i++)); do
        data=$(logs "$before" | grep -F 'CONFIG value=' | tail -n 1 || true)
        if [[ $data == *"CONFIG value=$val profile=$name "* ]]; then
            after=$(getpid_ui || true)
            if [[ $before == "$after" && $(read_key) == "$val" ]]; then
                printf 'ACK %s  PID %s -> %s\n' "$val" "$before" "$after"
                echo "$data"
                echo 'Mở khóa về app toàn màn hình, sau đó xem bash vp.sh status.'
                return 0
            fi
            break
        fi
        sleep 0.25
    done
    after=$(getpid_ui || true)
    printf 'Không xác nhận được profile. PID %s -> %s\n' "$before" "${after:-?}" >&2
    if [[ $name != stock && $(read_key) == "$val" ]]; then
        write_key stock && echo 'Đã yêu cầu stock dự phòng. Chưa xác nhận áp dụng.' >&2
    fi
    die 'Kiểm tra bash vp.sh status. Xem ERROR, SKIP, READY và quyền logcat.'
}
status(){
    local p
    printf 'Module %s = %s\n' "$mod" "$(module_state)"
    vec scope ls "$mod"
    printf 'Secure %s = %s\n' "$key" "$(read_key)"
    p=$(getpid_ui) || die 'Không có PID SystemUI duy nhất.'
    echo "PID $p"
    logs "$p" | tail -n 24
}
off(){
    local rc=0
    write_key stock || rc=1
    vec modules disable "$mod" || rc=1
    rootcmd "settings --user 0 delete secure $key" || rc=1
    [[ $(module_state) == disabled ]] || rc=1
    [[ $rc == 0 ]] || die 'Chưa xác nhận đã tắt. Kiểm tra Vector và kết nối ADB.'
    echo 'Đã disable. Để xả hook khỏi tiến trình, tự reboot khi thuận tiện.'
}
rollback(){
    [[ $(module_state "$old") == disabled || $(module_state "$old") == enabled ]] ||
        die 'Không tìm thấy v0.1.0 trong Vector.'
    [[ $(scope_state "$old") == ok ]] || die 'Scope v0.1.0 chưa đúng SystemUI/0.'
    off
    vec modules enable "$old"
    [[ $(module_state "$old") == enabled ]] || die 'Chưa bật được v0.1.0.'
    echo 'Đã chuyển Vector về v0.1.0. Reboot một lần để nạp lại bản cũ.'
}
number_in(){
    [[ $1 =~ ^[0-9]{1,3}(\.[0-9]{1,4})?$ ]] &&
        LC_ALL=C awk -v n="$1" -v lo="$2" -v hi="$3" 'BEGIN{exit !((n+0)>=lo && (n+0)<=hi)}'
}
custom_args(){
    [[ $# == 1 || $# == 3 || $# == 4 ]] || die 'bash vp.sh custom SCALE [X Y [POWER]]'
    local scale=$1 x=${2-50} y=${3-50} power=${4-1}
    number_in "$scale" 70 150 || die 'Scale cần từ 70 đến 150 (%).'
    number_in "$x" 0 100 && number_in "$y" 0 100 || die 'Tâm X/Y cần từ 0 đến 100 (%).'
    number_in "$power" 0.5 3 || die 'Số mũ cần từ 0.5 đến 3. Dùng dấu chấm thập phân.'
    custom_payload="custom:$scale:$x:$y:$power"
}
cmd=${1:-help}
case "$cmd" in
    custom) shift; custom_args "$@" ;;
    check|rom|install|scope|upgrade|rollback|status|stock|rn11s4g|fleur|mi9|log|off|panel)
        [[ $# == 1 ]] || die 'Tham số thừa.' ;;
    *) echo 'bash vp.sh {check|rom|install|scope|upgrade|status|stock|rn11s4g|mi9|custom SCALE [X Y [POWER]]|log|panel|off|rollback}'
       exit 2 ;;
esac
[[ $(adb get-state) == device ]] || die 'Cần ADB đã kết nối. Chọn máy bằng ANDROID_SERIAL khi có nhiều máy.'
case "$cmd" in
    check) preflight ;;
    rom) preflight; adb exec-out "su -M -c 'cat $path'" | python3 read-stock.py - ;;
    install) install_module ;;
    scope) scope_module ;;
    upgrade) install_module; scope_module ;;
    rollback) rollback ;;
    status) status ;;
    stock|rn11s4g|mi9) switch_profile "$cmd" ;;
    fleur) switch_profile rn11s4g ;;
    custom) switch_profile custom "$custom_payload" ;;
    panel) target; phone "am start --user 0 -n $mod/dev.xk.viewpoint.Panel" ;;
    log) p=$(getpid_ui) || die 'Thiếu PID SystemUI.'
         echo "Theo dõi PID $p. Ctrl+C để dừng."
         exec adb logcat -b main -b system -v threadtime --pid="$p" -T 1 'XKViewpoint2:I' 'KeyguardUnlock:V' 'AnimUtils:V' '*:S' ;;
    off) off ;;
esac
