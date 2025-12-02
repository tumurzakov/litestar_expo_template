# Building Mobile Apps from Expo

This guide covers building both Android APK and iOS IPA from the Expo app.

## Prerequisites

1. Install EAS CLI:
```bash
npm install -g eas-cli
```

2. Login to Expo:
```bash
eas login
```

---

## Android APK

### Method 1: EAS Build (Cloud - Recommended)

Build APK in the cloud (requires Expo account):

```bash
cd client
npm run build:android
```

Or directly:
```bash
eas build --platform android --profile preview
```

### Method 2: EAS Build (Local)

Build APK locally (requires Docker and Android SDK):

```bash
cd client
npm run build:apk
```

Or directly:
```bash
eas build --platform android --profile preview --local
```

### Method 3: Local Native Build

Generate native Android project and build locally:

```bash
cd client
./build_apk_local.sh
```

Or manually:
```bash
cd client
npm run prebuild:android
cd android
./gradlew assembleRelease
```

The APK will be in: `android/app/build/outputs/apk/release/app-release.apk`

**Note:** Requires Android SDK to be installed and `ANDROID_HOME` environment variable set.

---

## iOS IPA

### Method 1: EAS Build (Cloud - Recommended)

Build IPA in the cloud (requires Expo account and Apple Developer account):

```bash
cd client
npm run build:ios
```

Or directly:
```bash
eas build --platform ios --profile preview
```

**Note:** For App Store distribution, you'll need:
- Apple Developer account ($99/year)
- Configured certificates and provisioning profiles in EAS

### Method 2: EAS Build (Local)

Build IPA locally (requires macOS, Xcode, and Apple Developer account):

```bash
cd client
npm run build:ipa
```

Or directly:
```bash
eas build --platform ios --profile preview --local
```

### Method 3: Local Native Build (macOS only)

Generate native iOS project and build locally:

```bash
cd client
./build_ios_local.sh
```

Or manually:
```bash
cd client
npm run prebuild:ios
cd ios
pod install
xcodebuild -workspace TimCRM.xcworkspace -scheme TimCRM -configuration Release
```

**Requirements:**
- macOS (iOS builds only work on macOS)
- Xcode installed from App Store
- CocoaPods: `sudo gem install cocoapods`
- For device builds: Apple Developer account and code signing setup

**Output locations:**
- Simulator: `ios/build/Build/Products/Release-iphonesimulator/TimCRM.app`
- Device: `ios/build/Build/Products/Release-iphoneos/TimCRM.app`

---

## Configuration

### Android

- Package name: `com.timcrm.app`
- Configuration: `app.json` → `android` section
- Build profiles: `eas.json` → `build.preview.android`

### iOS

- Bundle identifier: `com.timcrm.app`
- Configuration: `app.json` → `ios` section
- Build profiles: `eas.json` → `build.preview.ios`

---

## Notes

### Android

- For local builds, you need Android SDK and Gradle installed
- Cloud builds are easier but require Expo account
- APK will be signed with a debug key by default (for production, configure signing in `eas.json`)

### iOS

- iOS builds can only be done on macOS
- For App Store distribution, you need an Apple Developer account
- Simulator builds don't require code signing
- Device builds require code signing and provisioning profiles
- EAS Build can handle code signing automatically if configured

### General

- EAS Build (cloud) is the easiest method but requires Expo account
- Local builds give more control but require platform-specific tools
- For production releases, use EAS Build with proper signing configuration

---

## Troubleshooting

### Android

- **"ANDROID_HOME not set"**: Install Android SDK and set `ANDROID_HOME` environment variable
- **"Gradle build failed"**: Check `android/build.gradle` and ensure all dependencies are compatible
- **"APK not signed"**: Configure signing in `eas.json` or use `keytool` to create a keystore

### iOS

- **"Xcode not found"**: Install Xcode from App Store and run `xcode-select --install`
- **"CocoaPods not found"**: Install with `sudo gem install cocoapods`
- **"Code signing error"**: Configure Apple Developer account and provisioning profiles in Xcode or EAS
- **"Simulator build works but device doesn't"**: Device builds require code signing and provisioning profiles

