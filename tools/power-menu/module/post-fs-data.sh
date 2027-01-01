#!/system/bin/sh
# Only touch our own profile file before the module is mounted.
cd "${0%/*}" || exit 1
cfg=system/etc/xk_miui_menu_v1
printf 'off\n' > "$cfg" || exit 1
[ -s next ] || exit 0
read -r mode rom sdk device route extra < next || exit 1
rm -f next || exit 1
[ -z "$extra" ] || exit 1
case "$mode" in observe|trial) ;; *) exit 1 ;; esac
[ "$(getprop ro.build.version.incremental)" = "$rom" ] || exit 1
[ "$(getprop ro.build.version.sdk)" = "$sdk" ] || exit 1
[ "$(getprop ro.product.mod_device)" = "$device" ] || exit 1
printf '%s %s %s %s %s\n' "$mode" "$rom" "$sdk" "$device" "$route" > "$cfg"
