"""Company domain model."""
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, ConfigDict

from ..lib.domain_events import DomainEventMixin


class CompanyCreated(BaseModel):
    """Domain event: Company was created."""
    model_config = ConfigDict(frozen=True)
    
    id: UUID = Field(..., description="Company ID")
    name: str = Field(..., description="Company name")


class CompanyNameChanged(BaseModel):
    """Domain event: Company name was changed."""
    model_config = ConfigDict(frozen=True)
    
    id: UUID = Field(..., description="Company ID")
    name: str = Field(..., description="Company name")


class CompanyDeleted(BaseModel):
    """Domain event: Company was deleted."""
    model_config = ConfigDict(frozen=True)
    
    id: UUID = Field(..., description="Company ID")


class Company(DomainEventMixin):
    """Company entity."""
    
    def __init__(self, company_id: UUID, name: str, deleted: bool = False):
        """Initialize company with id and name."""
        super().__init__()
        self._id = company_id
        self._name = name
        self._deleted = deleted
    
    @classmethod
    def create(cls, company_id: UUID, name: str) -> "Company":
        """Create a new company."""
        company = cls(company_id, name)
        company.emit_event(CompanyCreated(id=company_id, name=name))
        return company
    
    def change_name(self, name: str) -> None:
        """Change company name."""
        if name == self._name:
            return
        self._name = name
        self.emit_event(CompanyNameChanged(id=self._id, name=name))
    
    def mark_as_deleted(self) -> None:
        """Mark company as deleted."""
        self._deleted = True
        self.emit_event(CompanyDeleted(id=self._id))
    
    @property
    def id(self) -> UUID:
        """Get company ID."""
        return self._id
    
    @property
    def name(self) -> str:
        """Get company name."""
        return self._name
    
    @property
    def is_deleted(self) -> bool:
        """Check if company is deleted."""
        return self._deleted

