#!/usr/bin/env bash
# Gera o APK do TEO CODE Mobile (Android) — sem Gradle/Android Studio.
#
# Pré-requisitos (exporte ou deixe nos padrões abaixo):
#   JAVA_HOME     JDK 17+ (com javac/keytool)
#   ANDROID_HOME  SDK com platforms;android-35 e build-tools;35.0.0
#                 (instale com: sdkmanager "platforms;android-35" "build-tools;35.0.0")
#
# Uso:  bash android/gerar_apk.sh
# Saída: dist/TeoCode-Android.apk (assinado com chave debug — ideal p/ testar;
# para publicar, troque a chave pela sua de release.)
set -euo pipefail

RAIZ=$(cd "$(dirname "$0")/.." && pwd)
ANDROID_HOME="${ANDROID_HOME:-$HOME/.cache/androidbuild/sdk}"
if [ -z "${JAVA_HOME:-}" ]; then
  JAVA_HOME=$(ls -d "$HOME"/.cache/androidbuild/jdk-*/ 2>/dev/null | head -1)
fi
export JAVA_HOME
BT="$ANDROID_HOME/build-tools/35.0.0"
ANDROID_JAR="$ANDROID_HOME/platforms/android-35/android.jar"
SALIDA="$RAIZ/dist/TeoCode-Android.apk"

for req in "$JAVA_HOME/bin/javac" "$ANDROID_JAR" "$BT/aapt2" "$BT/apksigner"; do
  [ -e "$req" ] || { echo "Falta: $req (ajuste JAVA_HOME/ANDROID_HOME)"; exit 1; }
done

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/assets" "$WORK/classes" "$WORK/dex"

# Web app (editor + mini-interpretador) entra como asset do APK.
cp "$RAIZ/docs/app.html" "$RAIZ/docs/teo-mini.js" "$RAIZ/docs/teo-logo.png" "$WORK/assets/"

# Compila a MainActivity (WebView) contra o android.jar.
"$JAVA_HOME/bin/javac" -cp "$ANDROID_JAR" -d "$WORK/classes" \
  "$RAIZ/android/src/ai/teo/code/MainActivity.java"

# Recursos + manifesto -> APK base (com assets e ícone).
"$BT/aapt2" compile --dir "$RAIZ/android/res" -o "$WORK/compiled.zip"
"$BT/aapt2" link -o "$WORK/unsigned.apk" -I "$ANDROID_JAR" \
  --manifest "$RAIZ/android/AndroidManifest.xml" \
  --min-sdk-version 24 --target-sdk-version 35 \
  --version-code 1 --version-name 1.2.3 \
  -A "$WORK/assets" "$WORK/compiled.zip"

# Código Java -> DEX (d8) e entra no APK.
"$JAVA_HOME/bin/java" -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 \
  --output "$WORK/dex" --lib "$ANDROID_JAR" $(find "$WORK/classes" -name '*.class')
python3 -c "import zipfile,sys; z=zipfile.ZipFile(sys.argv[1],'a'); z.write(sys.argv[2],'classes.dex'); z.close()" \
  "$WORK/unsigned.apk" "$WORK/dex/classes.dex"

# Alinha e assina (chave debug local em android/debug.keystore — não vai pro git).
"$BT/zipalign" -f 4 "$WORK/unsigned.apk" "$WORK/aligned.apk"
CHAVE="$RAIZ/android/debug.keystore"
if [ ! -f "$CHAVE" ]; then
  "$JAVA_HOME/bin/keytool" -genkeypair -keystore "$CHAVE" -alias teo \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass android -keypass android -dname "CN=Teo"
fi
mkdir -p "$(dirname "$SALIDA")"
"$BT/apksigner" sign --ks "$CHAVE" --ks-pass pass:android --key-pass pass:android \
  --out "$SALIDA" "$WORK/aligned.apk"
"$BT/apksigner" verify --print-certs "$SALIDA" >/dev/null

echo "APK pronto: $SALIDA"
echo "Instale com: adb install -r $SALIDA   (ou copie o .apk pro celular)"
