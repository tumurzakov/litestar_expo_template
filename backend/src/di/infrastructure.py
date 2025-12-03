"""Infrastructure dependency providers (database, event store, etc.)."""
import os
from ..infrastructure.database import Database
from ..infrastructure.event_store_mysql import EventStoreMySQLRepository
from ..infrastructure.event_store_protocol import EventStore


def provide_database() -> Database:
    """Provide database instance."""
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    database = os.getenv("MYSQL_DATABASE", "timcrm")
    user = os.getenv("MYSQL_USER", "timcrm_user")
    password = os.getenv("MYSQL_PASSWORD", "timcrm_password")
    
    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
    return Database(connection_string)


def provide_event_store(database: Database) -> EventStore:
    """Provide EventStore repository instance (MySQL implementation)."""
    return EventStoreMySQLRepository(database)

