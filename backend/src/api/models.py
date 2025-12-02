"""API request/response models."""
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class CreateCompanyRequest(BaseModel):
    """Request model for creating a company."""
    name: str = Field(..., min_length=1, max_length=255, description="Company name")


class UpdateCompanyRequest(BaseModel):
    """Request model for updating a company."""
    name: str = Field(..., min_length=1, max_length=255, description="Company name")


class CompanyResponse(BaseModel):
    """Response model for company."""
    id: UUID = Field(..., description="Company ID")
    name: str = Field(..., description="Company name")
    
    class Config:
        from_attributes = True


class PaginationParams(BaseModel):
    """Standard pagination parameters."""
    model_config = ConfigDict(frozen=True, json_schema_extra={
        "example": {"page": 1, "page_size": 20}
    })
    
    page: int = Field(default=1, ge=1, description="Page number (1-based)")
    page_size: int = Field(default=20, ge=1, le=100, description="Number of items per page")
    
    @property
    def limit(self) -> int:
        """Get limit (page_size)."""
        return self.page_size
    
    @property
    def offset(self) -> int:
        """Get offset (calculated from page and page_size)."""
        return (self.page - 1) * self.page_size


class CompanyListResponse(BaseModel):
    """Response model for company list with pagination."""
    companies: list[CompanyResponse] = Field(..., description="List of companies")
    total: int = Field(..., description="Total number of companies")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")
    
    @classmethod
    def create(
        cls,
        companies: list[CompanyResponse],
        total: int,
        page: int,
        page_size: int
    ) -> "CompanyListResponse":
        """Create paginated response."""
        total_pages = (total + page_size - 1) // page_size if total > 0 else 0
        return cls(
            companies=companies,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

