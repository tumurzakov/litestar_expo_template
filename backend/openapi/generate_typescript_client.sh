#!/bin/bash
# Generate TypeScript client from OpenAPI specification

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
mkdir -p "$CLIENT_DIR/src/generated/api"

# Generate TypeScript client
echo "Generating TypeScript client using $GENERATOR_CMD..."
$GENERATOR_CMD generate \
    -i "$OPENAPI_DIR/openapi.json" \
    -g typescript-axios \
    -o "$CLIENT_DIR/src/generated/api" \
    --additional-properties=npmName=timcrm-api,npmVersion=1.0.0,withInterfaces=true,withSeparateModelsAndApi=true,modelPackage=models,apiPackage=api

echo ""
echo "✓ TypeScript client generated at $CLIENT_DIR/src/generated/api"
echo ""
echo "Next steps:"
echo "  1. cd $CLIENT_DIR"
echo "  2. Install dependencies: npm install"
echo "  3. Import and use the generated API client"

