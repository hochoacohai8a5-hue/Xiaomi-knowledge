#!/usr/bin/env bash
# Run on a host with an authorized Android device. ANDROID_SERIAL is optional.
set -eu
if (( $# > 1 )) || [[ -n ${1:-} && ${1:-} != --logs ]]; then
  echo "Usage: bash tools/collect-14t.sh [--logs]" >&2
  exit 2
fi
if ! command -v adb >/dev/null || ! adb get-state >/dev/null; then
  echo "Connect an authorized ADB device. For multiple devices set ANDROID_SERIAL." >&2
  exit 1
fi
adb shell 'echo "=== Package ==="
dumpsys package com.miui.home | grep -E "versionName=|versionCode=" | head -12
echo "=== Properties ==="
for key in ro.product.device ro.product.name ro.board.platform ro.product.cpulevel ro.product.gpulevel ro.surface_flinger.supports_background_blur persist.sys.bionic_material_supported ro.build.product ro.build.version.incremental ro.build.version.sdk ro.mi.os.version.code ro.miui.ui.version.code ro.miui.build.region ro.miui.customized.region ro.config.device_level_for_animation ro.config.low_ram.go ro.config.low_ram.threshold_gb ro.config.low_ram.version ro.config.low_ram.region ro.config.low_ram.middle.threshold_gb ro.config.low_ram.middle.version ro.config.low_ram.middle.region ro.config.low_ram.support_miuilite_plus persist.sys.computility.version persist.sys.computility.cpulevel persist.sys.computility.gpulevel persist.sys.computilityV2.devicelevel persist.sys.computilityV2.version persist.sys.computilityV2.cpulevel persist.sys.computilityV2.gpulevel persist.sys.background_blur_supported persist.sys.background_blur_supported_overlay persist.sys.background_blur_setting persist.sys.enabled_passwindow_blur_filter persist.sys.advanced_visual_release persist.sys.background_blur_version persist.sys.background_blur_status_default persist.sys.feature.island persist.sys.prestart.proc persist.sys.hyper_transition persist.sys.hyper_transition_v persist.sys.interruption_anim persist.miui.home_sf_anim persist.sys.gesture_anim_magic_speed persist.hyper.barfollow_anim persist.miui.home_reuse_leash ro.miui.shell_anim_enable_fcb rust.runtime_version; do
  printf "%s = %s\n" "$key" "$(getprop "$key")"
done
echo "=== Settings ==="
for item in system/deviceLevelList global/task_stack_view_layout_style secure/background_blur_enable secure/material_style secure/material_style_selected secure/miui_home_recents_blur_mode global/transition_animation_duration_ratio; do
  printf "%s = %s\n" "$item" "$(settings --user current get "${item%/*}" "${item#*/}")"
done
for ns in system global secure; do
  for key in miui_home_animation_rate support_element support_status_bar_follow support_dynamic_island support_dynamic_island_blur support_dynamic_island_middle; do
    printf "%s/%s = %s\n" "$ns" "$key" "$(settings --user current get "$ns" "$key")"
  done
done
echo "=== Versions ==="
dumpsys package com.miui.securitycenter | grep -E "versionName=|versionCode=" | head -6
grep "^MemTotal" /proc/meminfo'
if [[ ${1:-} == --logs ]]; then
  adb shell 'pid=$(pidof com.miui.home | cut -d " " -f 1)
  if [ -n "$pid" ]; then
    echo "=== Filtered Launcher log. Review before sharing. ==="
    logcat -d -v threadtime --pid="$pid" -t 15000 | grep -Ei "DeviceLevelV[012]|DeviceLevelController|ComputilityLevel|deviceLevelList|BLUR_PROPERTY_INIT|BlurCapabilityCheckerImpl|ensureAnimationRateInitialized|_installRecentsBlurManager|unsupported stack layout|isMiuiLiteV2|low level device, not support fast launch|SfAppOnlyGate|low-end device" | tail -120
  fi'
fi
