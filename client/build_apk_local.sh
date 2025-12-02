#!/bin/bash
# Build Android APK locally using expo prebuild

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building Android APK locally ==="

# Check if we have Android SDK
if [ -z "$ANDROID_HOME" ] && [ -z "$ANDROID_SDK_ROOT" ]; then
    echo "Warning: ANDROID_HOME or ANDROID_SDK_ROOT not set"
    echo "You may need to install Android SDK"
fi

# Install dependencies
echo "Installing dependencies..."
npm install

# Generate native Android project
echo "Generating native Android project..."
npx expo prebuild --platform android --clean

# Build APK
echo "Building APK..."
cd android

# Check if gradlew exists
if [ ! -f "./gradlew" ]; then
    echo "Error: gradlew not found. Prebuild may have failed."
    exit 1
fi

# Make gradlew executable
chmod +x ./gradlew

# Build release APK
./gradlew assembleRelease

cd ..

# Find APK
APK_PATH=$(find android/app/build/outputs/apk/release -name "*.apk" | head -1)

if [ -n "$APK_PATH" ]; then
    echo ""
    echo "=== Build complete ==="
    echo "APK location: $APK_PATH"
    echo ""
    echo "To install on device:"
    echo "  adb install $APK_PATH"
else
    echo "Error: APK not found"
    exit 1
fi

