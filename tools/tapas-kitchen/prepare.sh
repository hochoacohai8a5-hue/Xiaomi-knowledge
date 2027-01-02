#!/usr/bin/env bash
# Stage one verified stock APK. The output is private, never committed.
(
set -euo pipefail
umask 077
[[ $# == 2 && ( $1 == 11727 || $1 == 11770 ) ]] || {
    echo 'bash prepare.sh {11727|11770} {product-directory|product.img|full-ota.zip|original.apk}' >&2
    exit 2
}
target=$1
input=$(realpath -e -- "$2")
cd "$(dirname "$0")"
mkdir -p out/input
tmp=$(mktemp -d "$PWD/out/input/tmp.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
rel=priv-app/MiuiHome/MiuiHome.apk
if [[ -d $input ]]; then
    apk="$input/$rel"
elif [[ $input == *.apk ]]; then
    apk=$input
else
    case "$input" in
        *.zip|*/payload.bin)
            payload-dumper-go -p product -o "$tmp/images" "$input"
            img="$tmp/images/product.img" ;;
        *.img) img=$input ;;
        *) echo "Unknown input" >&2; exit 2 ;;
    esac
    kind=$(file -b -- "$img")
    case "$kind" in
        *EROFS*|*erofs*)
            fsck.erofs --extract="$tmp/product" "$img"
            apk="$tmp/product/$rel" ;;
        *ext4*)
            (cd "$tmp"; debugfs -R "dump /$rel home.apk" "$img")
            apk="$tmp/home.apk" ;;
        *) echo "Expected a raw EROFS or ext4 product image. Use a decoded product directory." >&2; exit 1 ;;
    esac
fi
cp -- "$apk" "$tmp/verified.apk"
want=$(awk -F'"' '/static final String APK_HASH =/{print $2}' "src/$target/Policy.java")
actual=$(sha256sum < "$tmp/verified.apk" | cut -d' ' -f1)
[[ "$actual" == "$want" ]] || { echo "Wrong APK for $target ($actual)" >&2; exit 1; }
python3 ../check_tapas_apks.py "$tmp/verified.apk"
mv -- "$tmp/verified.apk" "out/input/$target.apk"
echo "out/input/$target.apk  $actual"
)
