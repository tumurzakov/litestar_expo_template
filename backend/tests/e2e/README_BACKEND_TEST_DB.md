# Backend Test Database Configuration

## Overview

When running E2E tests, the backend automatically switches to use the test database (`timcrm_test`) instead of the production database (`timcrm`). This ensures that:

1. **Tests don't affect production data** - All test operations happen on test database
2. **Test isolation** - Each test starts with a clean test database
3. **Safe testing** - Production database remains untouched

## How It Works

### Automatic Configuration

When you run E2E tests, the `start_services` fixture in `conftest.py`:

1. **Detects running services** - Checks if Docker Compose services are already running
2. **Applies test configuration** - Uses `docker-compose.test.yml` override file
3. **Restarts backend** - Restarts backend container with `MYSQL_DATABASE=timcrm_test`
4. **Verifies configuration** - Checks that backend is using test database

### Docker Compose Override

The `docker-compose.test.yml` file overrides the backend service configuration:

```yaml
services:
  backend:
    environment:
      MYSQL_DATABASE: timcrm_test  # Override to use test database
```

This file is automatically used when running tests via the `-f docker-compose.yml -f docker-compose.test.yml` flags.

### Backend Entrypoint

The `docker-entrypoint.sh` script:

1. **Reads `MYSQL_DATABASE`** environment variable
2. **Runs migrations** on the specified database (test or production)
3. **Logs which database** is being used

## Usage

### Running Tests

Simply run E2E tests as usual:

```bash
pytest tests/e2e/
```

The backend will automatically switch to test database.

### Manual Verification

Check which database backend is using:

```bash
docker-compose exec backend env | grep MYSQL_DATABASE
# Should show: MYSQL_DATABASE=timcrm_test
```

### Restoring to Production Database

After tests, you can restore backend to production database:

```bash
docker-compose up -d --force-recreate backend
```

Or the fixture can be configured to auto-restore (see `conftest.py`).

## Benefits

1. **Safety**: Production data is never touched by tests
2. **Isolation**: Tests run in completely separate database
3. **Flexibility**: Easy to switch between test and production databases
4. **CI/CD Ready**: Works seamlessly in automated test environments

## Notes

- Test database (`timcrm_test`) is automatically created by MySQL init script
- Migrations are automatically applied to test database
- Backend restarts when tests start (may take a few seconds)
- Production database remains unchanged during tests

