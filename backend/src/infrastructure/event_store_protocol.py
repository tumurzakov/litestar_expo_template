"""Protocol for event store repositories."""
from typing import Protocol, List, runtime_checkable
from uuid import UUID


@runtime_checkable
class EventStore(Protocol):
    """Protocol for event store repositories."""
    
    async def save_events(self, aggregate_id: UUID, events: List[object]) -> None:
        """Save events to event store."""
        ...
    
    async def get_events(self, aggregate_id: UUID) -> List[dict]:
        """Get all events for an aggregate from event store."""
        ...

