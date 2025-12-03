"""MySQL database setup."""
from sqlalchemy import create_engine, Column, String, Text, DateTime, func
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.mysql import CHAR

Base = declarative_base()


class CompanyTable(Base):
    """Company table."""
    __tablename__ = "companies"
    
    company_id = Column(CHAR(36), primary_key=True)
    name = Column(String(255), nullable=False)


class Database:
    """Database connection manager."""
    
    def __init__(self, connection_string: str):
        """Initialize database connection."""
        self.engine = create_engine(connection_string, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        # Create tables lazily on first use
        try:
            Base.metadata.create_all(bind=self.engine)
        except Exception:
            # If tables already exist or DB not ready, that's OK
            pass
    
    def get_session(self):
        """Get database session."""
        return self.SessionLocal()

