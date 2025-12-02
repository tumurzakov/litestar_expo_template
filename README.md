# TimCRM

A full-stack CRM system built with Domain-Driven Design (DDD), CQRS, and Domain Events.

## Architecture

- **Backend**: Litestar (Python) with DDD/CQRS
- **Database**: MySQL (read models) + EventStore DB (event store)
- **Frontend**: Flutter web app
- **Testing**: pytest_bdd (BDD) + Playwright (E2E)

## Project Structure

```
timcrm/
├── backend/              # Litestar Python backend
│   ├── src/
│   │   ├── domain/       # Domain layer (DDD)
│   │   ├── application/  # Application layer (CQRS)
│   │   ├── infrastructure/ # Infrastructure (EventStore, MySQL)
│   │   └── api/          # Litestar API routes
│   ├── tests/
│   │   ├── bdd/          # pytest_bdd tests
│   │   └── e2e/          # Playwright tests
│   └── openapi/          # OpenAPI spec generation
├── client/               # Flutter web app
│   └── lib/
│       └── generated/    # OpenAPI Dart client
└── docker-compose.yml    # MySQL + EventStore DB + Backend + Frontend
```

## Quick Start

### Using Docker Compose

1. Build Flutter web app (first time only):
```bash
./build_frontend.sh
```

2. Start all services:
```bash
docker-compose up -d --build
```

3. Wait for services to be ready:
```bash
# Check status
docker-compose ps

# Check logs
docker-compose logs backend
docker-compose logs frontend
```

4. Access the application:
- Frontend: http://localhost:8080
- Backend API: http://localhost:8000
- API Health: http://localhost:8000/health
- Swagger UI: http://localhost:8000/schema

### Development Mode (Hot Reload)

The Docker Compose setup is configured for development with hot reload:

- **Backend**: Source code is mounted as volume, changes are automatically reloaded (uvicorn --reload)
  - Edit files in `backend/src/` and changes will be reflected immediately
  - No need to rebuild Docker image or restart container
  
- **Frontend**: Built web files are mounted from `client/build/web`
  - Rebuild frontend with `./build_frontend.sh` when you make changes
  - Changes will be reflected immediately in the browser (refresh page)
  - No need to rebuild Docker image

**Workflow:**
1. Start services: `docker-compose up -d`
2. Edit backend code → changes apply automatically
3. Edit frontend code → run `./build_frontend.sh` → refresh browser

### Manual Setup

#### Backend

1. Start Docker services:
```bash
docker-compose up -d mysql eventstore
```

2. Install Python dependencies:
```bash
cd backend
poetry install
```

3. Run database migrations:
```bash
cd backend
alembic upgrade head
```

4. Start the backend server:
```bash
cd backend
poetry run python -m uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

#### Flutter Client

1. Generate OpenAPI spec and Dart client:
```bash
cd backend
python openapi/generate_spec.py
./openapi/generate_dart_client.sh
```

2. Install Flutter dependencies:
```bash
cd client
flutter pub get
```

3. Build web app:
```bash
./build_frontend.sh
```

4. Run the app locally (optional):
```bash
cd client
flutter run -d chrome
```

## Running Tests

### E2E Tests (Full Stack)

Run the full-stack E2E tests:
```bash
./run_e2e_tests.sh
```

Or manually:
```bash
# Start services
docker-compose up -d

# Run tests
cd backend
python -m pytest tests/e2e/test_full_stack.py -v
```

### BDD Tests

```bash
cd backend
python -m pytest tests/bdd/ -v
```

### API Tests

```bash
cd backend
python -m pytest tests/e2e/test_api.py -v
```

## Docker Services

- **mysql**: MySQL 8.0 database (port 3306)
- **eventstore**: EventStoreDB for domain events (ports 2113, 1113)
- **backend**: Litestar Python API (port 8000) - **hot reload enabled**
- **frontend**: Flutter web app served via nginx (port 8080) - **mounted from build/web**

## API Endpoints

- `GET /health` - Health check
- `GET /companies` - List companies (with pagination)
- `GET /companies/{id}` - Get company by ID
- `POST /companies` - Create company
- `PUT /companies/{id}` - Update company
- `DELETE /companies/{id}` - Delete company

## Notes

- The Flutter web app is configured to use `/api` prefix for API calls, which nginx proxies to the backend
- Domain events are saved to EventStoreDB for audit and projections
- The application uses standard RESTful CRUD with domain events for audit trail
- **Development mode**: Backend source code is mounted for hot reload, frontend build directory is mounted for quick updates
