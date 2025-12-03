"""Company-related dependency providers."""
from ..infrastructure.database import Database
from ..infrastructure.event_store import EventStoreRepository
from ..infrastructure.company_repository import CompanyRepository
from ..application.command_handlers import (
    CreateCompanyCommandHandler,
    UpdateCompanyCommandHandler,
    DeleteCompanyCommandHandler
)
from ..application.query_handlers import (
    GetCompanyQueryHandler,
    ListCompaniesQueryHandler
)


def provide_company_repository(
    database: Database,
    event_store: EventStoreRepository
) -> CompanyRepository:
    """Provide company repository instance (depends on database and event_store)."""
    return CompanyRepository(database, event_store)


def provide_create_company_handler(
    repository: CompanyRepository,
    event_store: EventStoreRepository
) -> CreateCompanyCommandHandler:
    """Provide CreateCompanyCommandHandler (depends on repository and event_store)."""
    return CreateCompanyCommandHandler(repository, event_store)


def provide_update_company_handler(
    repository: CompanyRepository,
    event_store: EventStoreRepository
) -> UpdateCompanyCommandHandler:
    """Provide UpdateCompanyCommandHandler (depends on repository and event_store)."""
    return UpdateCompanyCommandHandler(repository, event_store)


def provide_delete_company_handler(
    repository: CompanyRepository,
    event_store: EventStoreRepository
) -> DeleteCompanyCommandHandler:
    """Provide DeleteCompanyCommandHandler (depends on repository and event_store)."""
    return DeleteCompanyCommandHandler(repository, event_store)


def provide_get_company_handler(
    repository: CompanyRepository
) -> GetCompanyQueryHandler:
    """Provide GetCompanyQueryHandler (depends on repository)."""
    return GetCompanyQueryHandler(repository)


def provide_list_companies_handler(
    repository: CompanyRepository
) -> ListCompaniesQueryHandler:
    """Provide ListCompaniesQueryHandler (depends on repository)."""
    return ListCompaniesQueryHandler(repository)

