#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
src=src/dev/xk/viewpoint
java --module jdk.compiler/com.sun.tools.javac.Main -source 8 -target 8 -Xlint:-options -d "$d" tests/android/util/Log.java tests/android/graphics/Matrix.java "$src/Stock.java" "$src/Profile.java" "$src/ViewpointMatrix.java" tests/TestMotion.java
java -cp "$d" dev.xk.viewpoint.TestMotion "$@"
