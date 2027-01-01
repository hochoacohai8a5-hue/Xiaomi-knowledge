#!/system/bin/sh
# Run after Android has booted. No device writes in check mode.
M=${0%/*}
[ "$M" != "$0" ] || M=.
cd "$M" || exit 1
fail() { echo "STOP: $*" >&2; exit 1; }
case "${1:-check}" in
  cancel) rm -f next next.tmp || exit 1; echo "No ticket for next boot"; exit 0 ;;
  check|observe|trial) ;;
  *) fail 'usage: control.sh [check|observe|trial|cancel]' ;;
esac
mode=${1:-check}
if [ "$mode" != check ]; then
  [ "$(pwd -P)" = /data/adb/modules/xk_miui_menu ] || fail "Use installed controller only"
  rm -f next next.tmp || fail "cannot clear previous ticket"
  [ ! -e disable ] && [ ! -e remove ] || fail "module disabled or pending removal"
  [ -r /system/etc/xk_miui_menu_v1 ] || fail "missing system mount; reboot or check mounting backend"
  pm path dev.xk.miuimenu | grep -q '^package:' || fail "install the LSPosed APK first"
fi
rom=$(getprop ro.build.version.incremental)
sdk=$(getprop ro.build.version.sdk)
device=$(getprop ro.product.mod_device)
echo "ROM=$rom SDK=$sdk mod_device=$device"
matched=0
while read -r ver api dev route host plugin srv; do
  if [ "$ver" = "$rom" ] && [ "$api" = "$sdk" ] && [ "$dev" = "$device" ]; then
    matched=1; break
  fi
done < profiles.txt
[ "$matched" = 1 ] || fail "unknown ROM or no intervention needed"
live_apk() {
  result=$(pm path --user 0 "$1") || return 1
  # Exact single APK only. An update under /data/app is out of scope.
  case "$result" in
    package:/system/*|package:/system_ext/*|package:/product/*) ;;
    *) return 1 ;;
  esac
  case "$result" in *'
'*) return 1 ;; esac
  printf '%s\n' "${result#package:}"
}
verify() {
  [ -f "$1" ] || fail "missing file: $1"
  sum=$(sha256sum "$1") || fail "sha256sum failed"
  [ "${sum%% *}" = "$2" ] || fail "SHA-256 mismatch: $1"
  echo "MATCH $1"
}
ui=$(live_apk com.android.systemui) || fail "SystemUI missing, split or updated"
pl=$(live_apk miui.systemui.plugin) || fail "plugin missing, split or updated"
verify "$ui" "$host"
verify "$pl" "$plugin"
if [ "$sdk" = 30 ]; then verify /system/framework/services.jar "$srv"; fi
echo "PROFILE=$route"
[ "$mode" != check ] || exit 0
umask 077
printf '%s %s %s %s %s\n' "$mode" "$rom" "$sdk" "$device" "$route" > next.tmp && mv next.tmp next || fail "ticket write failed"
echo "Next full boot only: $mode $route"
