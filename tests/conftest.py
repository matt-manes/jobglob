from datetime import datetime

import pytest

from jobglob.models.company import StoredCompany


@pytest.fixture
def sample_stored_company() -> StoredCompany:
    return StoredCompany(name="JobGlob", id=1, date_added=datetime.now())
