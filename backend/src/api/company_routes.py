"""Company API routes."""
from uuid import UUID
from litestar import Router, post, get, put, delete
from litestar.di import Provide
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
from ..infrastructure.company_repository import CompanyRepository
from ..di.infrastructure import provide_database, provide_event_store
from ..di.company import (
    provide_company_repository,
    provide_create_company_handler,
    provide_update_company_handler,
    provide_delete_company_handler,
    provide_get_company_handler,
    provide_list_companies_handler,
)


@post(
    "/companies",
    status_code=HTTP_201_CREATED,
    tags=["companies"],
    summary="Create a new company",
    description="Creates a new company and returns no content on success"
)
async def create_company(
    data: CreateCompanyRequest,
    create_company_handler: CreateCompanyCommandHandler
) -> None:
    """Create a new company."""
    command = CreateCompanyCommand(name=data.name)
    await create_company_handler.handle(command)
    

@get(
    "/companies/{company_id:uuid}",
    tags=["companies"],
    summary="Get a company by ID",
    description="Retrieves a company by its unique identifier"
)
async def get_company(
    company_id: UUID,
    get_company_handler: GetCompanyQueryHandler
) -> CompanyResponse:
    """Get a company by ID."""
    query = GetCompanyQuery(company_id=company_id)
    company = await get_company_handler.handle(query)
    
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
    list_companies_handler: ListCompaniesQueryHandler,
    repository: CompanyRepository,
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
    
    query = ListCompaniesQuery(limit=pagination.limit, offset=pagination.offset)
    companies = await list_companies_handler.handle(query)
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
    data: UpdateCompanyRequest,
    update_company_handler: UpdateCompanyCommandHandler
) -> None:
    """Update a company."""
    command = UpdateCompanyCommand(company_id=company_id, name=data.name)
    await update_company_handler.handle(command)
    

@delete(
    "/companies/{company_id:uuid}",
    status_code=HTTP_204_NO_CONTENT,
    tags=["companies"],
    summary="Delete a company",
    description="Deletes a company by its unique identifier"
)
async def delete_company(
    company_id: UUID,
    delete_company_handler: DeleteCompanyCommandHandler
) -> None:
    """Delete a company."""
    try:
        await delete_company_handler.handle(company_id)
    except ValueError:
        raise NotFoundException(f"Company with ID {company_id} not found")

# =============================================================================
# Router with all dependencies registered
# =============================================================================

company_router = Router(
    path="/",
    route_handlers=[
        create_company,
        get_company,
        list_companies,
        update_company,
        delete_company
    ],
    dependencies={
        # Base dependencies
        "database": Provide(provide_database, sync_to_thread=False),
        "event_store": Provide(provide_event_store, sync_to_thread=False),
        # Repository (depends on database and event_store)
        "repository": Provide(provide_company_repository, sync_to_thread=False),
        # Command handlers
        "create_company_handler": Provide(provide_create_company_handler, sync_to_thread=False),
        "update_company_handler": Provide(provide_update_company_handler, sync_to_thread=False),
        "delete_company_handler": Provide(provide_delete_company_handler, sync_to_thread=False),
        # Query handlers
        "get_company_handler": Provide(provide_get_company_handler, sync_to_thread=False),
        "list_companies_handler": Provide(provide_list_companies_handler, sync_to_thread=False),
    }
)

