"""CQRS Queries."""
from uuid import UUID
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class GetCompanyQuery(BaseModel):
    """Query to get a company by ID."""
    model_config = ConfigDict(frozen=True)
    
    company_id: UUID = Field(..., description="Company ID")


class ListCompaniesQuery(BaseModel):
    """Query to list all companies."""
    model_config = ConfigDict(frozen=True)
    
    limit: Optional[int] = Field(default=100, ge=1, le=1000, description="Maximum number of companies to return")
    offset: Optional[int] = Field(default=0, ge=0, description="Number of companies to skip")

