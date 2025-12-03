# Full-Stack CRM Template

A production-ready full-stack CRM template built with Domain-Driven Design (DDD), CQRS, and Domain Events. Perfect starting point for building enterprise-grade applications.

## 🚀 Use This Template

Click the **"Use this template"** button on GitHub to create a new repository from this template.

## ✨ Features

- **Clean Architecture**: Domain-Driven Design (DDD) with clear separation of concerns
- **CQRS Pattern**: Separate command and query handlers for optimal performance
- **Domain Events**: Event-driven architecture with EventStoreDB for audit trail
- **RESTful API**: Litestar-based backend with OpenAPI/Swagger documentation
- **Modern Frontend**: Expo (React Native) with responsive web and mobile layouts
- **Comprehensive Testing**: BDD tests (pytest-bdd) + E2E tests (Playwright)
- **Docker Support**: Full Docker Compose setup with hot reload for development
- **Database Fixtures**: CakePHP-style test database fixtures for reliable testing

## 🏗️ Architecture

- **Backend**: Litestar (Python) with DDD/CQRS
- **Database**: MySQL (read models) + EventStoreDB (event store)
- **Frontend**: Expo (React Native) web app with responsive layouts
- **Testing**: pytest_bdd (BDD) + Playwright (E2E) + pytest-cake-fixtures

## 📁 Project Structure

```
project/
├── backend/              # Litestar Python backend
│   ├── src/
│   │   ├── domain/       # Domain layer (DDD) - entities, value objects
│   │   ├── application/   # Application layer (CQRS) - commands, queries, handlers
│   │   ├── infrastructure/ # Infrastructure - repositories, event store, database
│   │   ├── api/          # Litestar API routes
│   │   ├── di/           # Dependency injection configuration
│   │   └── lib/          # Shared libraries (domain events)
│   ├── tests/
│   │   ├── bdd/          # pytest_bdd tests (Gherkin features)
│   │   └── e2e/          # Playwright E2E tests
│   └── openapi/          # OpenAPI spec generation and client generation
├── client/               # Expo web app
│   ├── src/
│   │   ├── screens/      # Screen components
│   │   ├── layouts/      # Responsive layouts (web/mobile)
│   │   ├── components/    # Reusable components
│   │   ├── hooks/        # Custom React hooks
│   │   ├── services/     # API service layer
│   │   └── generated/    # OpenAPI TypeScript client
└── docker-compose.yml    # MySQL + EventStoreDB + Backend + Frontend
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for frontend)
- Python 3.11+ and Poetry (for backend)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <your-project-name>
```

### 2. Configure Environment

Create a `.env` file in the project root with your configuration:

```bash
# Database configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=your_database
MYSQL_DATABASE_TEST=your_database_test
MYSQL_USER=your_user
MYSQL_PASSWORD=your_password

# Backend configuration
BACKEND_PORT=8000

# EventStoreDB (optional, defaults work for Docker)
EVENTSTORE_HOST=eventstore
```

### 3. Start with Docker Compose

```bash
# Build and start all services
docker-compose up -d --build

# Check service status
docker-compose ps

# View logs
docker-compose logs -f backend
```

### 4. Access the Application

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000
- **API Health**: http://localhost:8000/health
- **Swagger UI**: http://localhost:8000/schema
- **EventStoreDB**: http://localhost:2113

## 💻 Development

### Development Mode (Hot Reload)

The Docker Compose setup supports hot reload for both backend and frontend:

- **Backend**: Source code is mounted as volume, changes are automatically reloaded
- **Frontend**: Built files are mounted, rebuild and refresh browser to see changes

**Workflow:**
1. Start services: `docker-compose up -d`
2. Edit backend code → changes apply automatically
3. Edit frontend code → rebuild → refresh browser

### Backend Development

```bash
cd backend

# Install dependencies
poetry install

# Run database migrations
alembic upgrade head

# Start development server
poetry run python -m uvicorn src.main:app --reload
```

### Frontend Development

```bash
cd client

# Install dependencies
npm install

# Generate TypeScript API client
cd ../backend/openapi
./generate_typescript_client.sh

# Start Expo dev server
cd ../../client
npm start
```

## 🧪 Testing

### E2E Tests (Full Stack)

```bash
# Start services first
docker-compose up -d

# Run E2E tests
cd backend
poetry run pytest tests/e2e/test_full_stack.py -v
```

### BDD Tests

```bash
cd backend
poetry run pytest tests/bdd/ -v
```

### API Tests

```bash
cd backend
poetry run pytest tests/e2e/test_api.py -v
```

### Database Fixtures

This template includes [pytest-cake-fixtures](https://github.com/tumurzakov/pytest_cake_fixtures) for CakePHP-style database fixtures:

```python
from pytest_cake_fixtures import with_cake_fixtures

@with_cake_fixtures(
    ["companies", "users"],
    mode="schema_and_data"
)
async def test_with_production_data():
    # Test code here
    pass
```

## 🐳 Docker Services

- **mysql**: MySQL 8.0 database (port 3306)
- **eventstore**: EventStoreDB for domain events (ports 2113, 1113)
- **backend**: Litestar Python API (port 8000) - hot reload enabled
- **frontend**: Expo web app served via nginx (port 8080)

## 📡 API Endpoints

- `GET /health` - Health check endpoint
- `GET /companies` - List companies (with pagination)
- `GET /companies/{id}` - Get company by ID
- `POST /companies` - Create company
- `PUT /companies/{id}` - Update company
- `DELETE /companies/{id}` - Delete company

## 🎨 Frontend Features

- **Responsive Design**: Separate layouts for web and mobile devices
- **Device Detection**: Automatic layout switching based on screen size
- **Shared Components**: Reusable UI components for both platforms
- **TypeScript**: Full type safety with generated API client

## 📚 Key Concepts

### Domain-Driven Design (DDD)

- **Domain Layer**: Core business logic and entities
- **Application Layer**: Use cases, commands, and queries
- **Infrastructure Layer**: External concerns (database, APIs)

### CQRS (Command Query Responsibility Segregation)

- **Commands**: Mutations that change state (Create, Update, Delete)
- **Queries**: Read operations that don't modify state
- **Separate Handlers**: Optimized for each operation type

### Domain Events

- Events are emitted when domain state changes
- Events are stored in EventStoreDB for audit trail
- Events can be used for projections and integrations

## 🔧 Configuration

### Environment Variables

Key environment variables:

- `MYSQL_HOST` - MySQL host
- `MYSQL_PORT` - MySQL port
- `MYSQL_DATABASE` - Production database name
- `MYSQL_DATABASE_TEST` - Test database name
- `MYSQL_USER` - Database user
- `MYSQL_PASSWORD` - Database password
- `EVENTSTORE_HOST` - EventStoreDB host
- `BACKEND_PORT` - Backend API port

## 📝 Next Steps

After cloning this template:

1. **Update project name**: Replace "TimCRM" with your project name
2. **Configure environment**: Set up `.env` file with your settings
3. **Customize domain**: Modify domain entities in `backend/src/domain/`
4. **Add features**: Extend the application with your business logic
5. **Update frontend**: Customize UI components and layouts
6. **Set up CI/CD**: Configure GitHub Actions or your preferred CI/CD

## 🤝 Contributing

This is a template repository. Feel free to:

- Fork and customize for your needs
- Report issues or suggest improvements
- Submit pull requests with enhancements

## 📄 License

This template is provided as-is. Customize the license to match your project needs.

## 🙏 Acknowledgments

- Built with [Litestar](https://litestar.dev/)
- Frontend powered by [Expo](https://expo.dev/)
- Testing with [pytest](https://pytest.org/) and [Playwright](https://playwright.dev/)
- Database fixtures with [pytest-cake-fixtures](https://github.com/tumurzakov/pytest_cake_fixtures)

---

**Happy Coding! 🚀**
