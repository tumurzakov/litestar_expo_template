# Dependency Injection Module

This module contains all dependency injection providers organized by domain/feature.

## Structure

- `infrastructure.py` - Base infrastructure dependencies (database, event store, etc.)
- `company.py` - Company-related dependencies (repository, command handlers, query handlers)

## Usage

Dependencies are registered at the Router level in route files. For example:

```python
from ..di.infrastructure import provide_database, provide_event_store
from ..di.company import provide_company_repository

company_router = Router(
    path="/",
    route_handlers=[...],
    dependencies={
        "database": Provide(provide_database, sync_to_thread=False),
        "event_store": Provide(provide_event_store, sync_to_thread=False),
        "repository": Provide(provide_company_repository, sync_to_thread=False),
    }
)
```

## Adding New Dependencies

1. Create a new file in `di/` for your domain (e.g., `di/deal.py` for deals)
2. Define provider functions that accept dependencies as parameters
3. Import and register them in the appropriate router

## Dependency Resolution

Litestar automatically resolves dependencies by matching parameter names:
- If `provide_company_repository(database: Database, event_store: EventStoreRepository)` is defined
- And `"database"` and `"event_store"` are registered in dependencies
- Litestar will inject them automatically

