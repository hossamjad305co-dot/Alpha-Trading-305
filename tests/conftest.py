"""Global pytest configuration and database fixture."""

import asyncio
import pytest
from core.database.session import init_db


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Ensure database tables exist for all test runs."""
    asyncio.run(init_db())
