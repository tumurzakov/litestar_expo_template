#!/bin/bash
# Build iOS app locally using expo prebuild

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building iOS app locally ==="

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "Error: iOS builds can only be done on macOS"
    exit 1
fi

# Check if Xcode is installed
if ! command -v xcodebuild &> /dev/null; then
    echo "Error: Xcode is not installed. Please install Xcode from the App Store."
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
npm install

# Generate native iOS project
echo "Generating native iOS project..."
npx expo prebuild --platform ios --clean

# Check if ios directory exists
if [ ! -d "ios" ]; then
    echo "Error: ios directory not found. Prebuild may have failed."
    exit 1
fi

cd ios

# Install CocoaPods dependencies
echo "Installing CocoaPods dependencies..."
if ! command -v pod &> /dev/null; then
    echo "Error: CocoaPods is not installed. Install it with: sudo gem install cocoapods"
    exit 1
fi

pod install

# Build for simulator
echo "Building for iOS Simulator..."
xcodebuild -workspace TimCRM.xcworkspace \
    -scheme TimCRM \
    -configuration Release \
    -sdk iphonesimulator \
    -derivedDataPath build \
    CODE_SIGNING_ALLOWED=NO

echo ""
echo "=== Build complete ==="
echo "Simulator build is in: ios/build/Build/Products/Release-iphonesimulator/TimCRM.app"

# Option to build for device (requires signing)
read -p "Do you want to build for device? (requires code signing) [y/N]: " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Building for iOS device..."
    xcodebuild -workspace TimCRM.xcworkspace \
        -scheme TimCRM \
        -configuration Release \
        -sdk iphoneos \
        -derivedDataPath build \
        CODE_SIGN_IDENTITY="iPhone Developer" \
        DEVELOPMENT_TEAM="" \
        PROVISIONING_PROFILE_SPECIFIER=""
    
    echo "Device build is in: ios/build/Build/Products/Release-iphoneos/TimCRM.app"
    echo ""
    echo "To create IPA:"
    echo "  xcodebuild -exportArchive -archivePath <path> -exportPath <path> -exportOptionsPlist <plist>"
fi

