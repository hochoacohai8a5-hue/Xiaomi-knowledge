#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$PWD
T=${TOOLS_DIR:-"$ROOT/.tool"}
B="$T/android-14"
OUT="$ROOT/out"
mkdir -p "$OUT"
TMP=$(mktemp -d)
trap 'rm -rf -- "$TMP"' EXIT
mkdir "$TMP/classes" "$TMP/dex"
java -jar "$T/ecj.jar" -1.8 -proc:none -bootclasspath "$T/android.jar" -cp "$T/xposed-api-82.jar" -d "$TMP/classes" app/src/*.java
(cd "$TMP/classes" && zip -Xqr "$TMP/classes.zip" .)
java -cp "$B/lib/d8.jar" com.android.tools.r8.D8 --min-api 30 --lib "$T/android.jar" --classpath "$T/xposed-api-82.jar" --output "$TMP/dex" "$TMP/classes.zip"
"$B/aapt" package -f -I "$T/android.jar" -M app/AndroidManifest.xml -A app/assets -F "$TMP/unsigned.apk"
(cd "$TMP/dex" && zip -Xq "$TMP/unsigned.apk" classes.dex)
# Each local build gets an ephemeral experimental signing key.
export XK_PASS
XK_PASS=$(python3 -c 'import secrets;print(secrets.token_hex(24))')
keytool -genkeypair -keystore "$TMP/local.p12" -storepass:env XK_PASS -keypass:env XK_PASS -alias lab -keyalg RSA -keysize 3072 -validity 3650 -dname "CN=XK MIUI Menu test build" -noprompt
java -jar "$B/lib/apksigner.jar" sign --ks "$TMP/local.p12" --ks-pass env:XK_PASS --out "$OUT/XKMenu.apk" "$TMP/unsigned.apk"
java -jar "$B/lib/apksigner.jar" verify --verbose --print-certs "$OUT/XKMenu.apk"
(cd module && zip -Xq "$TMP/XKMenu-Control.zip" module.prop profiles.txt customize.sh post-fs-data.sh control.sh system/etc/xk_miui_menu_v1)
cp "$TMP/XKMenu-Control.zip" "$OUT/"
(cd "$OUT" && sha256sum XKMenu.apk XKMenu-Control.zip > SHA256SUMS && cat SHA256SUMS)
