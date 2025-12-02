"""Full-stack E2E tests for TimCRM using Playwright."""
import pytest
import time
from playwright.async_api import Page, async_playwright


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
async def test_create_company(page: Page):
    """Test creating a company through the UI."""
    await wait_for_expo_app(page)
    
    # Navigate to Companies list
    try:
        companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
        if await companies_link.is_visible(timeout=3000):
            await companies_link.click()
            await page.wait_for_timeout(3000)
    except:
        pass  # Already on companies list or link not found
    
    # Wait for companies list to be ready
    await page.wait_for_timeout(2000)
    
    # Get initial company count
    initial_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    initial_data = await initial_response.json()
    initial_count = len(initial_data.get("companies", []))
    
    # Click the add button - try multiple selectors
    add_button = (
        page.locator("text='+ Add'")
        .or_(page.locator("text=Create Company"))
        .or_(page.locator("text=Add Company"))
        .or_(page.locator("button:has-text('Create')"))
        .or_(page.locator("button:has-text('Add')"))
        .first
    )
    await add_button.wait_for(state="attached", timeout=15000)
    await add_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await add_button.evaluate("element => element.click()")
    await page.wait_for_timeout(3000)
    
    # Wait for form to appear
    create_form = page.locator("text=Create Company").or_(page.locator("text=Edit Company")).first
    await create_form.wait_for(state="attached", timeout=10000)
    await page.wait_for_timeout(1000)
    
    # Fill in the form
    company_name = f"Test Company {int(time.time())}"
    input_field = page.locator('input[type="text"]').or_(page.locator('input')).or_(page.locator('textarea')).first
    await input_field.wait_for(state="attached", timeout=15000)
    
    # Clear and fill input
    await input_field.click()
    await page.wait_for_timeout(300)
    await input_field.fill('')
    await page.wait_for_timeout(500)
    await input_field.fill(company_name)
    await page.wait_for_timeout(1000)
    
    # Verify input was filled
    input_value = await input_field.input_value()
    assert input_value == company_name, f"Input should contain {company_name}, got {input_value}"
    
    # Submit the form - look for button with Create text
    submit_button = (
        page.locator("button:has-text('Create Company')")
        .or_(page.locator("button:has-text('Create')"))
        .or_(page.locator("text='Create Company'"))
        .or_(page.locator("text='Create'"))
        .or_(page.locator("text='Save'"))
        .first
    )
    await submit_button.wait_for(state="attached", timeout=10000)
    await submit_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    
    # Click submit and wait for navigation
    await submit_button.evaluate("element => element.click()")
    
    # Wait for navigation back to list (form should disappear)
    await page.wait_for_timeout(3000)
    
    # Wait for list to refresh and company to appear
    max_wait = 15
    for attempt in range(max_wait):
        await page.wait_for_timeout(1000)
        check_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
        check_data = await check_response.json()
        current_count = len(check_data.get("companies", []))
        company_names = [c["name"] for c in check_data.get("companies", [])]
        
        if current_count > initial_count and company_name in company_names:
            # Company created successfully
            break
        
        if attempt == max_wait - 1:
            # Take screenshot for debugging
            await page.screenshot(path="test_create_company_failed.png")
            body_text = await page.locator("body").inner_text()
            raise AssertionError(
                f"Company not created. Initial count: {initial_count}, Current: {current_count}. "
                f"Companies: {company_names[:10]}. Page content: {body_text[:500]}"
            )


@pytest.mark.asyncio
async def test_read_company_list(page: Page):
    """Test reading the company list."""
    await wait_for_expo_app(page)
    
    # Navigate to Companies list
    try:
        companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
        if await companies_link.is_visible(timeout=3000):
            await companies_link.click()
            await page.wait_for_timeout(2000)
    except:
        pass
    
    # Wait for companies list to load
    await page.wait_for_timeout(3000)
    
    # Verify we can see the list (check for any company item or empty state)
    list_content = await page.locator("body").inner_text()
    assert "Companies" in list_content or "No companies" in list_content or "Add" in list_content, \
        "Company list page should be visible"
    
    # Verify API returns companies
    api_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    assert api_response.status == 200
    data = await api_response.json()
    assert "companies" in data, "API should return companies list"


@pytest.mark.asyncio
async def test_read_company_details(page: Page):
    """Test reading company details."""
    await wait_for_expo_app(page)
    
    # First, create a company via API for testing
    company_name = f"Detail Test Company {int(time.time())}"
    create_response = await page.request.post(
        "http://localhost:8000/companies",
        data={"name": company_name},
        headers={"Content-Type": "application/json"}
    )
    assert create_response.status == 201
    
    # Get the company ID from the list
    await page.wait_for_timeout(2000)
    list_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    list_data = await list_response.json()
    companies = list_data.get("companies", [])
    test_company = next((c for c in companies if c["name"] == company_name), None)
    assert test_company is not None, f"Company {company_name} should exist"
    company_id = test_company["id"]
    
    # Navigate to Companies list
    try:
        companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
        if await companies_link.is_visible(timeout=3000):
            await companies_link.click()
            await page.wait_for_timeout(3000)
    except:
        pass
    
    # Wait for list to load
    await page.wait_for_timeout(2000)
    
    # Click on the company - try multiple ways to find it
    # In React Native Web, text might be in nested elements
    company_item = (
        page.locator(f"text={company_name}")
        .or_(page.locator(f"*:has-text('{company_name}')"))
        .first
    )
    
    # Wait for company to appear in list
    max_wait = 10
    for attempt in range(max_wait):
        try:
            await company_item.wait_for(state="attached", timeout=2000)
            break
        except:
            if attempt < max_wait - 1:
                await page.wait_for_timeout(1000)
                # Try refreshing the page content
                await page.reload(wait_until="networkidle")
                await page.wait_for_timeout(2000)
            else:
                # Take screenshot and show page content
                await page.screenshot(path="test_read_details_failed.png")
                body_text = await page.locator("body").inner_text()
                raise AssertionError(
                    f"Company {company_name} not found in list. Page content: {body_text[:1000]}"
                )
    
    await company_item.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await company_item.evaluate("element => element.click()")
    await page.wait_for_timeout(4000)
    
    # Verify details page loaded
    details_content = await page.locator("body").inner_text()
    assert company_name in details_content, f"Company details should show {company_name}. Content: {details_content[:500]}"


@pytest.mark.asyncio
async def test_update_company(page: Page):
    """Test updating a company through the UI."""
    await wait_for_expo_app(page)
    
    # First, create a company via API for testing
    original_name = f"Update Test Company {int(time.time())}"
    create_response = await page.request.post(
        "http://localhost:8000/companies",
        data={"name": original_name},
        headers={"Content-Type": "application/json"}
    )
    assert create_response.status == 201
    
    # Get the company ID
    await page.wait_for_timeout(2000)
    list_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    list_data = await list_response.json()
    companies = list_data.get("companies", [])
    test_company = next((c for c in companies if c["name"] == original_name), None)
    assert test_company is not None
    company_id = test_company["id"]
    
    # Navigate to Companies list
    try:
        companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
        if await companies_link.is_visible(timeout=3000):
            await companies_link.click()
            await page.wait_for_timeout(3000)
    except:
        pass
    
    # Wait for list to load
    await page.wait_for_timeout(2000)
    
    # Click on the company
    company_item = (
        page.locator(f"text={original_name}")
        .or_(page.locator(f"*:has-text('{original_name}')"))
        .first
    )
    
    # Wait for company to appear
    max_wait = 10
    for attempt in range(max_wait):
        try:
            await company_item.wait_for(state="attached", timeout=2000)
            break
        except:
            if attempt < max_wait - 1:
                await page.wait_for_timeout(1000)
                await page.reload(wait_until="networkidle")
                await page.wait_for_timeout(2000)
            else:
                await page.screenshot(path="test_update_failed_list.png")
                raise AssertionError(f"Company {original_name} not found in list")
    
    await company_item.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await company_item.evaluate("element => element.click()")
    await page.wait_for_timeout(4000)
    
    # Click Edit button
    edit_button = (
        page.locator("text='Edit'")
        .or_(page.locator("text='Edit Company'"))
        .or_(page.locator("button:has-text('Edit')"))
        .first
    )
    await edit_button.wait_for(state="attached", timeout=10000)
    await edit_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await edit_button.evaluate("element => element.click()")
    await page.wait_for_timeout(3000)
    
    # Wait for edit form
    edit_form = page.locator("text=Edit Company").or_(page.locator("text=Create Company")).first
    await edit_form.wait_for(state="attached", timeout=10000)
    await page.wait_for_timeout(1000)
    
    # Update the name
    updated_name = f"Updated Company {int(time.time())}"
    input_field = page.locator('input[type="text"]').or_(page.locator('input')).or_(page.locator('textarea')).first
    await input_field.wait_for(state="attached", timeout=15000)
    await input_field.click()
    await page.wait_for_timeout(300)
    await input_field.fill('')
    await page.wait_for_timeout(500)
    await input_field.fill(updated_name)
    await page.wait_for_timeout(1000)
    
    # Submit the form
    submit_button = (
        page.locator("text='Update Company'")
        .or_(page.locator("text='Update'"))
        .or_(page.locator("text='Save'"))
        .or_(page.locator("button:has-text('Update')"))
        .first
    )
    await submit_button.wait_for(state="attached", timeout=10000)
    await submit_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await submit_button.evaluate("element => element.click()")
    
    # Wait for navigation
    await page.wait_for_timeout(5000)
    
    # Verify company was updated via API
    max_wait = 10
    for attempt in range(max_wait):
        await page.wait_for_timeout(1000)
        get_response = await page.request.get(f"http://localhost:8000/companies/{company_id}")
        if get_response.status == 200:
            company_data = await get_response.json()
            if company_data.get("name") == updated_name:
                break
        if attempt == max_wait - 1:
            await page.screenshot(path="test_update_failed.png")
            raise AssertionError(f"Company was not updated. Expected: {updated_name}")


@pytest.mark.asyncio
async def test_delete_company(page: Page):
    """Test deleting a company through the UI."""
    await wait_for_expo_app(page)
    
    # First, create a company via API for testing
    company_name = f"Delete Test Company {int(time.time())}"
    create_response = await page.request.post(
        "http://localhost:8000/companies",
        data={"name": company_name},
        headers={"Content-Type": "application/json"}
    )
    assert create_response.status == 201
    
    # Get the company ID
    await page.wait_for_timeout(2000)
    list_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    list_data = await list_response.json()
    companies = list_data.get("companies", [])
    test_company = next((c for c in companies if c["name"] == company_name), None)
    assert test_company is not None
    company_id = test_company["id"]
    
    # Navigate to Companies list
    try:
        companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
        if await companies_link.is_visible(timeout=3000):
            await companies_link.click()
            await page.wait_for_timeout(3000)
    except:
        pass
    
    # Wait for list to load
    await page.wait_for_timeout(2000)
    
    # Click on the company
    company_item = (
        page.locator(f"text={company_name}")
        .or_(page.locator(f"*:has-text('{company_name}')"))
        .first
    )
    
    # Wait for company to appear
    max_wait = 10
    for attempt in range(max_wait):
        try:
            await company_item.wait_for(state="attached", timeout=2000)
            break
        except:
            if attempt < max_wait - 1:
                await page.wait_for_timeout(1000)
                await page.reload(wait_until="networkidle")
                await page.wait_for_timeout(2000)
            else:
                await page.screenshot(path="test_delete_failed_list.png")
                raise AssertionError(f"Company {company_name} not found in list")
    
    await company_item.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await company_item.evaluate("element => element.click()")
    await page.wait_for_timeout(4000)
    
    # Click Delete button
    delete_button = (
        page.locator("text='Delete'")
        .or_(page.locator("text='Delete Company'"))
        .or_(page.locator("button:has-text('Delete')"))
        .first
    )
    await delete_button.wait_for(state="attached", timeout=10000)
    await delete_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await delete_button.evaluate("element => element.click()")
    await page.wait_for_timeout(2000)
    
    # Handle confirmation dialog if present
    try:
        confirm_button = (
            page.locator("text='Confirm'")
            .or_(page.locator("text='OK'"))
            .or_(page.locator("text='Yes'"))
            .or_(page.locator("button:has-text('Confirm')"))
            .or_(page.locator("button:has-text('OK')"))
            .first
        )
        if await confirm_button.is_visible(timeout=2000):
            await confirm_button.click()
            await page.wait_for_timeout(2000)
    except:
        pass  # No confirmation dialog
    
    # Wait for navigation
    await page.wait_for_timeout(5000)
    
    # Verify company was deleted via API
    max_wait = 10
    for attempt in range(max_wait):
        await page.wait_for_timeout(1000)
        get_response = await page.request.get(f"http://localhost:8000/companies/{company_id}")
        if get_response.status == 404:
            break
        if attempt == max_wait - 1:
            # Check if company still exists in list
            list_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
            list_data = await list_response.json()
            company_names = [c["name"] for c in list_data.get("companies", [])]
            await page.screenshot(path="test_delete_failed.png")
            if company_name in company_names:
                raise AssertionError(f"Company was not deleted. Still in list: {company_names[:10]}")


@pytest.mark.asyncio
async def test_full_crud_cycle(page: Page):
    """Test complete CRUD cycle in one test."""
    await wait_for_expo_app(page)
    
    # CREATE
    # Navigate to Companies list
    try:
        companies_link = page.locator("text=View All Companies").or_(page.locator("text=Companies")).first
        if await companies_link.is_visible(timeout=3000):
            await companies_link.click()
            await page.wait_for_timeout(3000)
    except:
        pass
    
    # Wait for list to be ready
    await page.wait_for_timeout(2000)
    
    # Get initial count
    initial_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
    initial_data = await initial_response.json()
    initial_count = len(initial_data.get("companies", []))
    
    # Create company
    company_name = f"CRUD Test Company {int(time.time())}"
    add_button = (
        page.locator("text='+ Add'")
        .or_(page.locator("text=Create Company"))
        .or_(page.locator("text=Add Company"))
        .or_(page.locator("button:has-text('Create')"))
        .first
    )
    await add_button.wait_for(state="attached", timeout=15000)
    await add_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await add_button.evaluate("element => element.click()")
    await page.wait_for_timeout(3000)
    
    input_field = page.locator('input[type="text"]').or_(page.locator('input')).or_(page.locator('textarea')).first
    await input_field.wait_for(state="attached", timeout=15000)
    await input_field.click()
    await page.wait_for_timeout(300)
    await input_field.fill(company_name)
    await page.wait_for_timeout(1000)
    
    submit_button = (
        page.locator("button:has-text('Create Company')")
        .or_(page.locator("button:has-text('Create')"))
        .or_(page.locator("text='Create Company'"))
        .or_(page.locator("text='Create'"))
        .first
    )
    await submit_button.wait_for(state="attached", timeout=10000)
    await submit_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await submit_button.evaluate("element => element.click()")
    await page.wait_for_timeout(5000)
    
    # Verify CREATE
    max_wait = 15
    for attempt in range(max_wait):
        await page.wait_for_timeout(1000)
        list_response = await page.request.get("http://localhost:8000/companies?page=1&page_size=100")
        list_data = await list_response.json()
        companies = list_data.get("companies", [])
        test_company = next((c for c in companies if c["name"] == company_name), None)
        if test_company is not None:
            company_id = test_company["id"]
            break
        if attempt == max_wait - 1:
            await page.screenshot(path="test_full_crud_create_failed.png")
            raise AssertionError(f"Company {company_name} should be created")
    
    # READ
    # Navigate to details
    await page.wait_for_timeout(2000)
    company_item = (
        page.locator(f"text={company_name}")
        .or_(page.locator(f"*:has-text('{company_name}')"))
        .first
    )
    
    # Wait for company to appear
    for attempt in range(max_wait):
        try:
            await company_item.wait_for(state="attached", timeout=2000)
            break
        except:
            if attempt < max_wait - 1:
                await page.wait_for_timeout(1000)
                await page.reload(wait_until="networkidle")
                await page.wait_for_timeout(2000)
            else:
                await page.screenshot(path="test_full_crud_read_failed.png")
                raise AssertionError(f"Company {company_name} not found in list")
    
    await company_item.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await company_item.evaluate("element => element.click()")
    await page.wait_for_timeout(4000)
    
    details_content = await page.locator("body").inner_text()
    assert company_name in details_content, f"Company details should be visible. Content: {details_content[:500]}"
    
    # UPDATE
    edit_button = (
        page.locator("text='Edit'")
        .or_(page.locator("text='Edit Company'"))
        .or_(page.locator("button:has-text('Edit')"))
        .first
    )
    await edit_button.wait_for(state="attached", timeout=10000)
    await edit_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await edit_button.evaluate("element => element.click()")
    await page.wait_for_timeout(3000)
    
    updated_name = f"Updated CRUD Company {int(time.time())}"
    input_field = page.locator('input[type="text"]').or_(page.locator('input')).or_(page.locator('textarea')).first
    await input_field.wait_for(state="attached", timeout=15000)
    await input_field.click()
    await page.wait_for_timeout(300)
    await input_field.fill('')
    await page.wait_for_timeout(500)
    await input_field.fill(updated_name)
    await page.wait_for_timeout(1000)
    
    submit_button = (
        page.locator("text='Update Company'")
        .or_(page.locator("text='Update'"))
        .or_(page.locator("text='Save'"))
        .or_(page.locator("button:has-text('Update')"))
        .first
    )
    await submit_button.wait_for(state="attached", timeout=10000)
    await submit_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await submit_button.evaluate("element => element.click()")
    await page.wait_for_timeout(5000)
    
    # Verify UPDATE
    for attempt in range(max_wait):
        await page.wait_for_timeout(1000)
        get_response = await page.request.get(f"http://localhost:8000/companies/{company_id}")
        if get_response.status == 200:
            company_data = await get_response.json()
            if company_data.get("name") == updated_name:
                break
        if attempt == max_wait - 1:
            await page.screenshot(path="test_full_crud_update_failed.png")
            raise AssertionError(f"Company should be updated to {updated_name}")
    
    # DELETE
    # Navigate back to details if needed
    await page.wait_for_timeout(2000)
    details_content = await page.locator("body").inner_text()
    if updated_name not in details_content:
        # Navigate back to list and click company again
        try:
            back_button = page.locator("text='Back'").or_(page.locator("[aria-label='Back']")).first
            if await back_button.is_visible(timeout=2000):
                await back_button.click()
                await page.wait_for_timeout(2000)
        except:
            pass
        
        company_item = (
            page.locator(f"text={updated_name}")
            .or_(page.locator(f"*:has-text('{updated_name}')"))
            .first
        )
        await company_item.wait_for(state="attached", timeout=10000)
        await company_item.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
        await page.wait_for_timeout(1000)
        await company_item.evaluate("element => element.click()")
        await page.wait_for_timeout(4000)
    
    delete_button = (
        page.locator("text='Delete'")
        .or_(page.locator("text='Delete Company'"))
        .or_(page.locator("button:has-text('Delete')"))
        .first
    )
    await delete_button.wait_for(state="attached", timeout=10000)
    await delete_button.evaluate("element => { element.scrollIntoView({ behavior: 'smooth', block: 'center' }); }")
    await page.wait_for_timeout(1000)
    await delete_button.evaluate("element => element.click()")
    await page.wait_for_timeout(2000)
    
    # Handle confirmation
    try:
        confirm_button = (
            page.locator("text='Confirm'")
            .or_(page.locator("text='OK'"))
            .or_(page.locator("text='Yes'"))
            .or_(page.locator("button:has-text('Confirm')"))
            .first
        )
        if await confirm_button.is_visible(timeout=2000):
            await confirm_button.click()
            await page.wait_for_timeout(2000)
    except:
        pass
    
    await page.wait_for_timeout(5000)
    
    # Verify DELETE
    for attempt in range(max_wait):
        await page.wait_for_timeout(1000)
        get_response = await page.request.get(f"http://localhost:8000/companies/{company_id}")
        if get_response.status == 404:
            break
        if attempt == max_wait - 1:
            await page.screenshot(path="test_full_crud_delete_failed.png")
            raise AssertionError(f"Company should be deleted. Status: {get_response.status}")

