from datetime import datetime

from databased import Rows
from typing_extensions import override

import models
from data_service import DataService


class BoardTestingDataService(DataService):
    """
    Dummy dataservice to test whether a given url can be scraped without manual inspection.

    Doesn't interact with any data store.
    """

    def __init__(self, company: str, url: str) -> None:
        self._company: models.Company = models.Company(name=company)
        self._board: models.Board = models.Board(self._company, url=url)

    @override
    def get_board_to_scrape(self) -> models.Board | None:
        return self._board

    @override
    def get_listings(
        self, where: str = "1 = 1", order_by: str | None = None
    ) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_company_listings(self, company_id: int) -> list[models.Listing]:
        return []

    @override
    def get_listing_from_id(self, id_: int) -> models.Listing:
        raise NotImplementedError()

    @override
    def add_application(self, listing_id: int) -> None:
        raise NotImplementedError()

    @override
    def add_board(self, board_url: str, company: str) -> None:
        raise NotImplementedError()

    @override
    def add_company(self, name: str) -> None:
        raise NotImplementedError()

    @override
    def add_listing(self, listing: models.Listing) -> bool:
        return True

    @override
    def get_active_boards(self) -> list[models.Board]:
        raise NotImplementedError()

    @override
    def get_applications(self) -> list[models.Application]:
        raise NotImplementedError()

    @override
    def get_board(self, company_name_stem: str) -> models.Board:
        return self._board

    @override
    def get_boards(self) -> list[models.Board]:
        raise NotImplementedError()

    @override
    def get_companies(self) -> list[models.Company]:
        raise NotImplementedError()

    @override
    def get_company_from_name(self, company_name: str) -> models.Company | None:
        raise NotImplementedError()

    @override
    def get_company_names(self) -> list[str]:
        raise NotImplementedError()

    @override
    def get_dead_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_inactive_boards(self) -> list[models.Board]:
        raise NotImplementedError()

    @override
    def get_all_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_live_applications(self) -> list[models.Application]:
        raise NotImplementedError()

    @override
    def get_live_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_pinned_dead_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_pinned_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_pinned_live_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_rejections(self) -> list[models.Rejection]:
        raise NotImplementedError()

    @override
    def get_unseen_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_unseen_live_listings(self) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def mark_applications_older_than_30days_as_rejected(self) -> None:
        raise NotImplementedError()

    @override
    def mark_dead(self, listing_ids: list[int]) -> None:
        return

    @override
    def mark_rejected(self, application_id: int) -> None:
        raise NotImplementedError()

    @override
    def mark_seen(self, listing_id: int) -> None:
        raise NotImplementedError()

    @override
    def pin_listing(self, listing_id: int) -> None:
        raise NotImplementedError()

    @override
    def reset_alive_status(self, listing_id: int) -> None:
        raise NotImplementedError()

    @override
    def resurrect_listings(self, listing_ids: list[int]) -> None:
        return

    @override
    def update_board_url(self, board_id: int, url: str) -> int:
        raise NotImplementedError()

    @override
    def get_scrapers_from_companies(self, companies: list[str]) -> Rows:
        raise NotImplementedError()

    @override
    def add_token(
        self,
        board_id: int,
        token: str,
        purpose: str = "",
        date_added: datetime | None = None,
    ) -> None:
        raise NotImplementedError()

    @override
    def get_token(self, board_id: int, purpose: str | None = None) -> str | None:
        raise NotImplementedError()

    @override
    def listing_exists(self, url: str) -> bool:
        return False

    @override
    def is_pinned_listing(self, listing_id: int) -> bool:
        raise NotImplementedError()
