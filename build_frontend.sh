#!/bin/bash
# Build Flutter web app for development

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/client"

echo "=== Building Flutter web app ==="

# Check if Flutter is installed
if ! command -v flutter &> /dev/null; then
    echo "Error: Flutter is not installed. Please install Flutter SDK."
    exit 1
fi

# Enable web platform if not already enabled
if [ ! -d "web" ]; then
    echo "Enabling web platform..."
    flutter create . --platforms web
fi

# Get dependencies
echo "Getting Flutter dependencies..."
flutter pub get

# Build web app
echo "Building web app..."
flutter build web --release

echo "=== Build complete ==="
echo "Frontend files are in: client/build/web"
echo "They will be served by nginx in Docker container"

