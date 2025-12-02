# TimCRM Client (Expo)

React Native client built with Expo and TypeScript.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Generate TypeScript API client:
```bash
cd ../backend/openapi
./generate_typescript_client.sh
```

3. Start development server:
```bash
npm start
```

## Development

- `npm start` - Start Expo dev server
- `npm run web` - Run on web
- `npm run android` - Run on Android
- `npm run ios` - Run on iOS

## API Client

The TypeScript API client is generated from OpenAPI specification and located in `src/generated/api/`.

To regenerate the client:
```bash
cd ../backend/openapi
./generate_typescript_client.sh
```

## Docker

### Development
```bash
docker-compose up expo-dev
```

### Production
```bash
docker-compose up frontend
```

