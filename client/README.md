# TimCRM Flutter Client

Flutter mobile application for TimCRM using the generated OpenAPI Dart client.

## Setup

1. Install Flutter dependencies:
```bash
cd client
flutter pub get
```

2. Make sure the backend API is running on `http://localhost:8000`

3. Run the app:
```bash
flutter run
```

## Features

- **Company Management**: Create, read, update, and delete companies
- **Pagination**: Load companies with pagination support
- **Pull to Refresh**: Refresh the company list
- **Load More**: Load additional pages of companies

## Project Structure

```
lib/
├── generated/
│   └── api/              # Auto-generated OpenAPI client
├── models/               # Domain models
├── providers/            # State management (Provider pattern)
├── screens/              # UI screens
│   ├── company_list_screen.dart
│   ├── company_detail_screen.dart
│   └── company_form_screen.dart
└── services/             # API service layer
    └── api_service.dart
```

## Regenerating API Client

When the backend API changes, regenerate the Dart client:

```bash
cd ../backend
./openapi/generate_dart_client.sh
```

Then update dependencies in Flutter:

```bash
cd ../client
flutter pub get
```

## API Service

The `ApiService` class wraps the generated OpenAPI client and provides:
- Type-safe API calls
- Error handling
- Pagination support
- Model conversion (from generated models to app models)

## State Management

The app uses the Provider pattern for state management:
- `CompanyProvider`: Manages company list state, loading, errors, and pagination
