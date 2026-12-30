#!/bin/sh
# Run on a host with adb and one authorized device. All Android queries are read-only.
set -eu
adb shell '
for k in ro.build.version.incremental ro.product.name ro.product.device ro.miui.customized_clientid ro.miui.build.region ro.miui.customized.region ro.com.miui.rsa ro.com.miui.rsa.search ro.com.miui.rsa.feature; do
    printf "%s = %s\n" "$k" "$(getprop "$k")"
done
for k in switch_personal_assistant open_personal_assistant; do
    printf "%s = %s\n" "$k" "$(settings --user current get system "$k")"
done
av=com.mi.globalminusscreen
for p in com.miui.home "$av"; do
    echo "$p"
    dumpsys package "$p" | grep -E "versionName=|versionCode=" | head -2
done
echo "App Vault MAIN and LAUNCHER"
cmd package resolve-activity --brief --user current -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "$av"
echo "App Vault widget picker"
cmd package resolve-activity --brief --user current -a android.intent.action.VIEW -d widget://picker/home -p "$av"
echo "LauncherAlias within component overrides by user"
'
adb shell dumpsys package com.mi.globalminusscreen | awk '
    /^[[:space:]]*User [0-9]+:/ {user=$2; kind=""}
    /[[:space:]](disabledComponents|enabledComponents):/{kind=$1; next}
    /LauncherAlias/ && kind!="" {print user, kind, $1}
'
