"""Company repository implementation."""
from uuid import UUID
from typing import List, Optional, Protocol
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..domain.company import Company
from .database import CompanyTable, Database


class EventStore(Protocol):
    """Protocol for event store."""
    
    async def save_events(self, aggregate_id: UUID, events: list) -> None:
        """Save events to event store."""
        ...


class CompanyRepository:
    """Repository for Company entities."""
    
    def __init__(self, database: Database, event_store: EventStore | None = None):
        """Initialize repository with database and optional event store."""
        self.database = database
        self.event_store = event_store
    
    async def get_company(self, company_id: UUID) -> Optional[Company]:
        """Get company by ID."""
        session: Session = self.database.get_session()
        try:
            company_row = session.query(CompanyTable).filter(
                CompanyTable.company_id == str(company_id)
            ).first()
            if company_row:
                return Company(
                    company_id=UUID(company_row.company_id),
                    name=company_row.name
                )
            return None
        finally:
            session.close()
    
    async def list_companies(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[Company]:
        """List companies with pagination."""
        session: Session = self.database.get_session()
        try:
            company_rows = session.query(CompanyTable).offset(offset).limit(limit).all()
            return [
                Company(
                    company_id=UUID(row.company_id),
                    name=row.name
                )
                for row in company_rows
            ]
        finally:
            session.close()
    
    async def count_companies(self) -> int:
        """Count total number of companies."""
        session: Session = self.database.get_session()
        try:
            return session.query(func.count(CompanyTable.company_id)).scalar()
        finally:
            session.close()
    
    async def save_company(self, company: Company) -> None:
        """Save or update company. If company is marked as deleted, remove it from database.
        Also saves domain events to event store if event_store is configured."""
        session: Session = self.database.get_session()
        try:
            if company.is_deleted:
                # If company is marked as deleted, remove it from database
                company_row = session.query(CompanyTable).filter(
                    CompanyTable.company_id == str(company.id)
                ).first()
                if company_row:
                    session.delete(company_row)
            else:
                # Save or update company
                company_row = session.query(CompanyTable).filter(
                    CompanyTable.company_id == str(company.id)
                ).first()
                
                if company_row:
                    company_row.name = company.name
                else:
                    company_row = CompanyTable(
                        company_id=str(company.id),
                        name=company.name
                    )
                    session.add(company_row)
            
            session.commit()
            
            # Save domain events to event store
            if self.event_store:
                events = company.get_domain_events()
                if events:
                    await self.event_store.save_events(company.id, events)
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def delete_company(self, company_id: UUID) -> bool:
        """Delete company by ID using domain model (creates events).
        Returns True if deleted, False if not found."""
        company = await self.get_company(company_id)
        if not company:
            return False
        
        # Use domain model to mark as deleted (this will emit event)
        company.mark_as_deleted()
        await self.save_company(company)
        return True

