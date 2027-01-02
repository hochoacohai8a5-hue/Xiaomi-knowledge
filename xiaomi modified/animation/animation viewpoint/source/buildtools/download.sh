#!/usr/bin/env bash
set -euo pipefail
dest=${1:-tools}
mkdir -p "$dest"
cd "$dest"
fetch() {
    curl --fail --location --retry 3 --connect-timeout 12 --max-time 150 --silent --show-error "$2" -o "$1.tmp"
    mv "$1.tmp" "$1"
}
g=https://dl.google.com/dl/android/maven2/com/android/tools
fetch ecj.jar https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.40.0/ecj-3.40.0.jar
fetch platform.zip https://dl.google.com/android/repository/platform-35_r02.zip
echo "0988cacad01b38a18a47bac14a0695f246bc76c1b06c0eeb8eb0dc825ab0c8e0  platform.zip" | sha256sum -c -
unzip -p platform.zip android-35/android.jar > android.jar
fetch xposed82.jar https://api.xposed.info/de/robv/android/xposed/api/82/api-82.jar
fetch r8.jar "$g/r8/8.7.18/r8-8.7.18.jar"
fetch apksig.jar "$g/build/apksig/8.7.3/apksig-8.7.3.jar"
fetch aapt2.jar "$g/build/aapt2/8.7.3-12006047/aapt2-8.7.3-12006047-linux.jar"
echo "028916a040b58f34c9c89984e1bc48f8da6581662014f2b66391860def8b9c36  aapt2.jar" | sha256sum -c -
unzip -po aapt2.jar aapt2 >aapt2
chmod +x aapt2
