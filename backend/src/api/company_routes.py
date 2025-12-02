"""Company API routes."""
from uuid import UUID
from litestar import Router, post, get, put, delete
from litestar.exceptions import NotFoundException
from litestar.status_codes import HTTP_201_CREATED, HTTP_200_OK, HTTP_204_NO_CONTENT

from .models import (
    CreateCompanyRequest,
    UpdateCompanyRequest,
    CompanyResponse,
    CompanyListResponse,
    PaginationParams
)
from ..application.commands import CreateCompanyCommand, UpdateCompanyCommand
from ..application.queries import GetCompanyQuery, ListCompaniesQuery
from ..application.command_handlers import (
    CreateCompanyCommandHandler,
    UpdateCompanyCommandHandler,
    DeleteCompanyCommandHandler
)
from ..application.query_handlers import (
    GetCompanyQueryHandler,
    ListCompaniesQueryHandler
)
from ..infrastructure.database import Database
from ..infrastructure.company_repository import CompanyRepository
from ..infrastructure.event_store import EventStoreRepository


def get_database() -> Database:
    """Get database instance."""
    import os
    
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    database = os.getenv("MYSQL_DATABASE", "timcrm")
    user = os.getenv("MYSQL_USER", "timcrm_user")
    password = os.getenv("MYSQL_PASSWORD", "timcrm_password")
    
    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
    return Database(connection_string)


def get_company_repository() -> CompanyRepository:
    """Get company repository instance."""
    return CompanyRepository(get_database(), get_event_store())


def get_event_store() -> EventStoreRepository:
    """Get EventStore repository instance."""
    import os
    host = os.getenv("EVENTSTORE_HOST", "localhost")
    port = int(os.getenv("EVENTSTORE_PORT", "2113"))
    return EventStoreRepository(host=host, port=port)


@post(
    "/companies",
    status_code=HTTP_201_CREATED,
    tags=["companies"],
    summary="Create a new company",
    description="Creates a new company and returns no content on success"
)
async def create_company(data: CreateCompanyRequest) -> None:
    """Create a new company."""
    repository = get_company_repository()
    event_store = get_event_store()
    command_handler = CreateCompanyCommandHandler(repository, event_store)
    
    command = CreateCompanyCommand(name=data.name)
    await command_handler.handle(command)
    

@get(
    "/companies/{company_id:uuid}",
    tags=["companies"],
    summary="Get a company by ID",
    description="Retrieves a company by its unique identifier"
)
async def get_company(company_id: UUID) -> CompanyResponse:
    """Get a company by ID."""
    repository = get_company_repository()
    query_handler = GetCompanyQueryHandler(repository)
    
    query = GetCompanyQuery(company_id=company_id)
    company = await query_handler.handle(query)
    
    if not company:
        raise NotFoundException(f"Company with ID {company_id} not found")
    
    return CompanyResponse(id=company.id, name=company.name)


@get(
    "/companies",
    tags=["companies"],
    summary="List all companies",
    description="Retrieves a paginated list of all companies"
)
async def list_companies(
    page: int = 1,
    page_size: int = 20
) -> CompanyListResponse:
    """List all companies with pagination."""
    # Validate pagination parameters
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    elif page_size > 100:
        page_size = 100
    
    pagination = PaginationParams(page=page, page_size=page_size)
    repository = get_company_repository()
    query_handler = ListCompaniesQueryHandler(repository)
    
    query = ListCompaniesQuery(limit=pagination.limit, offset=pagination.offset)
    companies = await query_handler.handle(query)
    total = await repository.count_companies()
    
    return CompanyListResponse.create(
        companies=[
            CompanyResponse(id=c.id, name=c.name) for c in companies
        ],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@put(
    "/companies/{company_id:uuid}",
    status_code=HTTP_200_OK,
    tags=["companies"],
    summary="Update a company",
    description="Updates an existing company's information"
)
async def update_company(
    company_id: UUID,
    data: UpdateCompanyRequest
) -> None:
    """Update a company."""
    repository = get_company_repository()
    event_store = get_event_store()
    command_handler = UpdateCompanyCommandHandler(repository, event_store)
    
    command = UpdateCompanyCommand(company_id=company_id, name=data.name)
    await command_handler.handle(command)
    

@delete(
    "/companies/{company_id:uuid}",
    status_code=HTTP_204_NO_CONTENT,
    tags=["companies"],
    summary="Delete a company",
    description="Deletes a company by its unique identifier"
)
async def delete_company(company_id: UUID) -> None:
    """Delete a company."""
    repository = get_company_repository()
    event_store = get_event_store()
    command_handler = DeleteCompanyCommandHandler(repository, event_store)
    
    try:
        await command_handler.handle(company_id)
    except ValueError:
        raise NotFoundException(f"Company with ID {company_id} not found")

company_router = Router(
    path="/",
    route_handlers=[
        create_company,
        get_company,
        list_companies,
        update_company,
        delete_company
    ]
)

