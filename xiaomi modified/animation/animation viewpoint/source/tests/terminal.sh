#!/usr/bin/env bash
# Accepts an extracted kit directory as $1. Never contacts a phone.
set -euo pipefail
cd "$1"
export mock
mock=$(mktemp -d)
trap 'rm -rf -- "$mock"' EXIT
echo 1234 >"$mock/pid"
echo disabled >"$mock/module"
echo enabled >"$mock/old"
echo null >"$mock/key"
touch "$mock/log"
cat > "$mock/adb" <<'FAKE'
#!/usr/bin/env bash
set -eu
echo "$*" >> "$mock/commands"
c=/data/adb/modules/zygisk_vector/cli
m=dev.xk.viewpoint.tapas
old=dev.xk.viewpoint
k=xk_viewpoint_tapas208_v2
p=/system_ext/priv-app/MiuiSystemUI/MiuiSystemUI.apk
case "$1" in
    get-state) echo device ;;
    install) echo Success ;;
    logcat) cat "$mock/log" ;;
    shell)
        case "$2" in
          'getprop ro.product.device') echo tapas ;;
          'getprop ro.build.version.incremental') echo OS2.0.208.0.VMTMIXM ;;
          'getprop ro.build.version.sdk') echo 35 ;;
          'am get-current-user') echo 0 ;;
          'pm path --user 0 com.android.systemui') echo package:$p ;;
          'pidof com.android.systemui') cat "$mock/pid" ;;
          "su -M -c 'id -u'") echo 0 ;;
          "su -M -c 'test -x $c'") : ;;
          "su -M -c 'sha256sum $p'")
              if [[ -f $mock/wrong ]]; then echo bad; else echo "7c5f1c8fc3ccff61e21b2845b7950d3e7f581cc869ec73528bd3337743a44437  $p"; fi ;;
          "su -M -c '$c modules ls'")
              printf 'PACKAGE           UID       STATUS\n-------------------------------------\n%s 10450 %s\n' "$m" "$(cat "$mock/module")"
              echo "$old 10430 $(cat "$mock/old")" ;;
          "su -M -c '$c modules disable $old'") echo disabled >"$mock/old" ;;
          "su -M -c '$c modules enable $old'") echo enabled >"$mock/old" ;;
          "su -M -c '$c scope ls $old'") echo 'com.android.systemui     0' ;;
          "am start --user 0 -n $m/dev.xk.viewpoint.Panel") echo panel ;;
          "su -M -c '$c modules enable $m'") echo enabled >"$mock/module" ;;
          "su -M -c '$c modules disable $m'") echo disabled >"$mock/module" ;;
          "su -M -c '$c scope ls $m'")
              if [[ -f $mock/scope ]]; then printf 'APP_PACKAGE      USER_ID\n-------------------------\n'; cat "$mock/scope"; else echo 'No records found.'; fi ;;
          "su -M -c '$c scope add $m com.android.systemui/0'") echo 'com.android.systemui     0' >"$mock/scope" ;;
          "su -M -c 'settings --user 0 get secure $k'") cat "$mock/key" ;;
          "su -M -c 'settings --user 0 delete secure $k'") echo null >"$mock/key" ;;
          "su -M -c 'settings --user 0 put secure $k "*"'")
              v=$(echo "$2" | awk '{print $NF}' | tr -d "'")
              echo "$v" > "$mock/key"
              if [[ ! -f $mock/silent ]]; then echo "I XKViewpoint2: CONFIG value=$v profile=${v%%:*} stock=0.95" >> "$mock/log"; fi
              if [[ -f $mock/restart ]]; then echo 5678 >"$mock/pid"; fi ;;
          *) echo "unexpected shell $2" >&2; exit 61 ;;
        esac ;;
    *) exit 65 ;;
esac
FAKE
chmod +x "$mock/adb"
export PATH="$mock:$PATH"
[[ $(command -v adb) == "$mock/adb" ]] || exit 100
run(){ bash vp.sh "$@"; }
reject(){ if run "$@" >"$mock/error" 2>&1; then echo "Unexpected success: $1"; exit 1; fi; }
touch "$mock/wrong"
reject install
! grep -q '^install ' "$mock/commands" || exit 11
rm "$mock/wrong"
run upgrade
[[ $(cat "$mock/old") == disabled && $(cat "$mock/module") == enabled ]]
run scope
run panel
[[ $(grep -c 'scope add' "$mock/commands") == 1 ]]
for profile in stock rn11s4g fleur mi9 stock; do run "$profile"; done
run custom 115
[[ $(cat "$mock/key") == custom:115:50:50:1:* ]]
run custom 115.5000 33 60
run custom 150 0 100 3
run custom 70 100 0 0.5
run custom 110.25 25 75 1.25
[[ $(cat "$mock/key") == custom:110.25:25:75:1.25:* ]]
before=$(wc -l <"$mock/commands")
reject custom 55
reject custom 115 50
reject custom 151
reject custom 105 -1 20 1
reject custom 105 20 101 1
reject custom 105 20 80 3.01
reject custom '12;echo'
reject custom NaN
reject custom
reject mi9 2
[[ $(wc -l <"$mock/commands") == "$before" ]]
run status
run log
reject other
touch "$mock/silent"
reject fleur
[[ $(cat "$mock/key") == stock ]]
rm "$mock/silent"
touch "$mock/restart"
reject mi9
grep -q '1234 -> 5678' "$mock/error"
[[ $(cat "$mock/key") == stock ]]
run rollback
[[ $(cat "$mock/old") == enabled && $(cat "$mock/module") == disabled ]]
run scope
echo 'extra  0'  >>"$mock/scope"
reject scope
rm "$mock/pid"
touch "$mock/wrong"
run off
[[ $(cat "$mock/module") == disabled && $(cat "$mock/key") == null && $(cat "$mock/old") == disabled ]]
if grep -Ei 'reboot|kill|force-stop|logcat -c' "$mock/commands"; then exit 1; fi
echo 'PASS simulated ADB/Vector install, scope, repeated ACK, bad hash, missing ACK, PID change, unexpected scope and off.'
