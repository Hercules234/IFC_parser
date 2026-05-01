import pytest
from database import IFCDatabase


@pytest.fixture
def db():
    database = IFCDatabase(":memory:")
    yield database
    database.close()
