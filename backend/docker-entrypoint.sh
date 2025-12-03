#!/bin/bash
set -e

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
while ! nc -z mysql 3306; do
  sleep 1
done
echo "MySQL is ready!"

# Determine which database to use (from environment variable)
DB_NAME=${MYSQL_DATABASE:-timcrm}
echo "Running database migrations for ${DB_NAME}..."
alembic upgrade head || echo "Migrations failed or already applied"

# If using test database, also ensure it's properly set up
if [ "$DB_NAME" = "timcrm_test" ]; then
  echo "Using test database: timcrm_test"
fi

# Start the application with reload for development
exec uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

