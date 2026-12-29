#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
TOOLS="$HOME/workspace/android-tools"
export JAVA_HOME="${JAVA_HOME:-$TOOLS/jdk-17.0.21.1+2}"
export ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$TOOLS/sdk}}"
export PATH="$JAVA_HOME/bin:$PATH"
BT="$ANDROID_HOME/build-tools/35.0.0"
PLATFORM="$ANDROID_HOME/platforms/android-35/android.jar"
OUT="$ROOT/build"
rm -rf "$OUT"
mkdir -p "$OUT/classes" "$OUT/dex" "$OUT/apk"
"$BT/aapt2" compile --dir "$ROOT/app/src/main/res" -o "$OUT/resources.zip" 2>/dev/null || true
if [ -f "$OUT/resources.zip" ]; then
  "$BT/aapt2" link -o "$OUT/apk/unsigned.apk" -I "$PLATFORM" --manifest "$ROOT/app/src/main/AndroidManifest.xml" --min-sdk-version 24 --target-sdk-version 35 "$OUT/resources.zip"
else
  "$BT/aapt2" link -o "$OUT/apk/unsigned.apk" -I "$PLATFORM" --manifest "$ROOT/app/src/main/AndroidManifest.xml" --min-sdk-version 24 --target-sdk-version 35
fi
"$JAVA_HOME/bin/javac" -encoding UTF-8 -source 17 -target 17 -classpath "$PLATFORM" -d "$OUT/classes" "$ROOT/app/src/main/java/com/rad/medicalai/MainActivity.java"
"$BT/d8" --lib "$PLATFORM" --min-api 24 --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
cd "$OUT/apk"
cp unsigned.apk app.apk
zip -q app.apk -j "$OUT/dex/classes.dex"
"$BT/zipalign" -f 4 app.apk aligned.apk
if [ ! -f "$ROOT/debug.keystore" ]; then
  "$JAVA_HOME/bin/keytool" -genkeypair -keystore "$ROOT/debug.keystore" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Medical AI,C=IR"
fi
"$BT/apksigner" sign --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true --ks "$ROOT/debug.keystore" --ks-pass pass:android --key-pass pass:android --out "$ROOT/medical-ai.apk" aligned.apk
"$BT/apksigner" verify --verbose "$ROOT/medical-ai.apk"
ls -lh "$ROOT/medical-ai.apk"
