"""MySQL-based event store repository for domain events."""
import json
from uuid import UUID, uuid4
from typing import List
from datetime import datetime
from pydantic import BaseModel
from sqlalchemy import Column, String, Text, DateTime, func, Index
from sqlalchemy.orm import Session

from .database import Base, Database


class EventStoreTable(Base):
    """SQLAlchemy model for events table."""
    __tablename__ = "domain_events"
    
    event_id = Column(String(36), primary_key=True)
    aggregate_id = Column(String(36), nullable=False, index=True)
    event_type = Column(String(255), nullable=False)
    event_data = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now(), server_default=func.now())
    
    __table_args__ = (
        Index('idx_aggregate_created', 'aggregate_id', 'created_at'),
    )


class EventStoreMySQLRepository:
    """MySQL-based event store repository for saving domain events in database table."""
    
    def __init__(self, database: Database):
        """Initialize MySQL event store repository."""
        self.database = database
    
    def _serialize_event(self, event: object) -> dict:
        """Serialize domain event to dict using Pydantic serialization."""
        if not isinstance(event, BaseModel):
            raise ValueError(f"Event must be a Pydantic BaseModel, got {type(event).__name__}")
        
        # Use Pydantic's built-in JSON serialization (converts UUID to string, etc.)
        if hasattr(event, 'model_dump'):
            event_data = event.model_dump(mode='json')
        else:
            event_data = event.dict()
        event_type = event.__class__.__name__
        return {
            "type": event_type,
            "data": event_data
        }
    
    async def save_events(
        self,
        aggregate_id: UUID,
        events: List[object]
    ) -> None:
        """Save events to MySQL database table."""
        if not events:
            return
        
        session: Session = self.database.get_session()
        try:
            for event in events:
                serialized = self._serialize_event(event)
                event_id = str(uuid4())
                
                event_row = EventStoreTable(
                    event_id=event_id,
                    aggregate_id=str(aggregate_id),
                    event_type=serialized["type"],
                    event_data=json.dumps(serialized["data"]),
                    created_at=datetime.utcnow()
                )
                session.add(event_row)
            
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def get_events(self, aggregate_id: UUID) -> List[dict]:
        """Get all events for an aggregate from MySQL database table."""
        session: Session = self.database.get_session()
        try:
            event_rows = session.query(EventStoreTable).filter(
                EventStoreTable.aggregate_id == str(aggregate_id)
            ).order_by(EventStoreTable.created_at.asc()).all()
            
            events = []
            for row in event_rows:
                try:
                    event_data = json.loads(row.event_data)
                    events.append({
                        "type": row.event_type,
                        "data": event_data
                    })
                except (ValueError, json.JSONDecodeError):
                    # Skip invalid events
                    continue
            
            return events
        finally:
            session.close()

