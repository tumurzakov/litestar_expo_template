#!/bin/bash
# Run full-stack E2E tests

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR/../../.."

echo "Starting docker-compose services..."
cd "$PROJECT_ROOT"
docker-compose up -d --build

echo "Waiting for services to be ready..."
sleep 30

# Wait for frontend
echo "Waiting for frontend..."
for i in {1..60}; do
    if curl -f http://localhost:8080 > /dev/null 2>&1; then
        echo "Frontend is ready!"
        break
    fi
    if [ $i -eq 60 ]; then
        echo "Frontend did not start in time"
        docker-compose logs frontend
        exit 1
    fi
    sleep 2
done

# Wait for backend
echo "Waiting for backend..."
for i in {1..60}; do
    if curl -f http://localhost:8080/api/health > /dev/null 2>&1; then
        echo "Backend is ready!"
        break
    fi
    if [ $i -eq 60 ]; then
        echo "Backend did not start in time"
        docker-compose logs backend
        exit 1
    fi
    sleep 2
done

echo "Running E2E tests..."
cd "$SCRIPT_DIR/../.."
pytest tests/e2e/test_full_stack.py -v --tb=short

echo "Tests completed. Stopping services..."
cd "$PROJECT_ROOT"
docker-compose down

