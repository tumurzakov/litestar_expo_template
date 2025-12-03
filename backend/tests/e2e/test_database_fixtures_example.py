"""Example tests demonstrating database fixtures decorator."""
import pytest
from playwright.async_api import Page
from .database_fixtures import with_tables_from_production


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
async def test_with_schema_only(page: Page):
    """
    Example: Copy only table schema (structure) from production.
    Table will be empty in test database.
    """
    # Test code here
    # companies table exists but is empty
    pass


@pytest.mark.asyncio
@with_tables_from_production(
    ["companies"], 
    mode="schema_only",
    records={"companies": [{"id": 1, "name": "Test Company 1"}, {"id": 2, "name": "Test Company 2"}]}
)
async def test_with_custom_records(page: Page):
    """
    Example: Copy table schema and insert custom records.
    Table will have only the specified records.
    """
    # Test code here
    # companies table has schema from production + 2 custom records
    pass


@pytest.mark.asyncio
@with_tables_from_production(["companies", "users"], mode="schema_and_data")
async def test_with_data(page: Page):
    """
    Example: Copy table schema and data from production.
    Tables will have the same data as in production.
    """
    # Test code here
    # companies and users tables have production data
    pass


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_and_data", restore_after=True)
async def test_with_restore(page: Page):
    """
    Example: Copy table with data, run test, then restore original state.
    Useful when test modifies data but you want to keep it for other tests.
    """
    # Test code here
    # After test, companies table is restored to original state
    pass


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
@with_tables_from_production(["users"], mode="schema_and_data")
async def test_multiple_decorators(page: Page):
    """
    Example: Use multiple decorators for different tables with different modes.
    Note: Decorators are applied bottom-to-top, so this copies users first, then companies.
    """
    # Test code here
    # companies: schema only (empty)
    # users: schema and data (has production data)
    pass

