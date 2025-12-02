"""Pytest configuration for E2E tests."""
import pytest
import subprocess
import time
import os
import asyncio


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
def start_services():
    """Start docker services for E2E tests."""
    # Check if services are already running
    try:
        subprocess.run(
            ["docker", "compose", "ps", "-q"],
            check=True,
            capture_output=True
        )
    except subprocess.CalledProcessError:
        # Start services
        subprocess.run(
            ["docker", "compose", "up", "-d"],
            cwd=os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        )
        # Wait for services to be ready
        time.sleep(10)


@pytest.fixture(scope="session", autouse=True)
def start_backend():
    """Start backend server for E2E tests."""
    import subprocess
    import os
    
    # Start backend in background
    backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    process = subprocess.Popen(
        ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=backend_dir
    )
    
    # Wait for server to start
    time.sleep(5)
    
    yield
    
    # Stop backend
    process.terminate()
    process.wait()

