import pytest
from pydantic import AnyHttpUrl, ValidationError

from jobglob.models.company import StoredCompany
from jobglob.models.listing import Listing


def test_listing_prune_strings_when_none(sample_stored_company: StoredCompany) -> None:
    listing: Listing = Listing(company=sample_stored_company)
    # all strings are `None` so calling `prune_strings` should complete
    # without throwing an exception or modifying values
    listing.prune_strings()
    assert listing.position is None
    assert listing.location is None


def test_listing_prune_strings(sample_stored_company: StoredCompany) -> None:
    listing: Listing = Listing(company=sample_stored_company)
    listing.position = "Head    of\n\n \n snacks"
    listing.prune_strings()
    assert listing.position == "Head of snacks"
    assert listing.location is None
    listing.location = "   anywhere, \t\n \t  anytown  \n"
    listing.prune_strings()
    assert listing.position == "Head of snacks"
    assert listing.location == "anywhere, anytown"


def test_listing_assignment_validation(sample_stored_company: StoredCompany) -> None:
    listing: Listing = Listing(company=sample_stored_company)
    with pytest.raises(ValidationError):
        listing.url = AnyHttpUrl("hp://website")
