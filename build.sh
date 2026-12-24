#!/bin/bash
# Переменные: T — папка с tools/ (android-4.1.1.4.jar, dalvik-dx-9.0.0_r3.jar, apksig-2.3.0.jar) и venv/ (pyaxml);
# FONT — распакованный npm-пакет @fontsource/ibm-plex-sans; KEY, KEYPASS, KEYALIAS — ключ подписи (в репозитории его нет)
set -e -o pipefail; cd "$(dirname "$0")"
python3 prep.py "$FONT"
rm -rf out && mkdir -p build out/cls out/stub out/sg; export JAVA_TOOL_OPTIONS= _JAVA_OPTIONS=
javac --release 8 -nowarn -d out/stub stub/android/webkit/*.java
javac --release 8 -nowarn -cp out/stub:$T/tools/android-4.1.1.4.jar -d out/cls src/ru/angio/rev/Main.java
java -cp $T/tools/dalvik-dx-9.0.0_r3.jar com.android.dx.command.Main --dex --min-sdk-version=24 --output=build/classes.dex out/cls
$T/venv/bin/python -c "import pyaxml;a=pyaxml.AXML();a.from_xml(open('AndroidManifest.xml').read());open('build/AndroidManifest.bin','wb').write(a.pack())"
cp icon.png build/; python3 mkapk.py build out/unsigned.apk
X="--add-exports java.base/sun.security.x509=ALL-UNNAMED --add-exports java.base/sun.security.pkcs=ALL-UNNAMED --add-exports java.base/sun.security.util=ALL-UNNAMED"
javac -nowarn -cp $T/tools/apksig-2.3.0.jar -d out/sg signer/*.java
java $X -cp out/sg:$T/tools/apksig-2.3.0.jar Sign "$KEY" "$KEYPASS" "$KEYALIAS" out/unsigned.apk out/app.apk
java $X -cp out/sg:$T/tools/apksig-2.3.0.jar Ver out/app.apk
