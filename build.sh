#!/bin/sh
# Vidro 27 build helper for Ubuntu 24.04.
set -eu

cd "$(dirname "$0")"
ROOT=$PWD
BASE=v0.14.0
PATCH="$ROOT/patches/ios-27.3.1.diff"

if [ -z "${ANDROID_HOME:-}" ]; then
  echo "ANDROID_HOME must point to an installed Android SDK." >&2
  exit 1
fi

for command in curl git go java patch python3; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "Required command not found: $command" >&2
    exit 1
  fi
done

if [ ! -x "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" ]; then
  echo "Android SDK command-line tools were not found under ANDROID_HOME=$ANDROID_HOME." >&2
  exit 1
fi

if [ ! -d "$ROOT/upstream/.git" ]; then
  if [ -e "$ROOT/upstream" ]; then
    echo "$ROOT/upstream exists but is not an iDroid Git checkout." >&2
    exit 1
  fi
  git clone --depth 1 --branch "$BASE" https://github.com/tiann/iDroid.git "$ROOT/upstream"
fi

"$ANDROID_HOME"/cmdline-tools/latest/bin/sdkmanager \
  "ndk;29.0.14206865" "build-tools;35.0.0" >/dev/null
export ANDROID_NDK="$ANDROID_HOME/ndk/29.0.14206865"
sudo apt-get update -qq
sudo apt-get install -y -qq ninja-build patch zlib1g-dev

(
  cd "$ROOT/upstream"
  if git apply --reverse --check "$PATCH" >/dev/null 2>&1; then
    echo "iOS 27.3.1 source patch is already applied."
  else
    git apply --check "$PATCH"
    git apply "$PATCH"
  fi
  sh scripts/build.sh
  sh scripts/build-fwprep.sh android
)

curl -sSfLo "$ROOT/base.apk" "https://github.com/tiann/iDroid/releases/download/$BASE/iDroid-$BASE.apk"
curl -sSfLo "$ROOT/apktool.jar" "https://github.com/iBotPeaches/Apktool/releases/download/v2.11.1/apktool_2.11.1.jar"
java -jar "$ROOT/apktool.jar" d -f -q "$ROOT/base.apk" -o "$ROOT/dec"

(
  cd "$ROOT/dec"
  python3 "$ROOT/scripts/rebrand.py"
  python3 "$ROOT/scripts/ios2731.py"
  python3 "$ROOT/scripts/fps.py"
)
BOOT_ANIMATION=$(find "$ROOT/dec" -type f -path '*/dev/idroid/panel/BootAnimation.smali' -print -quit)
if [ -z "$BOOT_ANIMATION" ]; then
  echo "BootAnimation.smali was not found in the decoded APK." >&2
  exit 1
fi
patch --no-backup-if-mismatch "$BOOT_ANIMATION" < "$ROOT/patches/boot.diff"

"$ANDROID_NDK"/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip --strip-debug \
  -o "$ROOT/dec/lib/arm64-v8a/libikernel.so" "$ROOT/upstream/build/android/ikernel"
cp "$ROOT/upstream/build/android/fwprep" "$ROOT/dec/lib/arm64-v8a/libfwprep.so"
test -s "$ROOT/dec/lib/arm64-v8a/libikernel.so"
test -s "$ROOT/dec/lib/arm64-v8a/libfwprep.so"

java -jar "$ROOT/apktool.jar" b -q "$ROOT/dec" -o "$ROOT/unsigned.apk"
BT=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)
"$BT"/zipalign -P 16 -f 4 "$ROOT/unsigned.apk" "$ROOT/aligned.apk"

if [ -n "${KEYSTORE_B64:-}" ] && [ -n "${KEY_PASS:-}" ]; then
  echo "$KEYSTORE_B64" | base64 -d > "$ROOT/key.jks"
else
  if [ -n "${KEYSTORE_B64:-}" ] || [ -n "${KEY_PASS:-}" ]; then
    echo "Warning: KEYSTORE_B64 and KEY_PASS must both be configured; using a temporary key." >&2
  fi
  export KEY_PASS=temporaria
  keytool -genkeypair -keystore "$ROOT/key.jks" -alias vidro -keyalg RSA -validity 30 \
    -storepass "$KEY_PASS" -keypass "$KEY_PASS" -dname CN=teste
fi

"$BT"/apksigner sign --ks "$ROOT/key.jks" --ks-key-alias vidro --ks-pass "env:KEY_PASS" \
  --out "$ROOT/Vidro27.apk" "$ROOT/aligned.apk"
"$BT"/apksigner verify --verbose --print-certs "$ROOT/Vidro27.apk"
