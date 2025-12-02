#!/bin/bash
# Build Android APK from Expo app

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building Android APK from Expo app ==="

# Check if EAS CLI is installed
if ! command -v eas &> /dev/null; then
    echo "Installing EAS CLI..."
    npm install -g eas-cli
fi

# Login to Expo (if not already logged in)
echo "Checking Expo login status..."
if ! eas whoami &> /dev/null; then
    echo "Please login to Expo:"
    eas login
fi

# Build APK using EAS Build
echo "Building APK..."
eas build --platform android --profile preview --local

echo ""
echo "=== Build complete ==="
echo "APK file location will be shown above"

