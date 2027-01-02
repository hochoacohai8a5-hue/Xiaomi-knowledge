#!/usr/bin/env bash
# Linux host only. This targets a local kit, never a connected phone.
set -euo pipefail
cd "$(dirname "$0")"
umask 077
apk=XKViewpoint-tapas208-v0.2.0.apk
bash source/tests/run.sh
bash source/build.sh
mkdir -p out
tmp=$(mktemp -d "$PWD/out/check.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
cp "source/out/$apk" vp.sh read-stock.py "$tmp/"
(
    cd "$tmp"
    sha256sum "$apk" vp.sh read-stock.py > SHA256SUMS
    sha256sum -c SHA256SUMS
)
bash source/tests/terminal.sh "$tmp"
# Only stage the four runtime files. Never copy source/out/private or the SDK.
mkdir -p out/local
cp "$tmp/$apk" "$tmp/vp.sh" "$tmp/read-stock.py" "$tmp/SHA256SUMS" out/local/
(cd out/local && sha256sum -c SHA256SUMS)
printf 'Local kit ready at %s/out/local\n' "$PWD"
