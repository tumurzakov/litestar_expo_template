#!/bin/bash
set -e

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
while ! nc -z mysql 3306; do
  sleep 1
done
echo "MySQL is ready!"

# Run database migrations
echo "Running database migrations..."
alembic upgrade head || echo "Migrations failed or already applied"

# Start the application with reload for development
exec uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

