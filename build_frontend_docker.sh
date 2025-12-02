#!/bin/bash
# Build Flutter web app using Docker

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building Flutter web app using Docker ==="

# Build Flutter web app in Docker
docker run --rm \
  -v "$SCRIPT_DIR/client:/app" \
  -w /app \
  ghcr.io/cirruslabs/flutter:stable \
  bash -c "
    if [ ! -d 'web' ]; then
      flutter create . --platforms web
    fi
    flutter pub get
    flutter build web --release
  "

echo "=== Build complete ==="
echo "Frontend files are in: client/build/web"

