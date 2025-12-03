-- Initialize test database for E2E tests
-- This script runs automatically when MySQL container starts for the first time
-- (via /docker-entrypoint-initdb.d/ volume mount)

CREATE DATABASE IF NOT EXISTS timcrm_test;
GRANT ALL PRIVILEGES ON timcrm_test.* TO 'timcrm_user'@'%';
FLUSH PRIVILEGES;

