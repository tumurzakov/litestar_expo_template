"""Database fixtures and decorators for E2E tests."""
import pytest
import os
import sys
from typing import List, Literal, Dict, Optional
from functools import wraps
from pathlib import Path
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load .env.test file if it exists
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
env_test_file = os.path.join(backend_dir, ".env.test")
if os.path.exists(env_test_file):
    load_dotenv(env_test_file, override=True)

# Add backend src to path for imports
sys.path.insert(0, os.path.join(backend_dir, "src"))

from infrastructure.database import Database, CompanyTable, Base


def get_db_config():
    """Get database configuration from environment variables."""
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "database": os.getenv("MYSQL_DATABASE", "timcrm"),
        "test_database": os.getenv("MYSQL_DATABASE_TEST", "timcrm_test"),
        "user": os.getenv("MYSQL_USER", "timcrm_user"),
        "password": os.getenv("MYSQL_PASSWORD", "timcrm_password"),
    }


def copy_table_schema(source_db: Database, target_db: Database, table_name: str):
    """Copy table schema (structure only) from source to target database."""
    source_engine = source_db.engine
    target_engine = target_db.engine
    
    # Get table creation SQL from source
    with source_engine.connect() as source_conn:
        # Get CREATE TABLE statement
        result = source_conn.execute(text(f"SHOW CREATE TABLE `{table_name}`"))
        row = result.fetchone()
        if not row:
            raise ValueError(f"Table '{table_name}' not found in source database")
        create_table_sql = row[1]
        
        # Remove IF NOT EXISTS if present (we want to recreate the table)
        create_table_sql = create_table_sql.replace("CREATE TABLE IF NOT EXISTS", "CREATE TABLE")
        create_table_sql = create_table_sql.replace(f"CREATE TABLE `{table_name}`", f"CREATE TABLE `{table_name}`")
        
        # Execute on target
        with target_engine.connect() as target_conn:
            # Drop table if exists (this removes all data and structure)
            target_conn.execute(text(f"DROP TABLE IF EXISTS `{table_name}`"))
            target_conn.commit()
            
            # Create table (empty, fresh table)
            # Note: We already dropped the table, so CREATE TABLE (not IF NOT EXISTS) is safe
            target_conn.execute(text(create_table_sql))
            target_conn.commit()
            
            # Verify table is empty after creation
            result = target_conn.execute(text(f"SELECT COUNT(*) as count FROM `{table_name}`"))
            count = result.fetchone()[0]
            if count > 0:
                # If somehow data exists, truncate it (shouldn't happen, but safety check)
                print(f"[WARNING] Table {table_name} has {count} rows after creation, truncating...")
                target_conn.execute(text(f"TRUNCATE TABLE `{table_name}`"))
                target_conn.commit()


def insert_table_records(target_db: Database, table_name: str, records: List[Dict]):
    """Insert records into target database table."""
    if not records:
        return
    
    target_engine = target_db.engine
    
    # Get column names from table structure
    inspector = inspect(target_engine)
    columns_info = inspector.get_columns(table_name)
    column_names = [col['name'] for col in columns_info]
    
    # Insert records
    with target_engine.connect() as conn:
        for record in records:
            # Build INSERT statement with only columns that exist in record
            record_columns = [col for col in column_names if col in record]
            if not record_columns:
                continue
            
            columns_str = ", ".join([f"`{col}`" for col in record_columns])
            placeholders = ", ".join(["%s" for _ in record_columns])
            insert_sql = f"INSERT INTO `{table_name}` ({columns_str}) VALUES ({placeholders})"
            
            values = [record[col] for col in record_columns]
            conn.execute(text(insert_sql), tuple(values))
        
        conn.commit()


def copy_table_data(source_db: Database, target_db: Database, table_name: str):
    """Copy table data from source to target database."""
    source_engine = source_db.engine
    target_engine = target_db.engine
    
    # Get all data from source
    with source_engine.connect() as source_conn:
        result = source_conn.execute(text(f"SELECT * FROM `{table_name}`"))
        rows = result.fetchall()
        columns = list(result.keys())
    
    if not rows:
        return
    
    # Insert data into target
    with target_engine.connect() as target_conn:
        # Clear existing data
        target_conn.execute(text(f"TRUNCATE TABLE `{table_name}`"))
        target_conn.commit()
        
        # Build INSERT statement
        columns_str = ", ".join([f"`{col}`" for col in columns])
        placeholders = ", ".join(["%s" for _ in columns])
        insert_sql = f"INSERT INTO `{table_name}` ({columns_str}) VALUES ({placeholders})"
        
        # Insert rows in batches for better performance
        batch_size = 100
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i + batch_size]
            for row in batch:
                target_conn.execute(text(insert_sql), tuple(row))
            target_conn.commit()


def copy_table(source_db: Database, target_db: Database, table_name: str, 
               mode: Literal["schema_only", "schema_and_data"] = "schema_and_data"):
    """Copy table from source to target database.
    
    Args:
        source_db: Source database connection
        target_db: Target database connection
        table_name: Name of table to copy
        mode: "schema_only" - copy only structure (empty table), "schema_and_data" - copy structure and data
    """
    # Always copy schema first (this drops and recreates the table, so it's empty)
    copy_table_schema(source_db, target_db, table_name)
    
    # Copy data if requested
    if mode == "schema_and_data":
        copy_table_data(source_db, target_db, table_name)
    # If schema_only, table is already empty after copy_table_schema (DROP + CREATE)


def with_tables_from_production(
    tables: List[str],
    mode: Literal["schema_only", "schema_and_data"] = "schema_and_data",
    restore_after: bool = False,
    records: Optional[Dict[str, List[Dict]]] = None
):
    """
    Decorator to copy tables from production/main database to test database before test.
    
    Similar to CakePHP's test database setup where you specify which tables to copy.
    
    Args:
        tables: List of table names to copy from production to test database
        mode: "schema_only" - copy only table structure, "schema_and_data" - copy structure and data
        restore_after: If True, restore test database to clean state after test
        records: Optional dict mapping table names to lists of record dicts to insert.
                 If provided, these records will be inserted after copying schema.
                 Format: {"table_name": [{"column1": "value1", "column2": "value2"}, ...]}
    
    Example:
        @with_tables_from_production(
            ["companies"], 
            mode="schema_only",
            records={"companies": [{"id": 1, "name": "Test Company"}]}
        )
        async def test_something(page: Page):
            # Test code here
            # companies table has schema from production + specified records
            pass
    """
    def decorator(test_func):
        @wraps(test_func)
        @pytest.mark.asyncio
        async def wrapper(*args, **kwargs):
            # Get database configuration from .env
            config = get_db_config()
            
            # Connect to production and test databases
            production_conn_str = f"mysql+pymysql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
            test_conn_str = f"mysql+pymysql://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['test_database']}"
            
            production_db = Database(production_conn_str)
            test_db = Database(test_conn_str)
            
            # Store original state if restore_after is True
            original_data = {}
            if restore_after:
                for table in tables:
                    session = test_db.get_session()
                    try:
                        result = session.execute(text(f"SELECT * FROM `{table}`"))
                        original_data[table] = result.fetchall()
                    except:
                        original_data[table] = []
                    finally:
                        session.close()
            
            # Copy tables from production to test
            try:
                for table in tables:
                    # Verify we're using test database
                    if config["test_database"] == config["database"]:
                        pytest.fail(f"ERROR: Test database name equals production database name ({config['test_database']}). This would overwrite production data!")
                    
                    copy_table(production_db, test_db, table, mode)
                    
                    # Insert custom records if provided
                    if records and table in records:
                        insert_table_records(test_db, table, records[table])
                        print(f"[TEST FIXTURE] Inserted {len(records[table])} custom records into '{table}'")
                    
                    # Verify table was copied correctly
                    with test_db.engine.connect() as conn:
                        result = conn.execute(text(f"SELECT COUNT(*) as count FROM `{table}`"))
                        count = result.fetchone()[0]
                        if records and table in records:
                            expected_count = f"{len(records[table])} custom records"
                        else:
                            expected_count = "empty" if mode == "schema_only" else "with data"
                        print(f"[TEST FIXTURE] Copied table '{table}' ({mode}) from {config['database']} to {config['test_database']} - {count} rows ({expected_count})")
            except Exception as e:
                pytest.fail(f"Failed to copy tables from production: {e}")
            
            # Run the test
            try:
                result = await test_func(*args, **kwargs)
                return result
            finally:
                # Restore original state if requested
                if restore_after:
                    for table in tables:
                        session = test_db.get_session()
                        try:
                            # Clear table
                            session.execute(text(f"TRUNCATE TABLE `{table}`"))
                            # Restore original data
                            if original_data[table]:
                                # Get column names
                                inspector = inspect(test_db.engine)
                                columns = [col['name'] for col in inspector.get_columns(table)]
                                columns_str = ", ".join([f"`{col}`" for col in columns])
                                placeholders = ", ".join(["%s" for _ in columns])
                                insert_sql = f"INSERT INTO `{table}` ({columns_str}) VALUES ({placeholders})"
                                
                                for row in original_data[table]:
                                    session.execute(text(insert_sql), tuple(row))
                            
                            session.commit()
                        except Exception as e:
                            session.rollback()
                            print(f"Warning: Could not restore table {table}: {e}")
                        finally:
                            session.close()
        
        return wrapper
    return decorator

