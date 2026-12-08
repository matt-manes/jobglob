from datetime import datetime

from databased import Rows
from loggi import Logger, getLogger
from typing_extensions import override

import models
from data_service import DataService
from scrape_server_client import ScrapeServerClient


class RemoteDataService(DataService):
    def __init__(self, client: ScrapeServerClient) -> None:
        self._client: ScrapeServerClient = client
        self._logger: Logger = getLogger("remote-data-service", "logs")

    @override
    def get_board_to_scrape(self) -> models.Board | None:
        return self._client.get_board_to_scrape()

    @override
    def get_listings(
        self, where: str = "1 = 1", order_by: str | None = None
    ) -> list[models.Listing]:
        raise NotImplementedError()

    @override
    def get_company_listings(self, company_id: int) -> list[models.Listing]:
        return self._client.get_listings(company_id)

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
        try:
            return bool(self._client.add_listing(listing)["success"])
        except Exception:
            self._logger.exception(f"Listing `{listing}` not added.")
            return False

    @override
    def get_active_boards(self) -> list[models.Board]:
        raise NotImplementedError()

    @override
    def get_applications(self) -> list[models.Application]:
        raise NotImplementedError()

    @override
    def get_board(self, company_name_stem: str) -> models.Board:
        return self._client.get_board(company_name_stem)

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
        try:
            self._client.mark_listings_dead(listing_ids)
        except:
            self._logger.exception(f"Could not mark listings `{listing_ids}` dead.")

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
        try:
            self._client.resurrect_listings(listing_ids)
        except:
            self._logger.exception(f"Could not resurrect listings `{listing_ids}`.")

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
        return self._client.listing_exists(url)

    @override
    def is_pinned_listing(self, listing_id: int) -> bool:
        raise NotImplementedError()
