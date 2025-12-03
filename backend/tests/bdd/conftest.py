"""Pytest configuration for BDD tests."""
import pytest
import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv
from src.infrastructure.database import Database
from src.infrastructure.event_store_mysql import EventStoreMySQLRepository

# Load .env file from project root
backend_dir = Path(__file__).parent.parent.parent
project_root = backend_dir.parent
env_file = project_root / ".env.test"
if env_file.exists():
    load_dotenv(env_file, override=True)
    print(f"[BDD CONFIG] Loaded environment from {env_file}")
else:
    print(f"[BDD CONFIG] Warning: .env.test not found at {env_file}, using environment variables")

# Load step definitions as pytest plugins
pytest_plugins = [
    "tests.bdd.steps.company_steps",
]


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def database():
    """Create database connection."""
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    database_name = os.getenv("MYSQL_DATABASE_TEST", "timcrm")
    user = os.getenv("MYSQL_USER", "timcrm_user")
    password = os.getenv("MYSQL_PASSWORD", "timcrm_password")
    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database_name}"
    return Database(connection_string)


@pytest.fixture
def event_store(database):
    """Create MySQL EventStore repository."""
    return EventStoreMySQLRepository(database)

