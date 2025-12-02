"""CQRS Commands."""
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class CreateCompanyCommand(BaseModel):
    """Command to create a new company."""
    model_config = ConfigDict(frozen=True)
    
    name: str = Field(..., min_length=1, max_length=255, description="Company name")


class UpdateCompanyCommand(BaseModel):
    """Command to update a company."""
    model_config = ConfigDict(frozen=True)
    
    company_id: UUID = Field(..., description="Company ID")
    name: str = Field(..., min_length=1, max_length=255, description="Company name")

