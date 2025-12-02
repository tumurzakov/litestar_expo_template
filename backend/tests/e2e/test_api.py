"""Playwright E2E tests for API."""
import pytest
from playwright.async_api import async_playwright, APIRequestContext
import json
import os
from uuid import UUID
from src.infrastructure.event_store import EventStoreRepository


@pytest.fixture(scope="function")
async def api_context():
    """Create API request context."""
    async with async_playwright() as p:
        context = await p.request.new_context(
            base_url="http://localhost:8000"
        )
        yield context
        await context.dispose()


@pytest.fixture(scope="function")
async def event_store():
    """Create EventStore repository for reading events."""
    host = os.getenv("EVENTSTORE_HOST", "localhost")
    port = int(os.getenv("EVENTSTORE_PORT", "2113"))
    return EventStoreRepository(host=host, port=port)


@pytest.mark.asyncio
async def test_create_company(api_context: APIRequestContext, event_store: EventStoreRepository):
    """Test creating a company and verify event is created."""
    import uuid
    company_id = uuid.uuid4()
    
    response = await api_context.post(
        "/companies",
        data=json.dumps({"name": "Test Company"}),
        headers={"Content-Type": "application/json"}
    )
    
    assert response.status == 201
    # Create endpoint doesn't return body, so we need to get company_id from events or use a known ID
    # For testing, we'll create and then list to find it, or use event store
    # Actually, let's create and then get by listing or checking events
    
    # Wait a bit for event to be persisted (EventStore is eventually consistent)
    import asyncio
    await asyncio.sleep(0.5)
    
    # Get the company ID from listing (since create doesn't return it)
    list_response = await api_context.get("/companies")
    assert list_response.status == 200
    companies = (await list_response.json())["companies"]
    test_company = next((c for c in companies if c["name"] == "Test Company"), None)
    assert test_company is not None, "Company not found after creation"
    company_id = UUID(test_company["id"])
    
    # Verify event was created in EventStore
    events = await event_store.get_events(company_id)
    assert len(events) == 1, f"Expected 1 event, got {len(events)}"
    assert events[0]["type"] == "CompanyCreated"
    assert events[0]["data"]["name"] == "Test Company"
    assert events[0]["data"]["id"] == str(company_id)
    
    return str(company_id)


@pytest.mark.asyncio
async def test_get_company(api_context: APIRequestContext):
    """Test getting a company."""
    # First create a company
    create_response = await api_context.post(
        "/companies",
        data=json.dumps({"name": "Get Test Company"}),
        headers={"Content-Type": "application/json"}
    )
    assert create_response.status == 201
    # Create doesn't return body, get company_id from listing
    list_response = await api_context.get("/companies")
    companies = (await list_response.json())["companies"]
    test_company = next((c for c in companies if c["name"] == "Get Test Company"), None)
    assert test_company is not None
    company_id = test_company["id"]
    
    # Then get it
    get_response = await api_context.get(f"/companies/{company_id}")
    assert get_response.status == 200
    data = await get_response.json()
    assert data["id"] == company_id
    assert data["name"] == "Get Test Company"


@pytest.mark.asyncio
async def test_list_companies(api_context: APIRequestContext):
    """Test listing companies."""
    # Create a few companies
    for i in range(3):
        await api_context.post(
            "/companies",
            data=json.dumps({"name": f"List Test Company {i}"}),
            headers={"Content-Type": "application/json"}
        )
    
    # List them
    list_response = await api_context.get("/companies")
    assert list_response.status == 200
    data = await list_response.json()
    assert "companies" in data
    assert len(data["companies"]) >= 3


@pytest.mark.asyncio
async def test_update_company(api_context: APIRequestContext, event_store: EventStoreRepository):
    """Test updating a company and verify event is created."""
    # Create a company
    create_response = await api_context.post(
        "/companies",
        data=json.dumps({"name": "Original Name"}),
        headers={"Content-Type": "application/json"}
    )
    assert create_response.status == 201
    
    # Get company ID from listing
    list_response = await api_context.get("/companies")
    companies = (await list_response.json())["companies"]
    test_company = next((c for c in companies if c["name"] == "Original Name"), None)
    assert test_company is not None
    company_id_str = test_company["id"]
    company_id = UUID(company_id_str)
    
    # Update it
    update_response = await api_context.put(
        f"/companies/{company_id_str}",
        data=json.dumps({"name": "Updated Name"}),
        headers={"Content-Type": "application/json"}
    )
    assert update_response.status == 200
    # Update endpoint doesn't return body
    
    # Verify the update
    get_response = await api_context.get(f"/companies/{company_id_str}")
    assert get_response.status == 200
    data = await get_response.json()
    assert data["name"] == "Updated Name"
    
    # Wait a bit for events to be persisted
    import asyncio
    await asyncio.sleep(0.5)
    
    # Verify events: should have CompanyCreated and CompanyNameChanged
    events = await event_store.get_events(company_id)
    assert len(events) >= 2, f"Expected at least 2 events, got {len(events)}"
    event_types = [e["type"] for e in events]
    assert "CompanyCreated" in event_types
    assert "CompanyNameChanged" in event_types
    
    # Verify CompanyNameChanged event data
    name_changed_events = [e for e in events if e["type"] == "CompanyNameChanged"]
    assert len(name_changed_events) >= 1
    assert name_changed_events[-1]["data"]["name"] == "Updated Name"


@pytest.mark.asyncio
async def test_delete_company(api_context: APIRequestContext, event_store: EventStoreRepository):
    """Test deleting a company and verify event is created."""
    # Create a company
    create_response = await api_context.post(
        "/companies",
        data=json.dumps({"name": "Delete Test Company"}),
        headers={"Content-Type": "application/json"}
    )
    assert create_response.status == 201
    # Get company_id from listing
    list_response = await api_context.get("/companies")
    companies = (await list_response.json())["companies"]
    test_company = next((c for c in companies if c["name"] == "Delete Test Company"), None)
    assert test_company is not None
    company_id_str = test_company["id"]
    company_id = UUID(company_id_str)
    
    # Delete it
    delete_response = await api_context.delete(f"/companies/{company_id_str}")
    assert delete_response.status == 204
    
    # Wait a bit for events to be persisted
    import asyncio
    await asyncio.sleep(0.5)
    
    # Verify events: should have CompanyCreated and CompanyDeleted
    events = await event_store.get_events(company_id)
    assert len(events) >= 2, f"Expected at least 2 events, got {len(events)}"
    event_types = [e["type"] for e in events]
    assert "CompanyCreated" in event_types
    assert "CompanyDeleted" in event_types
    
    # Verify CompanyDeleted event data
    deleted_events = [e for e in events if e["type"] == "CompanyDeleted"]
    assert len(deleted_events) >= 1
    assert deleted_events[-1]["data"]["id"] == str(company_id)


@pytest.mark.asyncio
async def test_get_nonexistent_company(api_context: APIRequestContext):
    """Test getting a nonexistent company."""
    import uuid
    nonexistent_id = str(uuid.uuid4())
    
    response = await api_context.get(f"/companies/{nonexistent_id}")
    assert response.status == 404


@pytest.mark.asyncio
async def test_pagination_default(api_context: APIRequestContext):
    """Test pagination with default parameters."""
    # Create some companies
    for i in range(5):
        await api_context.post(
            "/companies",
            data=json.dumps({"name": f"Pagination Test Company {i}"}),
            headers={"Content-Type": "application/json"}
        )
    
    # Get first page with default pagination
    response = await api_context.get("/companies")
    assert response.status == 200
    data = await response.json()
    
    assert "companies" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert "total_pages" in data
    
    # Default should be page=1, page_size=20
    assert data["page"] == 1
    assert data["page_size"] == 20
    assert data["total"] >= 5
    assert len(data["companies"]) <= data["page_size"]


@pytest.mark.asyncio
async def test_pagination_custom_params(api_context: APIRequestContext):
    """Test pagination with custom page and page_size."""
    # Create enough companies for pagination
    for i in range(15):
        await api_context.post(
            "/companies",
            data=json.dumps({"name": f"Pagination Custom Company {i}"}),
            headers={"Content-Type": "application/json"}
        )
    
    # Get second page with page_size=5
    response = await api_context.get("/companies?page=2&page_size=5")
    assert response.status == 200
    data = await response.json()
    
    assert data["page"] == 2
    assert data["page_size"] == 5
    assert len(data["companies"]) <= 5
    assert data["total"] >= 15
    
    # Calculate expected total_pages
    expected_total_pages = (data["total"] + data["page_size"] - 1) // data["page_size"] if data["total"] > 0 else 0
    assert data["total_pages"] == expected_total_pages


@pytest.mark.asyncio
async def test_pagination_first_page(api_context: APIRequestContext):
    """Test pagination first page."""
    # Create companies
    for i in range(10):
        await api_context.post(
            "/companies",
            data=json.dumps({"name": f"First Page Company {i}"}),
            headers={"Content-Type": "application/json"}
        )
    
    # Get first page
    response = await api_context.get("/companies?page=1&page_size=5")
    assert response.status == 200
    data = await response.json()
    
    assert data["page"] == 1
    assert data["page_size"] == 5
    assert len(data["companies"]) == 5
    assert data["total_pages"] >= 2


@pytest.mark.asyncio
async def test_pagination_last_page(api_context: APIRequestContext):
    """Test pagination last page."""
    # Create companies
    for i in range(12):
        await api_context.post(
            "/companies",
            data=json.dumps({"name": f"Last Page Company {i}"}),
            headers={"Content-Type": "application/json"}
        )
    
    # Get total first to calculate last page
    first_response = await api_context.get("/companies?page=1&page_size=5")
    first_data = await first_response.json()
    total = first_data["total"]
    total_pages = first_data["total_pages"]
    
    # Get last page
    response = await api_context.get(f"/companies?page={total_pages}&page_size=5")
    assert response.status == 200
    data = await response.json()
    
    assert data["page"] == total_pages
    assert data["page_size"] == 5
    assert data["total"] == total
    assert len(data["companies"]) <= 5  # Last page may have fewer items


@pytest.mark.asyncio
async def test_pagination_empty_result(api_context: APIRequestContext):
    """Test pagination with page beyond available data."""
    # Get a page that doesn't exist (assuming we have some companies from previous tests)
    response = await api_context.get("/companies?page=9999&page_size=10")
    assert response.status == 200
    data = await response.json()
    
    # If page is beyond available data, it should still return the requested page number
    # but with empty results
    assert data["page"] == 9999 or data["page"] == 1  # May default to 1 if validation fails
    assert data["page_size"] == 10
    assert len(data["companies"]) == 0
    assert data["total_pages"] >= 0


@pytest.mark.asyncio
async def test_pagination_validation(api_context: APIRequestContext):
    """Test pagination parameter validation."""
    # Note: Litestar may handle validation differently, so we test what actually happens
    # Test invalid page (should be >= 1) - may default to 1 or return validation error
    response = await api_context.get("/companies?page=0&page_size=10")
    data = await response.json()
    # Either validation error (422) or default to valid value
    assert response.status in (200, 422)
    if response.status == 200:
        assert data["page"] >= 1  # Should default to valid value
    
    # Test invalid page_size (should be >= 1) - may default or return validation error
    response = await api_context.get("/companies?page=1&page_size=0")
    assert response.status in (200, 422)
    if response.status == 200:
        data = await response.json()
        assert data["page_size"] >= 1  # Should default to valid value
    
    # Test page_size too large (should be <= 100) - may cap or return validation error
    response = await api_context.get("/companies?page=1&page_size=101")
    assert response.status in (200, 422)
    if response.status == 200:
        data = await response.json()
        assert data["page_size"] <= 100  # Should cap to max value

