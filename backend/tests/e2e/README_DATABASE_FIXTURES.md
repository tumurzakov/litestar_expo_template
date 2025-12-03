# Database Fixtures Decorator

## Overview

The `@with_tables_from_production` decorator allows you to copy tables from the production/main database to the test database before running a test. This is similar to CakePHP's test database setup where you specify which tables to copy.

## Usage

### Basic Usage

```python
from tests.e2e.database_fixtures import with_tables_from_production

@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_and_data")
async def test_something(page: Page):
    # Test code here
    # companies table is copied from production DB with data
    pass
```

### Copy Schema Only (Empty Tables)

```python
@with_tables_from_production(["companies"], mode="schema_only")
async def test_with_empty_table(page: Page):
    # companies table exists but is empty
    # Useful for testing with known initial state
    pass
```

### Copy Schema and Data

```python
@with_tables_from_production(["companies", "users"], mode="schema_and_data")
async def test_with_production_data(page: Page):
    # companies and users tables have production data
    # Useful for testing with realistic data
    pass
```

### Restore After Test

```python
@with_tables_from_production(["companies"], mode="schema_and_data", restore_after=True)
async def test_that_modifies_data(page: Page):
    # Test modifies companies table
    # After test, table is restored to original state
    # Useful when you want to keep data for other tests
    pass
```

### Multiple Tables with Different Modes

```python
@with_tables_from_production(["companies"], mode="schema_only")
@with_tables_from_production(["users"], mode="schema_and_data")
async def test_mixed(page: Page):
    # companies: schema only (empty)
    # users: schema and data (has production data)
    pass
```

## Parameters

- `tables` (List[str]): List of table names to copy from production to test database
- `mode` (Literal["schema_only", "schema_and_data"]): 
  - `"schema_only"`: Copy only table structure (empty table)
  - `"schema_and_data"`: Copy table structure and all data
- `restore_after` (bool): If True, restore test database to original state after test

## How It Works

1. **Before test**: 
   - Connects to production database (`MYSQL_DATABASE`)
   - Connects to test database (`MYSQL_DATABASE_TEST`)
   - Copies specified tables from production to test
   - If `restore_after=True`, saves original test database state

2. **During test**: 
   - Test runs with copied tables in test database
   - Production database is not modified

3. **After test**:
   - If `restore_after=True`, restores test database to original state
   - Otherwise, test database keeps modified state (will be cleaned by `clean_database` fixture)

## Examples

See `test_database_fixtures_example.py` for complete examples.

## Best Practices

1. **Use `schema_only`** when you need empty tables with known structure
2. **Use `schema_and_data`** when you need realistic test data
3. **Use `restore_after=True`** when test modifies data but you want to keep it for other tests
4. **Combine with `clean_database` fixture**: The `clean_database` fixture runs before each test, so tables copied by decorator will be available

## Notes

- Tables are copied **after** `clean_database` fixture runs
- If table doesn't exist in production, decorator will fail
- Large tables may take time to copy - consider using `schema_only` for better performance
- Decorator works with any MySQL table, not just those defined in SQLAlchemy models

