"""Infrastructure dependency providers (database, event store, etc.)."""
import os
from ..infrastructure.database import Database
from ..infrastructure.event_store import EventStoreRepository


def provide_database() -> Database:
    """Provide database instance."""
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    database = os.getenv("MYSQL_DATABASE", "timcrm")
    user = os.getenv("MYSQL_USER", "timcrm_user")
    password = os.getenv("MYSQL_PASSWORD", "timcrm_password")
    
    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
    return Database(connection_string)


def provide_event_store() -> EventStoreRepository:
    """Provide EventStore repository instance."""
    host = os.getenv("EVENTSTORE_HOST", "localhost")
    port = int(os.getenv("EVENTSTORE_PORT", "2113"))
    return EventStoreRepository(host=host, port=port)

