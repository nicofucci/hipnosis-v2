#!/bin/bash
set -e

# Setup paths
ADB="./platform-tools/adb"
SNDCPY_APK="./sndcpy.apk"
SNDCPY_PORT=28200
OUTPUT_FILE="session.flac"
SERIAL="58221FDCQ004D9"

# Ensure tools exist
if [ ! -f "$ADB" ]; then
    echo "Error: adb not found at $ADB"
    exit 1
fi

if [ ! -f "$SNDCPY_APK" ]; then
    echo "Error: sndcpy.apk not found at $SNDCPY_APK"
    exit 1
fi

echo "Waiting for device..."
"$ADB" -s "$SERIAL" wait-for-device

echo "Installing sndcpy..."
"$ADB" -s "$SERIAL" install -t -r -g "$SNDCPY_APK" || {
    echo "Uninstalling existing version first..."
    "$ADB" -s "$SERIAL" uninstall com.rom1v.sndcpy
    "$ADB" -s "$SERIAL" install -t -g "$SNDCPY_APK"
}

echo "Granting permissions..."
"$ADB" -s "$SERIAL" shell appops set com.rom1v.sndcpy PROJECT_MEDIA allow

echo "Forwarding port..."
"$ADB" -s "$SERIAL" forward tcp:$SNDCPY_PORT localabstract:sndcpy

echo "Starting sndcpy app..."
"$ADB" -s "$SERIAL" shell am start com.rom1v.sndcpy/.MainActivity

echo "Waiting for app to start..."
sleep 2

echo "Starting recording to $OUTPUT_FILE..."
ffmpeg -y -f s16le -ar 48000 -ac 2 -i tcp://localhost:$SNDCPY_PORT "$OUTPUT_FILE"
