import os
import shutil
import tempfile

_TEST_DB_DIR = None


def pytest_configure(config):
    """Point DATABASE_URL to an isolated temporary SQLite file before app import."""
    global _TEST_DB_DIR
    _TEST_DB_DIR = tempfile.mkdtemp(prefix="routeq_pytest_")
    db_path = os.path.join(_TEST_DB_DIR, "test_lmd.db")
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"


def pytest_unconfigure(config):
    """Dispose SQLAlchemy engine and remove temporary test database directory."""
    try:
        from backend.app.db.session import engine
        engine.dispose()
    except Exception:
        pass
    if _TEST_DB_DIR and os.path.isdir(_TEST_DB_DIR):
        shutil.rmtree(_TEST_DB_DIR, ignore_errors=True)
