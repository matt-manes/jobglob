from datetime import datetime

from pydantic import AnyHttpUrl
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from jobglob.database.abstract_database import AbstractDatabase
from jobglob.logging import logger
from jobglob.models.board import Board, StoredBoard
from jobglob.models.company import Company, StoredCompany
from jobglob.models.listing import Listing, StoredListing
from jobglob.repositories.entities import BoardRecord, CompanyRecord, ListingRecord


class Repository:
    def __init__(self, database: AbstractDatabase) -> None:
        self._database: AbstractDatabase = database

    def add_company(self, company: Company) -> StoredCompany:
        with self._database.session_factory.begin() as session:
            logger.debug(f"Adding company '{company.name}' to the database.")
            record: CompanyRecord = CompanyRecord(
                name=company.name,
                website=str(company.website) if company.website else None,
                date_added=datetime.now(),
            )
            session.add(record)
            try:
                session.flush()
            except IntegrityError:
                logger.error(f"Company '{company.name}' already exists.")
                raise
            except Exception:
                logger.exception("Unknown error when flushing database.")
                raise
            else:
                logger.debug(f"Company '{company.name}' successfully saved.")
            return record.to_model()

    def get_company_by_name(self, name: str) -> StoredCompany:
        with self._database.session_factory.begin() as session:
            record: CompanyRecord | None = session.scalar(
                select(CompanyRecord).where(CompanyRecord.name == name)
            )
            if not record:
                raise LookupError(f"No company with name '{name}'.")
            return record.to_model()

    def company_exists(self, name: str) -> bool:
        try:
            self.get_company_by_name(name)
            return True
        except LookupError:
            return False

    def get_companies(self) -> list[StoredCompany]:
        with self._database.session_factory.begin() as session:
            return [
                record.to_model() for record in session.scalars(select(CompanyRecord))
            ]

    def get_board_by_url(self, url: str | AnyHttpUrl) -> StoredBoard:
        with self._database.session_factory.begin() as session:
            record: BoardRecord | None = session.scalar(
                select(BoardRecord).where(BoardRecord.url == str(url))
            )
            if not record:
                raise LookupError(f"No board with url `{url}`.")
            return record.to_model()

    def get_board_by_company(self, company: Company) -> StoredBoard:
        with self._database.session_factory.begin() as session:
            record: BoardRecord | None = session.scalar(
                select(BoardRecord).where(
                    BoardRecord.company.has(CompanyRecord.name == company.name)
                )
            )
            if not record:
                raise LookupError(f"No board for company '{company.name}'.")
            return record.to_model()

    def board_url_exists(self, url: str | AnyHttpUrl) -> bool:
        try:
            self.get_board_by_url(url)
            return True
        except LookupError:
            return False

    def add_board(self, board: Board, company: Company) -> StoredBoard:
        stored_company: StoredCompany = (
            self.get_company_by_name(company.name)
            if self.company_exists(company.name)
            else self.add_company(company)
        )
        with self._database.session_factory.begin() as session:
            logger.debug(
                f"Adding board `{board.url}` for company '{stored_company.name}'."
            )
            record: BoardRecord = BoardRecord(
                url=board.url.unicode_string(),
                active=True,
                date_added=datetime.now(),
                company_id=stored_company.id,
            )
            session.add(record)
            try:
                session.flush()
            except IntegrityError:
                logger.error(f"Board '{board.url}' already exists.")
                raise
            except Exception:
                logger.exception("Unknown error when flushing database.")
                raise
            else:
                logger.debug(f"Board '{board.url}' successfully saved.")
            return record.to_model()

    def get_boards(self) -> list[StoredBoard]:
        with self._database.session_factory.begin() as session:
            return [
                record.to_model() for record in session.scalars(select(BoardRecord))
            ]

    def get_active_boards(self) -> list[StoredBoard]:
        with self._database.session_factory.begin() as session:
            return [
                record.to_model()
                for record in session.scalars(
                    select(BoardRecord).where(BoardRecord.active)
                )
            ]

    def get_inactive_boards(self) -> list[StoredBoard]:
        with self._database.session_factory.begin() as session:
            return [
                record.to_model()
                for record in session.scalars(
                    select(BoardRecord).where(BoardRecord.active == False)
                )
            ]

    def get_listings(self) -> list[StoredListing]:
        with self._database.session_factory.begin() as session:
            return [
                record.to_model() for record in session.scalars(select(ListingRecord))
            ]

    def add_listing(self, listing: Listing) -> StoredListing:
        with self._database.session_factory.begin() as session:
            logger.debug(
                f"Adding listing '{listing.url}' for company '{listing.company.name}'."
            )
            record: ListingRecord = ListingRecord(
                url=listing.url.unicode_string(),
                company_id=listing.company.id,
                position=listing.position,
                location=listing.location,
                alive=listing.alive,
                date_added=datetime.now(),
                date_removed=None,
            )
            session.add(record)
            try:
                session.flush()
            except IntegrityError:
                logger.error(f"Listing '{listing.url}' already exists.")
                raise
            except Exception:
                logger.exception("Unknown error when flushing database.")
                raise
            else:
                logger.debug(f"Listing '{listing.url}' successfully saved.")
            return record.to_model()

    def get_listing_by_url(self, url: str | AnyHttpUrl) -> StoredListing:
        with self._database.session_factory.begin() as session:
            record: ListingRecord | None = session.scalar(
                select(ListingRecord).where(ListingRecord.url == str(url))
            )
            if not record:
                raise LookupError(f"No listing with url `{url}`.")
            return record.to_model()

    def listing_url_exists(self, url: str | AnyHttpUrl) -> bool:
        try:
            self.get_listing_by_url(url)
            return True
        except LookupError:
            return False
