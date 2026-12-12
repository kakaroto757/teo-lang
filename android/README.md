# TEO CODE para Android (APK)

O **`TeoCode-Android.apk`** (anexo da release) é o TEO CODE Mobile empacotado:
uma casca Android nativa (WebView) com o editor e o mini-interpretador Téo
(`docs/app.html` + `docs/teo-mini.js`) embutidos nos assets — funciona
**offline**, sem servidor.

- `src/ai/teo/code/MainActivity.java` — a única tela: um WebView em tela cheia
  carregando `file:///android_asset/app.html` (botão voltar navega pra trás).
- `res/mipmap-*/ic_launcher.png` — ícone do app (gerado do logo oficial).
- `AndroidManifest.xml` — pacote `ai.teo.code`, minSdk 24, sem permissões
  além de INTERNET (nem ela é usada offline).

## Gerar o APK de novo

Pré-requisitos: **JDK 17+** e **Android SDK** com
`platforms;android-35` + `build-tools;35.0.0` (via `sdkmanager`).
Ajuste `JAVA_HOME`/`ANDROID_HOME` se não estiverem nos padrões
(`~/.cache/androidbuild/`) e rode:

```bash
bash android/gerar_apk.sh
# sai dist/TeoCode-Android.apk (assinado com chave debug local)
adb install -r dist/TeoCode-Android.apk
```

O script compila a Activity com `javac` contra o `android.jar`, empacota
recursos/assets com `aapt2`, converte pra DEX com `d8`, alinha com `zipalign`
e assina com `apksigner` — sem Gradle/Android Studio. A chave
`android/debug.keystore` é local (está no `.gitignore`); para publicar em
lojas, assine com sua própria chave de release.
