#!/usr/bin/env bash
# Run with bash. Never source this script in an SSH session.
(
set -euo pipefail
umask 077
case "${1:-}" in
    fly|native) target=11727 ;;
    icon|pace) target=11770 ;;
    *) echo "bash build.sh {fly|native|icon|pace} /path/to/original-MiuiHome.apk" >&2; exit 2 ;;
esac
[[ $# == 2 && -f $2 ]] || { echo "Supply the unmodified Launcher APK" >&2; exit 2; }
profile=$1
home=$(realpath -- "$2")
cd "$(dirname "$0")"
want=$(awk -F'"' '/static final String APK_HASH =/{print $2}' "src/$target/Policy.java")
[[ $(sha256sum < "$home" | cut -d' ' -f1) == "$want" ]] || { echo "Wrong MiuiHome for $target" >&2; exit 1; }
python3 ../check_tapas_apks.py "$home"
[[ $(uname -sm) == "Linux x86_64" ]] || { echo "Need Linux x86_64 build host" >&2; exit 1; }
T=${TAPAS_TOOLS:-"$PWD/tools"}
if [[ ! -x "$T/aapt2" ]]; then bash buildtools/download.sh "$T"; fi
T=$(realpath "$T")
sums="$PWD/buildtools/SHA256SUMS"
(cd "$T"; sha256sum -c "$sums")
D="$PWD/out"
mkdir -p "$D"
tmp=$(mktemp -d "$D/build.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/sign"
echo "package dev.xk.tapaskitchen; final class Profile { static final String NAME=\"$profile\"; }" > "$tmp/Profile.java"
sed "s/PROFILE/$target-$profile/g" AndroidManifest.xml > "$tmp/AndroidManifest.xml"
java -jar "$T/ecj.jar" -1.8 -proc:none -bootclasspath "$T/android.jar" -cp "$T/xposed82.jar" \
    -d "$tmp/classes" src/Entry.java src/"$target"/*.java "$tmp/Profile.java"
java -Xmx768m -cp "$T/r8.jar" com.android.tools.r8.D8 --release --min-api 35 \
    --lib "$T/android.jar" --classpath "$T/xposed82.jar" --output "$tmp" "$tmp"/classes/dev/xk/tapaskitchen/*.class
"$T/aapt2" compile --dir res -o "$tmp/resources.zip"
"$T/aapt2" link -I "$T/android.jar" --manifest "$tmp/AndroidManifest.xml" -A assets "$tmp/resources.zip" -o "$tmp/res.apk"
python3 buildtools/pack.py "$tmp"
java -jar "$T/ecj.jar" -17 -proc:none -cp "$T/apksig.jar" -d "$tmp/sign" buildtools/Sign.java
private="$HOME/.local/share/tapas-kitchen"
mkdir -p "$private"
chmod 700 "$private"
key="$private/motion.p12"
if [[ ! -f "$key" ]]; then
    [[ ! -e "$private/local.pass" ]] || { echo "Key missing. Recover the key first." >&2; exit 1; }
    openssl rand -hex 24 >"$private/local.pass"
    TAPAS_PASS=$(cat "$private/local.pass"); export TAPAS_PASS
    keytool -genkeypair -alias tapas -keyalg RSA -keysize 3072 -storetype PKCS12 \
        -keystore "$key" -storepass:env TAPAS_PASS -dname "CN=Tapas Kitchen Local Test" -validity 3650
else
    TAPAS_PASS=$(cat "$private/local.pass"); export TAPAS_PASS
fi
apk="kitchen-$target-$profile.apk"
java -cp "$tmp/sign:$T/apksig.jar" Sign "$tmp/$apk" "$tmp/unsigned.apk" "$key"
unset TAPAS_PASS
"$T/aapt2" dump badging "$tmp/$apk" | sed -n '1,4p'
mv "$tmp/$apk" "$D/$apk"
(cd "$D"; sha256sum "$apk" | tee "$apk.sha256")
)
