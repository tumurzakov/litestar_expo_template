"""Pytest configuration for BDD tests."""
import pytest
import asyncio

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

