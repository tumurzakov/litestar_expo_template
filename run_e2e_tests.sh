#!/bin/bash
# Run full-stack E2E tests

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Building and starting services ==="
docker-compose up -d --build

echo "=== Waiting for services to be ready ==="
# Wait for MySQL
echo "Waiting for MySQL..."
timeout 60 bash -c 'until docker-compose exec -T mysql mysqladmin ping -h localhost --silent; do sleep 2; done' || exit 1

# Wait for EventStore
echo "Waiting for EventStore..."
timeout 60 bash -c 'until curl -f http://localhost:2113/health/live > /dev/null 2>&1; do sleep 2; done' || exit 1

# Wait for Backend
echo "Waiting for Backend..."
timeout 60 bash -c 'until curl -f http://localhost:8000/health > /dev/null 2>&1; do sleep 2; done' || exit 1

# Wait for Frontend (if built successfully)
echo "Waiting for Frontend..."
timeout 60 bash -c 'until curl -f http://localhost:8080 > /dev/null 2>&1; do sleep 2; done' || echo "Warning: Frontend not ready, but continuing..."

echo "=== Running E2E tests ==="
cd backend
python -m pytest tests/e2e/test_full_stack.py -v --tb=short

echo "=== Tests completed ==="

