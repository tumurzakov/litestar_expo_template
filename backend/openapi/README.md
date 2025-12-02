# OpenAPI Specification and Client Generation

This directory contains scripts for generating OpenAPI specification and Dart client.

## Generating OpenAPI Specification

To generate the OpenAPI JSON specification:

```bash
cd backend
python openapi/generate_spec.py
```

The specification will be saved to `openapi/openapi.json`.

You can also access the OpenAPI schema at runtime:
- Swagger UI: `http://localhost:8000/schema/swagger`
- OpenAPI JSON: `http://localhost:8000/schema/openapi.json`

## Generating Dart Client

### Prerequisites

Install OpenAPI Generator:

```bash
npm install -g @openapitools/openapi-generator-cli
```

Or use Docker:

```bash
docker pull openapitools/openapi-generator-cli
```

### Generate Client

```bash
cd backend
./openapi/generate_dart_client.sh
```

The Dart client will be generated in `client/lib/generated/api`.

### Using Docker (Alternative)

If you don't have Node.js installed:

```bash
cd backend
docker run --rm \
  -v $(pwd)/openapi:/local/openapi \
  -v $(pwd)/../client/lib/generated:/local/output \
  openapitools/openapi-generator-cli generate \
    -i /local/openapi/openapi.json \
    -g dart \
    -o /local/output/api \
    --additional-properties=pubName=timcrm_api,pubVersion=1.0.0,pubDescription="TimCRM API Client"
```

## OpenAPI Features

The API includes:
- Complete endpoint documentation
- Request/response models
- Pagination parameters
- Error responses
- Tags for grouping endpoints

## Integration with Flutter

After generating the client:

1. Add the generated package to your Flutter project's `pubspec.yaml`:

```yaml
dependencies:
  timcrm_api:
    path: lib/generated/api
```

2. Import and use the client:

```dart
import 'package:timcrm_api/api.dart';

final api = DefaultApi(basePath: 'http://localhost:8000');
final companies = await api.companiesListCompanies(page: 1, pageSize: 20);
```
