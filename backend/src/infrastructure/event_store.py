"""EventStore implementations - re-export for backward compatibility."""
# Re-export protocol and implementations for backward compatibility
from .event_store_protocol import EventStore
from .event_store_mysql import EventStoreMySQLRepository, EventStoreTable
from .event_store_db import EventStoreDBRepository

__all__ = [
    "EventStore",
    "EventStoreMySQLRepository",
    "EventStoreDBRepository",
    "EventStoreTable",
]
