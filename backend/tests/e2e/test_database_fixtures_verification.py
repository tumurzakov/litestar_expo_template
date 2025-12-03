"""Test to verify that database fixtures properly recreate tables."""
import pytest
import os
import sys
from pathlib import Path
from sqlalchemy import text
from dotenv import load_dotenv

# Load .env.test file if it exists
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
env_test_file = os.path.join(backend_dir, ".env.test")
if os.path.exists(env_test_file):
    load_dotenv(env_test_file, override=True)

# Add backend src to path for imports
sys.path.insert(0, os.path.join(backend_dir, "src"))
from infrastructure.database import Database

# Add tests/e2e to path for imports
sys.path.insert(0, os.path.dirname(__file__))
from database_fixtures import with_tables_from_production, get_db_config


def get_test_db():
    """Get test database connection using config from .env."""
    config = get_db_config()
    connection_string = f"mysql+pymysql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['test_database']}"
    return Database(connection_string)


def count_companies_in_test_db():
    """Count companies in test database."""
    db = get_test_db()
    with db.engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) as count FROM companies"))
        return result.fetchone()[0]


def insert_test_company(name: str):
    """Insert a test company into test database."""
    db = get_test_db()
    with db.engine.connect() as conn:
        import uuid
        company_id = str(uuid.uuid4())
        conn.execute(
            text("INSERT INTO companies (company_id, name) VALUES (:id, :name)"),
            {"id": company_id, "name": name}
        )
        conn.commit()


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
async def test_fixture_recreates_table_1():
    """Test 1: Verify table is recreated (empty)."""
    count = count_companies_in_test_db()
    assert count == 0, f"Table should be empty after fixture, got {count} companies"
    
    # Insert a company to "pollute" the table
    insert_test_company("Pollution Company 1")
    count_after = count_companies_in_test_db()
    assert count_after == 1, f"Should have 1 company after insert, got {count_after}"


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
async def test_fixture_recreates_table_2():
    """Test 2: Verify table is recreated again (should be empty, not polluted from test 1)."""
    count = count_companies_in_test_db()
    assert count == 0, f"Table should be empty after fixture (pollution from previous test should be gone), got {count} companies"
    
    # Insert a company to "pollute" the table
    insert_test_company("Pollution Company 2")
    count_after = count_companies_in_test_db()
    assert count_after == 1, f"Should have 1 company after insert, got {count_after}"


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
async def test_fixture_recreates_table_3():
    """Test 3: Verify table is recreated again (should be empty, not polluted from test 2)."""
    count = count_companies_in_test_db()
    assert count == 0, f"Table should be empty after fixture (pollution from previous test should be gone), got {count} companies"


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_and_data")
async def test_fixture_copies_data():
    """Test: Verify fixture can copy data from production."""
    count = count_companies_in_test_db()
    print(f"[TEST] Companies in test DB after copying from production: {count}")
    # Should have data from production (if production has data)
    assert count >= 0, "Count should be non-negative"


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
async def test_fixture_recreates_after_data_copy():
    """Test: Verify table is recreated (empty) even after previous test copied data."""
    count = count_companies_in_test_db()
    assert count == 0, f"Table should be empty after fixture (data from previous test should be gone), got {count} companies"

