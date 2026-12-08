from abc import ABC, abstractmethod
from datetime import datetime

from databased import Rows

import models


class DataService(ABC):
    # TODO Change anything that uses this so it can be removed from the interface
    @abstractmethod
    def get_listings(
        self, where: str = "1 = 1", order_by: str | None = None
    ) -> list[models.Listing]:
        """Return listings matching the supplied filters.

        Parameters
        ----------
        where : str, optional
            SQL WHERE clause used to filter listings.
        order_by : str | None, optional
            SQL ordering expression for the returned listings.

        Returns
        -------
        list[models.Listing]
            Listings matching ``where``, ordered by ``order_by`` when provided.
        """
        raise NotImplementedError()

    def get_board_to_scrape(self) -> models.Board | None:
        raise NotImplementedError()

    @abstractmethod
    def get_company_listings(self, company_id: int) -> list[models.Listing]:
        """
        Return all listings for the given company.

        Parameters
        ----------
        company_id : int
            The company id for the listings.

        Returns
        -------
        list[models.Listing]
        """
        raise NotImplementedError()

    @abstractmethod
    def get_listing_from_id(self, id_: int) -> models.Listing:
        """
        Get a listing from its id.

        Parameters
        ----------
        id_ : int

        Returns
        -------
        models.Listing
        """
        raise NotImplementedError()

    @abstractmethod
    def add_application(self, listing_id: int) -> None:
        """Record an application for a listing.

        Parameters
        ----------
        listing_id : int
            Identifier of the listing applied to.
        """
        raise NotImplementedError()

    @abstractmethod
    def add_board(self, board_url: str, company: str) -> None:
        """Add a board URL and associate it with a company.

        Parameters
        ----------
        board_url : str
            URL of the company's job board.
        company : str
            Company associated with the board.
        """
        raise NotImplementedError()

    @abstractmethod
    def add_company(self, name: str) -> None:
        """Add a company.

        Parameters
        ----------
        name : str
            Name of the company to add.
        """
        raise NotImplementedError()

    @abstractmethod
    def add_listing(self, listing: models.Listing) -> bool:
        """Add a job listing.

        Parameters
        ----------
        listing : models.Listing
            Listing to add.

        Returns
        -------
        bool
            Whether adding the listing was successful.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_active_boards(self) -> list[models.Board]:
        """Return active boards.

        Returns
        -------
        list[models.Board]
            Active boards.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_applications(self) -> list[models.Application]:
        """Return recorded applications.

        Returns
        -------
        list[models.Application]
            Recorded applications.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_board(self, company_name_stem: str) -> models.Board:
        """Return the board matching a company's name stem.

        Parameters
        ----------
        company_name_stem : str
            Company name, commonly derived from a scraper's file name.

        Returns
        -------
        models.Board
            Matching board.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_boards(self) -> list[models.Board]:
        """Return all boards.

        Returns
        -------
        list[models.Board]
            All boards.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_companies(self) -> list[models.Company]:
        """Return all companies.

        Returns
        -------
        list[models.Company]
            All companies.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_company_from_name(self, company_name: str) -> models.Company | None:
        """Return the company matching a name, if one exists.

        Parameters
        ----------
        company_name : str
            Company name to search for.

        Returns
        -------
        models.Company | None
            Matching company, or ``None`` if it does not exist.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_company_names(self) -> list[str]:
        """Return all company names.

        Returns
        -------
        list[str]
            Company names.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_dead_listings(self) -> list[models.Listing]:
        """Return listings that are no longer active.

        Returns
        -------
        list[models.Listing]
            Inactive listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_inactive_boards(self) -> list[models.Board]:
        """Return boards that are deactivated.

        Returns
        -------
        list[models.Board]
            Deactivated boards.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_all_listings(self) -> list[models.Listing]:
        """Return all listings.

        Returns
        -------
        list[models.Listing]
            All listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_live_applications(self) -> list[models.Application]:
        """Return applications whose listings are still active.

        Returns
        -------
        list[models.Application]
            Applications for active listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_live_listings(self) -> list[models.Listing]:
        """Return listings that are still active.

        Returns
        -------
        list[models.Listing]
            Active listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_pinned_dead_listings(self) -> list[models.Listing]:
        """Return pinned listings that are no longer active.

        Returns
        -------
        list[models.Listing]
            Inactive pinned listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_pinned_listings(self) -> list[models.Listing]:
        """Return pinned listings.

        Returns
        -------
        list[models.Listing]
            Pinned listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_pinned_live_listings(self) -> list[models.Listing]:
        """Return pinned listings that are still active.

        Returns
        -------
        list[models.Listing]
            Active pinned listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_rejections(self) -> list[models.Rejection]:
        """Return recorded application rejections.

        Returns
        -------
        list[models.Rejection]
            Recorded rejections.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_unseen_listings(self) -> list[models.Listing]:
        """Return listings that have not been viewed.

        Returns
        -------
        list[models.Listing]
            Unviewed listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_unseen_live_listings(self) -> list[models.Listing]:
        """Return unviewed listings that are still active.

        Returns
        -------
        list[models.Listing]
            Active, unviewed listings.
        """
        raise NotImplementedError()

    @abstractmethod
    def mark_applications_older_than_30days_as_rejected(self) -> None:
        """Mark applications older than 30 days as rejected."""
        raise NotImplementedError()

    @abstractmethod
    def mark_dead(self, listing_ids: list[int]) -> None:
        """Mark listings as no longer active.

        Parameters
        ----------
        listing_ids : list[int]
            Identifiers of the listings to mark as inactive.
        """
        raise NotImplementedError()

    @abstractmethod
    def mark_rejected(self, application_id: int) -> None:
        """Mark an application as rejected.

        Parameters
        ----------
        application_id : int
            Identifier of the application to reject.
        """
        raise NotImplementedError()

    @abstractmethod
    def mark_seen(self, listing_id: int) -> None:
        """Mark a listing as viewed.

        Parameters
        ----------
        listing_id : int
            Identifier of the listing to mark as viewed.
        """
        raise NotImplementedError()

    @abstractmethod
    def pin_listing(self, listing_id: int) -> None:
        """Pin a listing.

        Parameters
        ----------
        listing_id : int
            Identifier of the listing to pin.
        """
        raise NotImplementedError()

    @abstractmethod
    def reset_alive_status(self, listing_id: int) -> None:
        """Mark a listing as active and clear its removal date.

        Parameters
        ----------
        listing_id : int
            Identifier of the listing to reactivate.
        """
        raise NotImplementedError()

    @abstractmethod
    def resurrect_listings(self, listing_ids: list[int]) -> None:
        """Reactivate listings and remove their viewed status.

        Parameters
        ----------
        listing_ids : list[int]
            Identifiers of the listings to resurrect.
        """
        raise NotImplementedError()

    @abstractmethod
    def update_board_url(self, board_id: int, url: str) -> int:
        """Update a board's URL.

        Parameters
        ----------
        board_id : int
            Identifier of the board to update.
        url : str
            New URL for the board.

        Returns
        -------
        int
            Number of updated records.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_scrapers_from_companies(self, companies: list[str]) -> Rows:
        """Return scraper rows for the specified companies.

        Parameters
        ----------
        companies : list[str]
            Company names used to filter the scraper rows.

        Returns
        -------
        Rows
            Matching scraper rows.
        """
        raise NotImplementedError()

    @abstractmethod
    def add_token(
        self,
        board_id: int,
        token: str,
        purpose: str = "",
        date_added: datetime | None = None,
    ) -> None:
        """Add a token associated with a board.

        Parameters
        ----------
        board_id : int
            Identifier of the board associated with the token.
        token : str
            Token value to store.
        purpose : str, optional
            Description of the token's purpose.
        date_added : datetime | None, optional
            Date added, or the current time when omitted.
        """
        raise NotImplementedError()

    @abstractmethod
    def get_token(self, board_id: int, purpose: str | None = None) -> str | None:
        """Return a token for a board and optional purpose.

        Parameters
        ----------
        board_id : int
            Identifier of the board associated with the token.
        purpose : str | None, optional
            Purpose used to filter tokens.

        Returns
        -------
        str | None
            Matching token, or ``None`` if no token is found.
        """
        raise NotImplementedError()

    @abstractmethod
    def listing_exists(self, url: str) -> bool:
        """
        Whether a listing with the given url already exists.

        Parameters
        ----------
        url : str

        Returns
        -------
        bool
        """
        raise NotImplementedError()

    @abstractmethod
    def is_pinned_listing(self, listing_id: int) -> bool:
        """
        Whether this listing is pinned or not.

        Parameters
        ----------
        listing_id : int

        Returns
        -------
        bool
        """
        raise NotImplementedError()
