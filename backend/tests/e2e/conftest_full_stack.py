"""Configuration for full-stack E2E tests."""
import pytest
import time
import subprocess
import os
import signal
import requests
from pathlib import Path


@pytest.fixture(scope="session", autouse=True)
def docker_compose():
    """Start docker-compose services for full-stack tests."""
    compose_file = Path(__file__).parent.parent.parent.parent / "docker-compose.yml"
    
    # Start services
    subprocess.run(
        ["docker-compose", "-f", str(compose_file), "up", "-d", "--build"],
        check=True
    )
    
    # Wait for services to be ready
    max_retries = 60
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            # Check frontend
            response = requests.get("http://localhost:8080", timeout=5)
            if response.status_code == 200:
                # Check backend health
                response = requests.get("http://localhost:8080/api/health", timeout=5)
                if response.status_code == 200:
                    break
        except:
            pass
        
        retry_count += 1
        time.sleep(2)
    
    if retry_count >= max_retries:
        pytest.fail("Services did not start in time")
    
    yield
    
    # Cleanup - stop services
    subprocess.run(
        ["docker-compose", "-f", str(compose_file), "down", "-v"],
        check=False
    )

