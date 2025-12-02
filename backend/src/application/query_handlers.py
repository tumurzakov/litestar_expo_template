"""Query handlers."""
from uuid import UUID
from typing import List, Optional, Protocol

from ..domain.company import Company
from .queries import GetCompanyQuery, ListCompaniesQuery


class CompanyRepository(Protocol):
    """Protocol for company repository."""
    
    async def get_company(self, company_id: UUID) -> Company | None:
        """Get company by ID."""
        ...
    
    async def list_companies(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Company]:
        """List companies with pagination."""
        ...


class GetCompanyQueryHandler:
    """Handler for GetCompanyQuery."""
    
    def __init__(self, repository: CompanyRepository):
        """Initialize query handler with repository."""
        self.repository = repository
    
    async def handle(self, query: GetCompanyQuery) -> Optional[Company]:
        """Handle get company query."""
        return await self.repository.get_company(query.company_id)


class ListCompaniesQueryHandler:
    """Handler for ListCompaniesQuery."""
    
    def __init__(self, repository: CompanyRepository):
        """Initialize query handler with repository."""
        self.repository = repository
    
    async def handle(self, query: ListCompaniesQuery) -> List[Company]:
        """Handle list companies query."""
        return await self.repository.list_companies(
            limit=query.limit or 100,
            offset=query.offset or 0
        )

