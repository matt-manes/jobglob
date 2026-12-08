from datetime import datetime

from databased import Rows
from typing_extensions import override

import exceptions
import models
from data_service import DataService
from jobbased import JobBased


class LocalDBDataService(DataService):
    @override
    def get_listings(
        self, where: str = "1 = 1", order_by: str | None = None
    ) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_listings(where, order_by)

    @override
    def get_company_listings(self, company_id: int) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_listings(f"listings.company_id = {company_id}")

    @override
    def get_listing_from_id(self, id_: int) -> models.Listing:
        with JobBased() as db:
            listings: list[models.Listing] = db.get_listings(f"listing_id = {id_}")
            if not listings:
                raise exceptions.NoSuchListingException(f"id = {id_}")
            return listings[0]

    @override
    def add_application(self, listing_id: int) -> None:
        with JobBased() as db:
            db.add_application(listing_id)

    @override
    def add_board(self, board_url: str, company: str) -> None:
        with JobBased() as db:
            db.add_board(board_url, company)

    @override
    def add_company(self, name: str) -> None:
        with JobBased() as db:
            db.add_company(name)

    @override
    def add_listing(self, listing: models.Listing) -> bool:
        try:
            with JobBased() as db:
                db.add_listing(listing)
        except Exception:
            return False
        return True

    @override
    def get_active_boards(self) -> list[models.Board]:
        with JobBased() as db:
            return db.get_active_boards()

    @override
    def get_applications(self) -> list[models.Application]:
        with JobBased() as db:
            return db.get_applications()

    @override
    def get_board(self, company_name_stem: str) -> models.Board:
        with JobBased() as db:
            return db.get_board(company_name_stem)

    @override
    def get_boards(self) -> list[models.Board]:
        with JobBased() as db:
            return db.get_boards()

    @override
    def get_companies(self) -> list[models.Company]:
        with JobBased() as db:
            return db.get_companies()

    @override
    def get_company_from_name(self, company_name: str) -> models.Company | None:
        with JobBased() as db:
            return db.get_company_from_name(company_name)

    @override
    def get_company_names(self) -> list[str]:
        with JobBased() as db:
            return db.get_company_names()

    @override
    def get_dead_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_dead_listings()

    @override
    def get_inactive_boards(self) -> list[models.Board]:
        with JobBased() as db:
            return db.get_inactive_boards()

    @override
    def get_all_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_all_listings()

    @override
    def get_live_applications(self) -> list[models.Application]:
        with JobBased() as db:
            return db.get_live_applications()

    @override
    def get_live_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_live_listings()

    @override
    def get_pinned_dead_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_pinned_dead_listings()

    @override
    def get_pinned_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_pinned_listings()

    @override
    def get_pinned_live_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_pinned_live_listings()

    @override
    def get_rejections(self) -> list[models.Rejection]:
        with JobBased() as db:
            return db.get_rejections()

    @override
    def get_unseen_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_unseen_listings()

    @override
    def get_unseen_live_listings(self) -> list[models.Listing]:
        with JobBased() as db:
            return db.get_unseen_live_listings()

    @override
    def mark_applications_older_than_30days_as_rejected(self) -> None:
        with JobBased() as db:
            db.mark_applications_older_than_30days_as_rejected()

    @override
    def mark_dead(self, listing_ids: list[int]) -> None:
        with JobBased() as db:
            for listing_id in listing_ids:
                db.mark_dead(listing_id)

    @override
    def mark_rejected(self, application_id: int) -> None:
        with JobBased() as db:
            db.mark_rejected(application_id)

    @override
    def mark_seen(self, listing_id: int) -> None:
        with JobBased() as db:
            db.mark_seen(listing_id)

    @override
    def pin_listing(self, listing_id: int) -> None:
        with JobBased() as db:
            db.pin_listing(listing_id)

    @override
    def reset_alive_status(self, listing_id: int) -> None:
        with JobBased() as db:
            db.reset_alive_status(listing_id)

    @override
    def resurrect_listings(self, listing_ids: list[int]) -> None:
        with JobBased() as db:
            for listing_id in listing_ids:
                db.resurrect_listing(listing_id)

    @override
    def update_board_url(self, board_id: int, url: str) -> int:
        with JobBased() as db:
            return db.update_board_url(board_id, url)

    @override
    def get_scrapers_from_companies(self, companies: list[str]) -> Rows:
        with JobBased() as db:
            return db.get_scrapers_from_companies(companies)

    @override
    def add_token(
        self,
        board_id: int,
        token: str,
        purpose: str = "",
        date_added: datetime | None = None,
    ) -> None:
        with JobBased() as db:
            db.add_token(board_id, token, purpose, date_added)

    @override
    def get_token(self, board_id: int, purpose: str | None = None) -> str | None:
        with JobBased() as db:
            return db.get_token(board_id, purpose)

    @override
    def listing_exists(self, url: str) -> bool:
        with JobBased() as db:
            return db.listing_exists(url)

    @override
    def is_pinned_listing(self, listing_id: int) -> bool:
        with JobBased() as db:
            pinned_listings: Rows = db.select(
                "pinned_listings", where=f"listing_id = {listing_id}"
            )
        return bool(pinned_listings and listing_id == pinned_listings[0]["listing_id"])
