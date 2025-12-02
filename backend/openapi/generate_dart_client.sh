#!/bin/bash
# Generate Dart client from OpenAPI specification

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENAPI_DIR="$SCRIPT_DIR"
CLIENT_DIR="$SCRIPT_DIR/../../client"

# Generate OpenAPI spec first
echo "Generating OpenAPI specification..."
cd "$SCRIPT_DIR/.."
python openapi/generate_spec.py

# Check if openapi-generator is available
GENERATOR_CMD=""
if command -v openapi-generator &> /dev/null; then
    GENERATOR_CMD="openapi-generator"
elif command -v openapi-generator-cli &> /dev/null; then
    GENERATOR_CMD="openapi-generator-cli"
elif command -v npx &> /dev/null; then
    GENERATOR_CMD="npx @openapitools/openapi-generator-cli"
else
    echo "Error: openapi-generator not found."
    echo "Please install it using one of the following methods:"
    echo "  1. npm install -g @openapitools/openapi-generator-cli"
    echo "  2. Or use Docker: docker run --rm -v \$(pwd):/local openapitools/openapi-generator-cli generate ..."
    exit 1
fi

# Create output directory
mkdir -p "$CLIENT_DIR/lib/generated/api"

# Generate Dart client
echo "Generating Dart client using $GENERATOR_CMD..."
$GENERATOR_CMD generate \
    -i "$OPENAPI_DIR/openapi.json" \
    -g dart \
    -o "$CLIENT_DIR/lib/generated/api" \
    --additional-properties=pubName=timcrm_api,pubVersion=1.0.0,pubDescription=TimCRM_API_Client

echo ""
echo "✓ Dart client generated at $CLIENT_DIR/lib/generated/api"
echo ""
echo "Next steps:"
echo "  1. cd $CLIENT_DIR"
echo "  2. Add the generated package to pubspec.yaml or use it as a local dependency"
