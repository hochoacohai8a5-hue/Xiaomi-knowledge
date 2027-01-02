#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
T=${TAPAS_TOOLS:-"$PWD/tools"}
D="$PWD/out"
mkdir -p "$D"
if [[ ! -x "$T/aapt2" ]]; then bash buildtools/download.sh "$T"; fi
(cd "$T"; sha256sum -c "$OLDPWD/buildtools/SHA256SUMS")
tmp=$(mktemp -d "$D/build.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/sign"
java -jar "$T/ecj.jar" -1.8 -proc:none -bootclasspath "$T/android.jar" -cp "$T/xposed82.jar" -d "$tmp/classes" src/dev/xk/viewpoint/*.java
java -Xmx768m -cp "$T/r8.jar" com.android.tools.r8.D8 --release --min-api 35 --lib "$T/android.jar" --classpath "$T/xposed82.jar" --output "$tmp" "$tmp"/classes/dev/xk/viewpoint/*.class
"$T/aapt2" compile --dir res -o "$tmp/resources.zip"
"$T/aapt2" link -I "$T/android.jar" --manifest AndroidManifest.xml -A assets "$tmp/resources.zip" -o "$tmp/res.apk"
python3 buildtools/pack.py "$tmp"
java -jar "$T/ecj.jar" -17 -proc:none -cp "$T/apksig.jar" -d "$tmp/sign" buildtools/Sign.java
umask 077
mkdir -p "$D/private"
key="$D/private/viewpoint.p12"
if [[ ! -f "$key" ]];then
    if [[ -z "${TAPAS_PASS:-}" ]];then
        openssl rand -hex 24 >"$D/private/local.pass"
        export TAPAS_PASS=$(cat "$D/private/local.pass")
    fi
    keytool -genkeypair -alias tapas -keyalg RSA -keysize 3072 -storetype PKCS12 -keystore "$key" -storepass:env TAPAS_PASS -dname "CN=XK Viewpoint Tapas 208 v2" -validity 3650
else
    if [[ -z "${TAPAS_PASS:-}" ]];then export TAPAS_PASS=$(cat "$D/private/local.pass"); fi
fi
apk="XKViewpoint-tapas208-v0.2.0.apk"
java -cp "$tmp/sign:$T/apksig.jar" Sign "$tmp/$apk" "$tmp/unsigned.apk" "$key"
"$T/aapt2" dump badging "$tmp/$apk" | sed -n '1,5p'
cp "$tmp/$apk" "$D/$apk"
sha256sum "$D/$apk"
