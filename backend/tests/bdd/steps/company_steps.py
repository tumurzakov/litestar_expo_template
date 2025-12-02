"""Step definitions for company BDD tests."""
import pytest
from pytest_bdd import given, when, then, parsers
from uuid import UUID

from src.application.commands import CreateCompanyCommand, UpdateCompanyCommand
from src.application.queries import GetCompanyQuery, ListCompaniesQuery
from src.application.command_handlers import (
    CreateCompanyCommandHandler,
    UpdateCompanyCommandHandler
)
from src.application.query_handlers import (
    GetCompanyQueryHandler,
    ListCompaniesQueryHandler
)
from src.infrastructure.database import Database
from src.infrastructure.company_repository import CompanyRepository
from src.infrastructure.event_store import EventStoreRepository


@pytest.fixture
def database():
    """Create database connection."""
    connection_string = "mysql+pymysql://timcrm_user:timcrm_password@localhost:3306/timcrm"
    return Database(connection_string)


@pytest.fixture
def company_repository(database):
    """Create company repository."""
    return CompanyRepository(database)


@pytest.fixture
def event_store():
    """Create EventStore repository."""
    return EventStoreRepository(host="localhost", port=2113)


@pytest.fixture
def create_command_handler(company_repository, event_store):
    """Create command handler."""
    return CreateCompanyCommandHandler(company_repository, event_store)


@pytest.fixture
def update_command_handler(company_repository, event_store):
    """Create update command handler."""
    return UpdateCompanyCommandHandler(company_repository, event_store)


@pytest.fixture
def get_query_handler(company_repository):
    """Create get query handler."""
    return GetCompanyQueryHandler(company_repository)


@pytest.fixture
def list_query_handler(company_repository):
    """Create list query handler."""
    return ListCompaniesQueryHandler(company_repository)


# Context fixtures
@pytest.fixture
def context():
    """Test context."""
    return {}


@given("the system is ready")
def system_ready():
    """System is ready."""
    pass


@given(parsers.parse('I want to create a company'))
def want_to_create_company(context):
    """Want to create a company."""
    context["action"] = "create"


@given(parsers.parse('a company exists with name "{name}"'))
def company_exists(context, create_command_handler, name):
    """A company exists."""
    import asyncio
    command = CreateCompanyCommand(name=name)
    company_id = asyncio.run(create_command_handler.handle(command))
    
    context["company_id"] = company_id
    context["company_name"] = name


@given("companies exist in the system")
def companies_exist(context, create_command_handler):
    """Companies exist."""
    import asyncio
    names = ["Company A", "Company B", "Company C"]
    company_ids = []
    
    for name in names:
        command = CreateCompanyCommand(name=name)
        company_id = asyncio.run(create_command_handler.handle(command))
        company_ids.append(company_id)
    
    context["company_ids"] = company_ids


@when(parsers.parse('I create a company with name "{name}"'))
def create_company(context, create_command_handler, name):
    """Create a company."""
    import asyncio
    command = CreateCompanyCommand(name=name)
    company_id = asyncio.run(create_command_handler.handle(command))
    
    context["company_id"] = company_id
    context["company_name"] = name


@when(parsers.parse('I update the company name to "{new_name}"'))
def update_company(context, update_command_handler, new_name):
    """Update company name."""
    import asyncio
    company_id = context["company_id"]
    command = UpdateCompanyCommand(company_id=company_id, name=new_name)
    asyncio.run(update_command_handler.handle(command))
    
    context["company_name"] = new_name


@when("I retrieve the company by ID")
def retrieve_company(context, get_query_handler):
    """Retrieve company by ID."""
    import asyncio
    company_id = context["company_id"]
    query = GetCompanyQuery(company_id=company_id)
    company = asyncio.run(get_query_handler.handle(query))
    context["retrieved_company"] = company


@when("I list all companies")
def list_companies(context, list_query_handler):
    """List all companies."""
    import asyncio
    query = ListCompaniesQuery()
    companies = asyncio.run(list_query_handler.handle(query))
    context["companies_list"] = companies


@then(parsers.parse('the company should be created with name "{name}"'))
def company_created(context, get_query_handler, name):
    """Company should be created."""
    import asyncio
    company_id = context["company_id"]
    query = GetCompanyQuery(company_id=company_id)
    company = asyncio.run(get_query_handler.handle(query))
    
    assert company is not None
    assert company.name == name


@then("the company should have a valid ID")
def company_has_valid_id(context):
    """Company should have valid ID."""
    company_id = context["company_id"]
    assert company_id is not None
    assert isinstance(company_id, UUID)


@then(parsers.parse('the company name should be "{name}"'))
def company_name_should_be(context, get_query_handler, name):
    """Company name should be."""
    import asyncio
    company_id = context["company_id"]
    query = GetCompanyQuery(company_id=company_id)
    company = asyncio.run(get_query_handler.handle(query))
    
    assert company is not None
    assert company.name == name


@then(parsers.parse('I should get a company with name "{name}"'))
def should_get_company(context, name):
    """Should get company."""
    company = context["retrieved_company"]
    assert company is not None
    assert company.name == name


@then("I should get a list of companies")
def should_get_list(context):
    """Should get list."""
    companies = context["companies_list"]
    assert companies is not None
    assert len(companies) > 0

