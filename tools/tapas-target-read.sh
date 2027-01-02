#!/usr/bin/env bash
# Read only. Package names and activity names may appear. Review before sharing.
# Chạy bằng bash ở Termux hoặc máy đã nối ADB. Chỉ đọc. Không source.
# live | history [PID] | offline < trace.txt
tapas_target_read() (
    set +e
    set +u
    set -o pipefail
    export LC_ALL=C
    mode=${1:-live}
    case "$mode" in
      live|history)
        command -v adb >/dev/null || { echo 'Không tìm thấy adb.' >&2; return 2; }
        pid=${2:-}
        if [ -z "$pid" ]; then
            pid=$(adb shell pidof com.miui.home | tr -d '\r') || return 2
        fi
        case "$pid" in ''|*[!0-9]*|0) echo "Cần đúng một PID của MiuiHome. Giá trị nhận được là [$pid]." >&2; return 2;; esac
        echo "MiuiHome PID=$pid, $mode. Có thể lộ tên ứng dụng. Không đăng log công khai." >&2
        if [ "$mode" = live ]; then
            adb shell dumpsys package com.miui.home | awk '/versionName=/{if (!seen++) print}' >&2
            adb logcat -b main -d -v threadtime --pid="$pid" Tapas14T:I TapasKitchen:I '*:S' |
                awk '/(Tapas14T|TapasKitchen) *: READY /{v=$0} END{if (v!="")print v;else print "Không thấy READY của PID này. Không suy đoán profile."}' >&2
            echo "Chỉ quan sát vuốt một app về Home. Dừng bằng Ctrl+C. PID đổi thì chạy lại." >&2
        fi
        ;;
      offline) ;;
      *) echo 'Cách chạy: bash tapas-target-read.sh live | history [PID] | offline < trace.txt' >&2; return 2;;
    esac
    {
        case "$mode" in
            live) adb logcat -b main -v threadtime --pid="$pid" -T 1 '*:V' ;;
            history) adb logcat -b main -v threadtime --pid="$pid" -d '*:V' ;;
            offline) cat ;;
        esac
    } | awk '
    function show(s) { print $2, "[" $3 "]",s; fflush(); n++ }
    function clean(s) {
        sub(/, launcher=.*/,"",s)
        if (s ~ /, find result=\[\]|, find result=null/) sub(/, find result=.*/," [khớp package trống]",s)
        else sub(/, find result=.*/," [đã thử theo package]",s)
        sub(/, select lastTime info=.*/," [chọn theo thời điểm mở]",s)
        sub(/, appAndBackHomeAnimTarget=.*/,"",s)
        return s
    }
    function millis(s,   a) {split(s,a,/[:.]/);return ((a[1]*60+a[2])*60+a[3])*1000+a[4]}
    function token(s,key,   t){t=s; sub("^.* " key "=","",t); sub(/ .*/,"",t);return t}
    $1 !~ /^[0-9][0-9]-[0-9][0-9]$/ || $3 !~ /^[0-9]+$/ || /LSPlant|class_linker.cc/ {next}
    {
      p=$3; s=$0; sub(/^[^:]*:[^:]*:[^:]*:[[:space:]]*/,"",s)
      if($0 ~ /(Tapas14T|TapasKitchen) *: (READY |BASE |ICON_|PACE |SPRING |PAIR )/) {
        show(s)
        if (s ~ /^READY /) {delete tick[p]; delete last[p]}
        if (s ~ /^PACE OPEN_FROM_HOME id=/) {
            tick[p]=millis($2); last[p]=token(s,"id"); delete nav[p]
        }
        if (s ~ /^ICON_CLOSE_NAV .*target=(true|false)/) {
            nav[p]=millis($2); ok[p]=token(s,"target"); closes++
        }
        if (s ~ /^PACE CLOSE_TO_HOME / && p in nav) {
            lag=millis($2)-nav[p];if(lag<0)lag+=86400000
            if (p in tick && lag<500) {
                dt=nav[p]-tick[p]; if(dt<0)dt+=86400000
                if(dt<30000)show("Hai mốc log gần nhất, delta_ms=" dt " target=" ok[p] " same_spring_id=" (last[p]==token(s,"id")?"yes":"no"))
            }
            delete nav[p];delete tick[p]
        }
        next
      }
      if (s ~ /^updateTaskInfo, mRunningTaskInfo=|^getRunningTask return tasks.get/) {
          v=""; if(match(s,/taskId=[0-9]+/))v=substr(s,RSTART,RLENGTH)
          if(match(s,/baseActivity=(ComponentInfo|ComponentName)\{[^}]*\}|baseActivity=null/))v=v " " substr(s,RSTART,RLENGTH)
          if (v!="")show("Task " v)
          next
      }
      if (s ~ /^(initRunningTaskRelativeInfo, mRunningTaskId=|getClosingApp mRunningTaskComponentName=|getClosingApp: isFreeFormMode|findClosingAnimTarget, closingApp=|getShowingShortcutIcon,|getLastLaunchApp, pkg=|getCloseShortcutIcon isAutoLayoutAnimating|isIconLayoutFromSoscChange:|getClosingAppDefaultDisappearRect, Rotation=|startAppToHomeAnim (launchAppAndBackHomeAnimTarget=|isCloseToHomeCenter=)|getRunningTask containHome|startRecentsAnimationPre|RecentShellTest setPre=|updateRunningTaskInfoInRemoteAnimStarted:|setAnimParamByType =|reset: startRect=|getTasksUnlock error|Launcher.DeviceConfig onResume bounds =|can.t get closingIcon location)/) {
         show(clean(s));next
      }
      if (s ~ / isReusefulAnimRunning hasRecentTransition = /) {sub(/^.* isReusefulAnimRunning/,"isReusefulAnimRunning",s);show(s)}
    }
    END {if(!n)print "Không còn mốc phù hợp trong bộ đệm hoặc định dạng không phải threadtime."
         else if(!closes) print "Thiếu ICON_CLOSE_NAV. Không suy ra target=false."}'
)
tapas_target_read "$@"
