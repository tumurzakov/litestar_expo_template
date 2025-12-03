"""Full-stack E2E tests for TimCRM using Playwright."""
import pytest
import time
import os
import sys
from playwright.async_api import Page, async_playwright

# Add tests/e2e to path for imports
sys.path.insert(0, os.path.dirname(__file__))
from database_fixtures import with_tables_from_production


@pytest.fixture(scope="function")
async def page():
    """Create a Playwright page with error tracking."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        # Track console errors and failed requests
        console_errors = []
        failed_requests = []
        
        def handle_console(msg):
            if msg.type == "error":
                console_errors.append(msg.text)
        
        def handle_request_failed(request):
            failed_requests.append({
                "url": request.url,
                "failure": request.failure
            })
        
        page.on("console", handle_console)
        page.on("requestfailed", handle_request_failed)
        
        yield page
        
        # Check for errors after test
        if console_errors:
            pytest.fail(f"Console errors detected: {console_errors}")
        if failed_requests:
            pytest.fail(f"Failed requests: {failed_requests}")
        
        await context.close()
        await browser.close()


async def wait_for_expo_app(page: Page, timeout: int = 30000):
    """Wait for Expo app to load and be ready."""
    # Wait for page to load
    await page.goto("http://localhost:8080", wait_until="networkidle", timeout=timeout)
    
    # Wait for React/Expo content to appear
    # Look for common Expo/React Native Web elements
    max_wait = timeout // 1000
    for attempt in range(max_wait):
        try:
            # Check for React root or common Expo elements
            body = await page.locator("body").inner_text()
            if "TimCRM" in body or "Welcome" in body or "Companies" in body:
                await page.wait_for_timeout(2000)  # Give React time to render
                return
        except:
            pass
        await page.wait_for_timeout(1000)
    
    # If we get here, take a screenshot for debugging
    await page.screenshot(path="expo_app_load_failed.png")
    pytest.fail("Expo app did not load in time")


@pytest.mark.asyncio
async def test_homepage_loads(page: Page):
    """Test that the homepage loads correctly."""
    await wait_for_expo_app(page)
    
    # Check for basic content
    body_text = await page.locator("body").inner_text()
    assert "TimCRM" in body_text, "Homepage should contain 'TimCRM'"


@pytest.mark.asyncio
@with_tables_from_production(["companies"], mode="schema_only")
async def test_create_company(page: Page):
    """Test creating a company through the UI."""
    await wait_for_expo_app(page)

    # Navigate to Companies list
    companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
    if await companies_link.is_visible(timeout=3000):
        await companies_link.click()
        await page.wait_for_timeout(2000)
    else:
        assert False, "Companies link not visible"
    
     # Navigate to Create Company form
    create_company_link = page.locator("text=Create Company").first
    if await companies_link.is_visible(timeout=3000):
        await create_company_link.click()
        await page.wait_for_timeout(2000)
    else:
        assert False, "Create company link not visible"

    # Fill in company name
    company_unique_name = f"Test Company {int(time.time())}"
    company_name_input = page.locator("input[placeholder='Enter company name']").first
    if await company_name_input.is_visible(timeout=3000):
        await company_name_input.fill(company_unique_name)
        await page.wait_for_timeout(2000)
    else:
        assert False, "Company name input not visible"

    # Submit form
    # Use data-testid to target the specific button on this screen
    # (avoiding "Create Company" text from previous hidden screens)
    submit_button = page.locator('[data-testid="create-company-button"]')
    if await submit_button.count() == 0:
         submit_button = page.locator("text=Create Company").last

    if await submit_button.is_visible(timeout=3000):
        await submit_button.click()
        await page.wait_for_timeout(2000)
    else:
        assert False, "Submit button not visible (likely found hidden element from previous screen)"

    # Check for company in API
    companies_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    data = await companies_response.json()
    companies = data.get("companies", [])
    company_names = [c.get("name") for c in companies]
    assert company_unique_name in company_names, f"Company '{company_unique_name}' not found in API list: {company_names}"