import pytest
from pydantic import AnyHttpUrl, ValidationError

from jobglob.models.board import Board
from jobglob.models.company import StoredCompany
from jobglob.models.listing import Listing


def test_listing_prune_strings_when_none(
    listing_url: AnyHttpUrl, stored_company: StoredCompany
) -> None:
    listing: Listing = Listing(url=listing_url, company=stored_company)
    # all strings are `None` so calling `prune_strings` should complete
    # without throwing an exception or modifying values
    listing.prune_strings()
    assert listing.position is None
    assert listing.location is None


def test_listing_prune_strings(
    listing_url: AnyHttpUrl, stored_company: StoredCompany
) -> None:
    listing: Listing = Listing(url=listing_url, company=stored_company)
    listing.position = "Head    of\n\n \n snacks"
    listing.prune_strings()
    assert listing.position == "Head of snacks"
    assert listing.location is None
    listing.location = "   anywhere, \t\n \t  anytown  \n"
    listing.prune_strings()
    assert listing.position == "Head of snacks"
    assert listing.location == "anywhere, anytown"


def test_listing_assignment_validation(
    listing_url: AnyHttpUrl, stored_company: StoredCompany
) -> None:
    listing: Listing = Listing(url=listing_url, company=stored_company)
    with pytest.raises(ValidationError):
        listing.url = AnyHttpUrl("hp://website")


def test_board_trailing_slash_removed() -> None:
    board: Board = Board.model_validate(
        {"url": "https://someats.com/companies/company/"}
    )
    assert board.url.unicode_string() == "https://someats.com/companies/company"
