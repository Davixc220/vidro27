# Vidro 27

iOS 27.3.1 dentro de um app Android, sem root. Versão modificada do [iDroid](https://github.com/tiann/iDroid) 0.14.0 (GPL-3.0),
com o iOS 27.3.1 portado de [x86sim/iDroid](https://github.com/x86sim/iDroid). Sem vínculo com o iDroid, a Apple ou o Google.

**Estado: experimental.** Esta base 0.14.0 ainda não foi testada em aparelho.

## Baixar APK de teste
[Vidro27.apk](https://github.com/Davixc220/vidro27/releases/download/vidro27-test-2026-12-31/Vidro27.apk).
Esta versão usa uma chave de assinatura temporária; desinstale-a antes de instalar outra compilação.

## Compilar
1. Em Settings → Secrets → Actions, crie `KEYSTORE_B64` (`base64 -w0 vidro27.jks`) e `KEY_PASS`.
2. Actions → APK → Run workflow. Baixe o artefato `Vidro27`.

Sem os segredos, o APK é assinado com uma chave temporária e não instala por cima de outra versão.
Para compilar localmente em Ubuntu 24.04, instale o Android SDK (com `ANDROID_HOME` definido), Go, Java e Python 3 e execute `./build.sh`.

## Requisitos
arm64, 6 GB de RAM (8 GB recomendado), 50 GB livres, Android 11+ e GPU compatível.

## Limitações
Ainda sem os patches de código do 27.2.1 para o 27.3.1: apps de terceiros em tela cheia, papel de parede a partir de foto,
busca na Biblioteca de Apps, correção do seletor de apps, AirPlay e Bluetooth. Apps baixados da App Store (criptografados) não rodam.

## Licença
GPL-3.0-or-later. O app não contém software da Apple: o firmware é baixado dos servidores dela, sob a licença dela.
