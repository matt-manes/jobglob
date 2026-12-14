from datetime import datetime
from typing import Any

from databased import Databased, Rows
from pathier import Pathier, Pathish

import models
from config import Config

root = Pathier(__file__).parent
config = Config.load()


class JobBased(Databased):
    """Database interface for `jobs.db`."""

    def __init__(self, dbpath: Pathish = config.db_path, *args: Any, **kwargs: Any):
        super().__init__(dbpath, *args, log_dir=config.logs_dir, **kwargs)

    def get_listings(
        self, where: str = "1 = 1", order_by: str | None = None
    ) -> list[models.Listing]:
        """Returns `model.Listing` objects satisfying the given `where` clause."""
        data = self.select(
            "listings",
            [
                "listing_id AS l_id",
                "position",
                "location",
                "url",
                "companies.company_id AS c_id",
                "name",
                "listings.date_added AS l_date",
                "companies.date_added AS c_date",
                "date_removed",
                "alive",
            ],
            ["INNER JOIN companies ON listings.company_id = companies.company_id"],
            where=where,
            order_by=order_by,
        )
        return [
            models.Listing(
                models.Company(datum["c_id"], datum["name"], datum["c_date"]),
                datum["l_id"],
                datum["position"],
                datum["location"],
                datum["url"],
                datum["alive"],
                datum["l_date"],
                datum["date_removed"],
            )
            for datum in data
        ]

    def add_application(self, listing_id: int):
        """Add `listing_id` to `applications` table."""
        self.insert(
            "applications",
            ("listing_id", "date_applied"),
            [(listing_id, datetime.now())],
        )

    def add_board(self, board_url: str, company: str):
        """Add `board_url` to `boards` table.

        Adds `company` to `companies` table if it isn't already."""
        board_url = board_url.strip("/")
        self.add_company(company)
        company_id = None
        companies = self.select(
            "companies", ["company_id"], where=f"name = '{company}'"
        )
        if not companies:
            raise RuntimeError(
                f"Could not retrieve a `company_id` for {company} when trying to add board."
            )
        company_id = companies[0]["company_id"]
        self.insert(
            "boards",
            ("url", "company_id", "date_added", "active"),
            [(board_url, company_id, datetime.now(), 1)],
        )

    def add_company(self, name: str):
        """Adds `name` to `companies` table."""
        if not self.count("companies", where=f"name LIKE '{name}'"):
            self.insert("companies", ("name", "date_added"), [(name, datetime.now())])

    def add_listing(self, listing: models.Listing):
        """Add `listing` to the `listings` table."""
        self.insert(
            "listings",
            ("position", "location", "url", "company_id", "date_added"),
            [
                (
                    listing.position,
                    listing.location,
                    listing.url,
                    listing.company.id,
                    listing.date_added,
                )
            ],
        )

    def get_active_boards(self) -> list[models.Board]:
        """Returns a list active boards."""
        return [board for board in self.get_boards() if board.active]

    def get_applications(self) -> list[models.Application]:
        """Returns a list of `models.Application` objects from the database."""
        applied_listings = self.get_listings(
            "listing_id IN (SELECT listing_id FROM applications)", "listing_id"
        )
        return [
            models.Application(listing, datum["application_id"], datum["date_applied"])
            for datum, listing in zip(
                self.select(
                    "applications",
                    ["application_id", "date_applied"],
                    order_by="listing_id",
                ),
                applied_listings,
            )
        ]

    def get_board(self, company_name_stem: str) -> models.Board:
        """Returns a `model.Board` object from `company_name_stem`.

        Primarily used for getting `models.Board` using a scraper's file name."""
        name = company_name_stem.replace("_", " ")
        for board in self.get_boards():
            if board.company.name.lower() == name:
                return board
        raise ValueError(
            f"Could not retrieve a board for company stem `{company_name_stem}`"
        )

    def get_boards(self) -> list[models.Board]:
        """Returns a list of `models.Board` objects from the database."""
        data = self.select(
            "boards",
            [
                "board_id",
                "url",
                "boards.date_added AS b_date",
                "boards.company_id",
                "name",
                "companies.date_added AS c_date",
                "active",
            ],
            ["INNER JOIN companies ON boards.company_id = companies.company_id"],
        )
        return [
            models.Board(
                models.Company(datum["company_id"], datum["name"], datum["c_date"]),
                datum["board_id"],
                datum["url"],
                datum["active"],
                datum["b_date"],
            )
            for datum in data
        ]

    def get_companies(self) -> list[models.Company]:
        """Returns a list of `models.Company` objects from the database."""
        companies = self.select("companies", ["company_id", "name", "date_added"])
        return [
            models.Company(
                company["company_id"], company["name"], company["date_added"]
            )
            for company in companies
        ]

    def get_company_from_name(self, company_name: str) -> models.Company | None:
        """Returns a `models.Company` object from `company_name` (case insensitive) if it exists."""
        try:
            company = self.select("companies", where=f"name LIKE '{company_name}'")[0]
        except Exception:
            return None
        return models.Company(
            company["company_id"], company["name"], company["date_added"]
        )

    def get_company_names(self) -> list[str]:
        """A list of company names from the database."""
        return [company.name for company in self.get_companies()]

    def get_dead_listings(self) -> list[models.Listing]:
        """Returns a list of dead listings from the database."""
        return self.get_listings("alive = 0")

    def get_inactive_boards(self) -> list[models.Board]:
        """Returns a list of boards that have been deactivated (no longer scraped)."""
        return [board for board in self.get_boards() if not board.active]

    def get_all_listings(self) -> list[models.Listing]:
        """Returns a list of `models.Listing` objects from the database."""
        return self.get_listings()

    def get_live_applications(self) -> list[models.Application]:
        """Returns a list of applied for positions where the listing is still up."""
        return [app for app in self.get_applications() if app.listing.alive]

    def get_live_listings(self) -> list[models.Listing]:
        """Returns a list of job listings that are still up."""
        return self.get_listings("alive = 1")

    def get_pinned_dead_listings(self) -> list[models.Listing]:
        """Returns a list of pinned listings that have been taken down."""
        return self.get_listings(
            "alive = 0 AND listing_id IN (SELECT listing_id FROM pinned_listings)"
        )

    def get_pinned_listings(self) -> list[models.Listing]:
        """Returns a list of pinned listings."""
        return self.get_listings(
            "listing_id IN (SELECT listing_id FROM pinned_listings)"
        )

    def get_pinned_live_listings(self) -> list[models.Listing]:
        """Returns a list of pinned listings that are still up."""
        return self.get_listings(
            "alive = 1 AND listing_id IN (SELECT listing_id FROM pinned_listings)"
        )

    def get_rejections(self) -> list[models.Rejection]:
        """Returns a list of rejected applications."""
        rejections = self.select("rejections", order_by="application_id")
        ids = [rejection["application_id"] for rejection in rejections]
        apps = [app for app in self.get_applications() if app.id in ids]
        return [
            models.Rejection(app, row["rejection_id"], row["date_rejected"])
            for app, row in zip(apps, rejections)
        ]

    def get_unseen_listings(self) -> list[models.Listing]:
        """Returns listings that haven't been viewed."""
        return self.get_listings(
            "listing_id NOT IN (SELECT listing_id FROM seen_listings)"
        )

    def get_unseen_live_listings(self) -> list[models.Listing]:
        """Returns listings that haven't been viewed and are still up."""
        return self.get_listings(
            "alive = 1 AND listing_id NOT IN (SELECT listing_id FROM seen_listings)"
        )

    def mark_applications_older_than_30days_as_rejected(self):
        """Mark any applications older than 30 days as rejected."""
        rejected_application_ids = [
            rejection.application.id for rejection in self.get_rejections()
        ]
        for application in self.get_applications():
            if (
                application.id not in rejected_application_ids
                and (datetime.now() - application.date_applied).days > 30
            ):
                print(
                    f"Marking application #{application.id} for listing '{application.listing.id}. {application.listing.position} -- {application.listing.company.name}' as rejected."
                )
                self.mark_rejected(application.id)

    def mark_dead(self, listing_id: int):
        """Mark listing with `listing_id` as dead."""
        self.update("listings", "alive", 0, f"listing_id = {listing_id}")
        self.update(
            "listings", "date_removed", datetime.now(), f"listing_id = {listing_id}"
        )

    def mark_rejected(self, application_id: int):
        """Add `application_id` to `rejections` table."""
        self.insert(
            "rejections",
            ("application_id", "date_rejected"),
            [(application_id, datetime.now())],
        )

    def mark_seen(self, listing_id: int):
        """Add `listing_id` to `seen_listings` table."""
        self.insert("seen_listings", ("listing_id",), [(listing_id,)])

    def pin_listing(self, listing_id: int):
        """Add `listing_id` to `pinned_listings` table."""
        self.insert("pinned_listings", ("listing_id",), [(listing_id,)])

    def reset_alive_status(self, listing_id: int):
        """Update a listing's `alive` column to `1` and `date_removed` column to `NULL`."""
        self.update("listings", "alive", 1, f"listing_id = {listing_id}")
        self.query(
            f"UPDATE listings SET date_removed = NULL WHERE listing_id = {listing_id};"
        )

    def resurrect_listing(self, listing_id: int):
        """Reset alive status and remove from `seen_listings` table."""
        self.reset_alive_status(listing_id)
        self.delete(
            "seen_listings",
            f"listing_id = {listing_id} AND {listing_id} NOT IN (SELECT listing_id FROM pinned_listings)",
        )

    def update_board_url(self, board_id: int, url: str) -> int:
        """Update board with id `board_id` to `url`.

        Returns the number of updated records."""
        return self.update("boards", "url", url, f"board_id = {board_id}")

    def get_scrapers_from_companies(self, companies: list[str]) -> Rows:
        """Return rows from `scrapers` view for `companies`."""
        companies_ = "'" + "','".join(companies) + "'"
        return self.select("scrapers", where=f"company in ({companies_})")

    def add_token(
        self,
        board_id: int,
        token: str,
        purpose: str = "",
        date_added: datetime | None = None,
    ):
        """
        Add a token to the database.

        Parameters
        ----------
        board_id : int
            The board id associated with the token.
        token : str
            The token value
        purpose : str, optional
            The purpose descriptions, by default ""
        date_added : datetime | None, optional
            The date added, by default None. If not given, the current timestamp will be used.
        """
        self.insert(
            "tokens",
            ["board_id", "token", "purpose", "date_added"],
            [[board_id, token, purpose, date_added if date_added else datetime.now()]],
        )

    def get_token(self, board_id: int, purpose: str | None = None) -> str | None:
        """
        Retrieve a token.

        Parameters
        ----------
        board_id : int
            The board id associated with a token.
        purpose : str | None, optional
            The stored description of the token purpose, by default None

        Returns
        -------
        str|None
            The matching token, or `None` if no token was found.
            If multiple tokens are found, only the first will be returned.
        """
        where: str = f"board_id = {board_id}"
        if purpose:
            where += f" AND purpose = '{purpose}'"
        rows: Rows = self.select("tokens", ["token"], where=where)
        if not rows:
            return None
        return rows[0]["token"]

    def listing_exists(self, url: str) -> bool:
        """
        Whether a listing with the given url exists.

        Parameters
        ----------
        url : str

        Returns
        -------
        bool
        """
        return self.count("listings", where=f"url = '{url}'") > 0
