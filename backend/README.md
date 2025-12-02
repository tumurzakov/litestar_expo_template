# TimCRM Backend

Backend implementation using Litestar with RESTful API.

## Structure

- `src/domain/` - Domain layer with entities
- `src/application/` - Application layer with commands/queries
- `src/infrastructure/` - Infrastructure layer (MySQL database, repositories)
- `src/api/` - Litestar API routes
- `tests/bdd/` - BDD tests with pytest_bdd
- `tests/e2e/` - E2E tests with Playwright

## Running

```bash
poetry install
poetry run python -m uvicorn src.main:app --reload
```

## Testing

```bash
# BDD tests
poetry run pytest tests/bdd/

# E2E tests
poetry run pytest tests/e2e/
```

