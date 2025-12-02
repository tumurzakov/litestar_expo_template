"""Command handlers."""
from uuid import UUID
from typing import Protocol

from ..domain.company import Company
from .commands import CreateCompanyCommand, UpdateCompanyCommand


class CompanyRepository(Protocol):
    """Protocol for company repository."""
    
    async def get_company(self, company_id: UUID) -> Company | None:
        """Get company by ID."""
        ...
    
    async def save_company(self, company: Company) -> None:
        """Save or update company."""
        ...
    
    async def delete_company(self, company_id: UUID) -> bool:
        """Delete company by ID."""
        ...


class EventStore(Protocol):
    """Protocol for event store."""
    
    async def save_events(self, aggregate_id: UUID, events: list) -> None:
        """Save events to event store."""
        ...


class CreateCompanyCommandHandler:
    """Handler for CreateCompanyCommand."""
    
    def __init__(self, repository: CompanyRepository, event_store: EventStore):
        """Initialize command handler with repository and event store."""
        self.repository = repository
        self.event_store = event_store
    
    async def handle(self, command: CreateCompanyCommand) -> UUID:
        """Handle create company command."""
        # Create company and save to database (events are saved by repository)
        from uuid import uuid4
        company_id = uuid4()
        company = Company.create(company_id, command.name)
        await self.repository.save_company(company)
        
        return company.id


class UpdateCompanyCommandHandler:
    """Handler for UpdateCompanyCommand."""
    
    def __init__(self, repository: CompanyRepository, event_store: EventStore):
        """Initialize command handler with repository and event store."""
        self.repository = repository
        self.event_store = event_store
    
    async def handle(self, command: UpdateCompanyCommand) -> None:
        """Handle update company command."""
        company = await self.repository.get_company(command.company_id)
        if not company:
            raise ValueError(f"Company with ID {command.company_id} not found")
        
        # Update company and save to database (events are saved by repository)
        company.change_name(command.name)
        await self.repository.save_company(company)


class DeleteCompanyCommandHandler:
    """Handler for DeleteCompanyCommand."""
    
    def __init__(self, repository: CompanyRepository, event_store: EventStore):
        """Initialize command handler with repository and event store."""
        self.repository = repository
        self.event_store = event_store
    
    async def handle(self, company_id: UUID) -> None:
        """Handle delete company command."""
        company = await self.repository.get_company(company_id)
        if not company:
            raise ValueError(f"Company with ID {company_id} not found")
        
        # Mark as deleted (this will emit event)
        company.mark_as_deleted()
        
        # Save company (repository will delete it from database and save events)
        await self.repository.save_company(company)

