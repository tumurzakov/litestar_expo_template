"""Domain events mixin."""
from typing import List
from abc import ABC


class DomainEventMixin(ABC):
    """Mixin for domain entities that emit events."""
    
    def __init__(self, *args, **kwargs):
        """Initialize domain events list."""
        super().__init__(*args, **kwargs)
        self._domain_events: List[object] = []
    
    def emit_event(self, event: object) -> None:
        """Emit a domain event."""
        if event is not None:
            self._domain_events.append(event)
    
    def get_domain_events(self) -> List[object]:
        """Get all domain events and clear them."""
        events = self._domain_events.copy()
        self._domain_events.clear()
        return events
    
    def clear_events(self) -> None:
        """Clear all domain events without returning them."""
        self._domain_events.clear()

