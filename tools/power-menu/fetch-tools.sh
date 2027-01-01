#!/usr/bin/env bash
# Linux x86_64, Java 21. Download tools from their publishers, not via Magisk.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .tool
cd .tool
fetch() {
    if [ ! -f "$1" ]; then curl --fail --location --retry 2 --silent --show-error -o "$1" "$2"; fi
    printf '%s  %s\n' "$3" "$1" | sha256sum --check -
}
fetch build.zip https://dl.google.com/android/repository/build-tools_r34-linux.zip e858c4b60069d0431051b225d384413b1643e1289b00a4825aed347f25bd510f
fetch platform.zip https://dl.google.com/android/repository/platform-33-ext5_r01.zip 3d6189a18d0cebd4e518b8728de0e6b940d95c96b57316769dd56ee2d1708d10
fetch ecj.jar https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.38.0/ecj-3.38.0.jar 97c566b120009c203a2fc8b291f4a9adbc171cf1ccb70f06f6b4e1828c00ce8e
fetch xposed-api-82.jar https://api.xposed.info/de/robv/android/xposed/api/82/api-82.jar f48c635f1c7469fdec0e00ad2ea0b7a6b2f5b55065784a35b7ca3a84615e8e25
unzip -qo build.zip '*/aapt' '*/lib/apksigner.jar' '*/lib/d8.jar' '*/lib64/*'
unzip -joq platform.zip '*/android.jar'
