# Database Setup for E2E Tests

## Test Database Isolation

Pytest E2E tests use a fixture-based approach for database management, similar to CakePHP's test database setup.

### Automatic Test Database Initialization

The test database (`timcrm_test`) is **automatically created** when you start the project with `docker-compose up`:

1. **MySQL init script** (`backend/init-test-db.sql`) runs automatically on first MySQL startup
2. **Test database** `timcrm_test` is created with proper permissions
3. **Migrations** are automatically applied to test database via `docker-entrypoint.sh`
4. **Tests** use test database by default (via `MYSQL_DATABASE_TEST` environment variable)

### Current Approach: Separate Test Database + Clean Before Each Test

The `clean_database` fixture (in `conftest.py`) automatically:
- Uses test database (`timcrm_test`) if available, otherwise falls back to regular database
- Cleans the `companies` table before each test
- Ensures test isolation: Each test starts with a clean database
- No data pollution: Tests don't affect production/development data

### Manual Setup (if needed)

If you need to manually create the test database:

1. **Create a test database:**
   ```sql
   CREATE DATABASE timcrm_test;
   GRANT ALL PRIVILEGES ON timcrm_test.* TO 'timcrm_user'@'%';
   FLUSH PRIVILEGES;
   ```

2. **Run migrations on test database:**
   ```bash
   MYSQL_DATABASE=timcrm_test alembic upgrade head
   ```

3. **Run tests:**
   ```bash
   MYSQL_DATABASE_TEST=timcrm_test pytest tests/e2e/
   ```

### Production Data Copying (Advanced)

For a true CakePHP-like experience where test DB is copied from production:

1. Create a fixture that:
   - Dumps production schema and data
   - Restores to test database
   - Runs before test suite

2. Example fixture:
   ```python
   @pytest.fixture(scope="session", autouse=True)
   def setup_test_database():
       # Dump production DB
       subprocess.run(["mysqldump", ...])
       # Restore to test DB
       subprocess.run(["mysql", ...])
   ```

### Best Practices

- **Development**: Use `clean_database` fixture (current approach)
- **CI/CD**: Use separate test database (`MYSQL_DATABASE_TEST`)
- **Production-like testing**: Copy production schema/data to test DB

### Environment Variables

- `MYSQL_DATABASE_TEST`: Use separate test database (optional)
- `MYSQL_DATABASE`: Regular database (default: `timcrm`)
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`: Connection settings

