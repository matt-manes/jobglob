from datetime import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from jobglob.models.board import Board, StoredBoard
from jobglob.models.company import Company, StoredCompany
from jobglob.models.listing import Listing, StoredListing
from jobglob.repositories.repository import Repository


def test_add_company(company: Company, repository: Repository) -> None:
    stored_company: StoredCompany = repository.add_company(company)
    date: datetime = datetime.now()
    assert stored_company.name == company.name
    assert stored_company.website == company.website
    assert (stored_company.date_added - date).total_seconds() < 1
    assert stored_company.id > 0


def test_adding_company_twice_throws_integrity_error(
    company: Company, repository: Repository
) -> None:
    repository.add_company(company)
    with pytest.raises(IntegrityError):
        repository.add_company(company)


def test_lookup_company_by_name(company: Company, repository: Repository) -> None:
    returned_stored_company: StoredCompany = repository.add_company(company)
    fetched_stored_company: StoredCompany = repository.get_company_by_name(company.name)
    assert returned_stored_company == fetched_stored_company


def test_lookup_company_by_name_throws_lookup_when_missing(
    company: Company, repository: Repository
) -> None:
    with pytest.raises(LookupError):
        repository.get_company_by_name(company.name)


def test_company_exists(company: Company, repository: Repository) -> None:
    assert not repository.company_exists(company.name)
    repository.add_company(company)
    assert repository.company_exists(company.name)


def test_add_board(board: Board, company: Company, repository: Repository) -> None:
    stored_board: StoredBoard = repository.add_board(board, company)
    assert stored_board.url == board.url
    assert stored_board.company.name == company.name


def test_adding_board_twice_throws_integrity_error(
    board: Board, company: Company, repository: Repository
) -> None:
    repository.add_board(board, company)
    with pytest.raises(IntegrityError):
        repository.add_board(board, company)


def test_adding_board_adds_unstored_company(
    board: Board, company: Company, repository: Repository
) -> None:
    with pytest.raises(LookupError):
        repository.get_company_by_name(company.name)
    repository.add_board(board, company)
    assert company.name == repository.get_company_by_name(company.name).name


def test_adding_board_for_existing_company(
    board: Board, company: Company, repository: Repository
) -> None:
    stored_company: StoredCompany = repository.add_company(company)
    stored_board: StoredBoard = repository.add_board(board, company)
    assert stored_company == stored_board.company


def test_get_board_by_url(
    board: Board, company: Company, repository: Repository
) -> None:
    stored_board: StoredBoard = repository.add_board(board, company)
    assert stored_board == repository.get_board_by_url(board.url)


def test_lookup_board_by_url_throws_lookup_when_missing(
    board: Board, repository: Repository
) -> None:
    with pytest.raises(LookupError):
        repository.get_board_by_url(board.url)


def test_board_url_exists(
    board: Board, company: Company, repository: Repository
) -> None:
    assert not repository.board_url_exists(board.url)
    repository.add_board(board, company)
    assert repository.board_url_exists(board.url)


def test_get_board_by_company(
    board: Board, company: Company, repository: Repository
) -> None:
    repository.add_board(board, company)
    stored_board: StoredBoard = repository.get_board_by_company(company)
    assert stored_board.url == board.url


def test_add_listing(listing: Listing, repository: Repository) -> None:
    repository.add_company(listing.company)
    stored_listing: StoredListing = repository.add_listing(listing)
    assert stored_listing.company.name == listing.company.name
    assert stored_listing.url == listing.url
    assert stored_listing.position == listing.position
    assert stored_listing.location == listing.location


def test_adding_listing_twice_throws_integrity_error(
    listing: Listing, repository: Repository
) -> None:
    repository.add_company(listing.company)
    repository.add_listing(listing)
    with pytest.raises(IntegrityError):
        repository.add_listing(listing)


def test_get_listing_by_url(listing: Listing, repository: Repository) -> None:
    repository.add_company(listing.company)
    repository.add_listing(listing)
    stored_listing: StoredListing = repository.get_listing_by_url(listing.url)
    assert stored_listing.url == listing.url


def test_get_listing_by_url_throws_lookup_when_missing(
    listing: Listing, repository: Repository
) -> None:
    with pytest.raises(LookupError):
        repository.get_listing_by_url(listing.url)


def test_listing_url_exists(listing: Listing, repository: Repository) -> None:
    repository.add_company(listing.company)
    assert repository.listing_url_exists(listing.url) == False
    repository.add_listing(listing)
    assert repository.listing_url_exists
