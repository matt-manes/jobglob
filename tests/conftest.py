from datetime import datetime

import pytest
from pydantic import AnyHttpUrl

from jobglob.database.sqlite_database import SqliteDatabase
from jobglob.logging import logger
from jobglob.models.board import Board
from jobglob.models.company import Company, StoredCompany
from jobglob.repositories.repository import Repository


@pytest.fixture
def stored_company() -> StoredCompany:
    return StoredCompany(name="Some Company", id=1, date_added=datetime.now())


@pytest.fixture
def company() -> Company:
    return Company(name="Some Company", website=AnyHttpUrl("https://somecompany.com"))


@pytest.fixture
def board() -> Board:
    return Board(url=AnyHttpUrl("https://someats.com/company"))


@pytest.fixture
def repository() -> Repository:
    return Repository(SqliteDatabase())


def pytest_sessionstart(session: pytest.Session) -> None:
    logger.disable("jobglob")
