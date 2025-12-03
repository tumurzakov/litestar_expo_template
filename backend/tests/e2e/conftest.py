"""Pytest configuration for E2E tests."""
import pytest
import subprocess
import time
import os
import asyncio
import sys
import requests
import logging
from pathlib import Path
from dotenv import load_dotenv

# Configure logging for pytest_cake_fixtures
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
# Set specific logger for pytest_cake_fixtures to DEBUG
pytest_cake_fixtures_logger = logging.getLogger('pytest_cake_fixtures')
pytest_cake_fixtures_logger.setLevel(logging.DEBUG)

# Load .env file from project root
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
project_root = os.path.dirname(backend_dir)  # Корень проекта (timcrm)
env_file = os.path.join(project_root, ".env.test")  # .env.test в корне проекта

if os.path.exists(env_file):
    load_dotenv(env_file, override=True)
    print(f"[TEST CONFIG] Loaded database config from {env_file}")
else:
    print(f"[TEST CONFIG] Warning: .env.test not found at {env_file}, using environment variables")

# Add backend src to path for imports
sys.path.insert(0, os.path.join(backend_dir, "src"))

def get_db_config():
    """Get database configuration from environment variables."""
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "database": os.getenv("MYSQL_DATABASE", "timcrm"),
        "test_database": os.getenv("MYSQL_DATABASE_TEST", "timcrm_test"),
        "user": os.getenv("MYSQL_USER", "timcrm_user"),
        "password": os.getenv("MYSQL_PASSWORD", "timcrm_password"),
    }


def check_backend_database(expected_db: str = None, max_retries: int = 10) -> dict:
    """
    Check which database backend is using via health endpoint.
    
    Args:
        expected_db: Expected database name (if None, uses test_database from config)
        max_retries: Maximum number of retry attempts
    
    Returns:
        dict with 'database', 'is_test_database', 'status' keys
    """
    if expected_db is None:
        config = get_db_config()
        expected_db = config["test_database"]
    
    for attempt in range(max_retries):
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                health_data = response.json()
                current_db = health_data.get("database", "unknown")
                is_test_db = health_data.get("is_test_database", False)
                
                return {
                    "database": current_db,
                    "is_test_database": is_test_db,
                    "status": "ok",
                    "matches_expected": current_db == expected_db
                }
            else:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return {
                    "database": "unknown",
                    "is_test_database": False,
                    "status": f"error_http_{response.status_code}",
                    "matches_expected": False
                }
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return {
                "database": "unknown",
                "is_test_database": False,
                "status": f"error_{type(e).__name__}",
                "matches_expected": False
            }
    
    return {
        "database": "unknown",
        "is_test_database": False,
        "status": "timeout",
        "matches_expected": False
    }


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
def start_services():
    """Start docker services for E2E tests with test database configuration."""
    # __file__ is backend/tests/e2e/conftest.py
    # Get absolute path and go up 4 levels: backend/tests/e2e -> backend/tests -> backend -> project root
    current_file = os.path.abspath(__file__)
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file))))
    compose_file = os.path.join(project_root, "docker-compose.yml")
    test_compose_file = os.path.join(project_root, "docker-compose.test.yml")
    
    # Verify files exist
    if not os.path.exists(compose_file):
        pytest.fail(f"docker-compose.yml not found at {compose_file}")
    if not os.path.exists(test_compose_file):
        pytest.fail(f"docker-compose.test.yml not found at {test_compose_file}")
    
    # Check if services are already running
    try:
        result = subprocess.run(
            ["docker", "compose", "-f", compose_file, "ps", "-q"],
            check=True,
            capture_output=True,
            cwd=project_root
        )
        services_running = len(result.stdout.strip()) > 0
    except subprocess.CalledProcessError:
        services_running = False
    
    # Start or restart services with test database configuration
    if services_running:
        # Restart backend with test database
        print("[TEST SETUP] Restarting backend with test database configuration...")
        result = subprocess.run(
            ["docker", "compose", "-f", compose_file, "-f", test_compose_file, 
             "up", "-d", "--force-recreate", "backend"],
            cwd=project_root,
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print(f"[TEST SETUP] Warning: Failed to restart backend: {result.stderr}")
    else:
        # Start all services with test database configuration
        print("[TEST SETUP] Starting services with test database configuration...")
        result = subprocess.run(
            ["docker", "compose", "-f", compose_file, "-f", test_compose_file, "up", "-d"],
            cwd=project_root,
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print(f"[TEST SETUP] Warning: Failed to start services: {result.stderr}")
    
    # Wait for services to be ready
    print("[TEST SETUP] Waiting for services to be ready...")
    time.sleep(10)
    
    # Get expected test database from config
    config = get_db_config()
    expected_test_db = config["test_database"]
    
    # Verify backend is using test database via health endpoint
    db_status = check_backend_database(expected_test_db)
    
    if db_status["matches_expected"] and db_status["is_test_database"]:
        print(f"[TEST SETUP] ✓ Backend is using test database: {db_status['database']}")
    else:
        print(f"[TEST SETUP] ⚠ Backend is using database: {db_status['database']} (expected: {expected_test_db})")
        print(f"[TEST SETUP] Restarting backend to switch to test database...")
        # Restart backend with test database
        subprocess.run(
            ["docker", "compose", "-f", compose_file, "-f", test_compose_file, 
             "up", "-d", "--force-recreate", "backend"],
            cwd=project_root,
            capture_output=True,
            text=True
        )
        time.sleep(10)  # Wait for backend to restart
        
        # Verify again
        db_status = check_backend_database(expected_test_db)
        if db_status["matches_expected"] and db_status["is_test_database"]:
            print(f"[TEST SETUP] ✓ Backend switched to test database: {db_status['database']}")
        else:
            pytest.fail(f"Failed to switch backend to test database. Current: {db_status['database']}, Status: {db_status['status']}")
    
    yield
    
    # Restore backend to production database after tests
    config = get_db_config()
    expected_prod_db = config["database"]
    
    print("[TEST TEARDOWN] Restoring backend to production database...")
    # Stop backend first to ensure clean restart
    subprocess.run(
        ["docker", "compose", "-f", compose_file, "stop", "backend"],
        cwd=project_root,
        capture_output=True,
        text=True
    )
    # Restart with production database (without test override)
    result = subprocess.run(
        ["docker", "compose", "-f", compose_file, "up", "-d", "--force-recreate", "backend"],
        cwd=project_root,
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print(f"[TEST TEARDOWN] Backend restored to production database ({expected_prod_db})")
        # Wait for backend to be ready
        time.sleep(5)
        # Verify restoration via health endpoint
        db_status = check_backend_database(expected_prod_db)
        if db_status["matches_expected"] and not db_status["is_test_database"]:
            print(f"[TEST TEARDOWN] ✓ Verified: Backend is using production database: {db_status['database']}")
        else:
            print(f"[TEST TEARDOWN] ⚠ Warning: Backend database is {db_status['database']}, expected {expected_prod_db}")
            # Try one more time
            time.sleep(3)
            db_status = check_backend_database(expected_prod_db)
            if db_status["matches_expected"]:
                print(f"[TEST TEARDOWN] ✓ Backend restored after retry: {db_status['database']}")
    else:
        print(f"[TEST TEARDOWN] Error: Failed to restore backend: {result.stderr}")
        # Try to restore anyway
        subprocess.run(
            ["docker", "compose", "-f", compose_file, "restart", "backend"],
            cwd=project_root,
            capture_output=True,
            text=True
        )