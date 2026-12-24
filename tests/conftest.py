"""Shared pytest fixtures: a fresh in-memory database and one user per role."""

import pytest

from sms.database import get_connection, init_db
from sms.seed import seed_demo


@pytest.fixture
def conn():
    """A new in-memory database with the demo data, closed after the test."""
    connection = get_connection(":memory:")
    init_db(connection)
    seed_demo(connection)
    yield connection
    connection.close()


@pytest.fixture
def admin():
    return {"username": "admin", "role": "admin"}


@pytest.fixture
def lecturer():
    return {"username": "lecturer1", "role": "lecturer"}


@pytest.fixture
def student():
    return {"username": "s001", "role": "student"}
