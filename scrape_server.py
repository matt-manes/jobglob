import random
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Annotated

from fastapi import Body, Depends, FastAPI, Response, status
from loggi import Logger, getLogger
from pydantic import BaseModel

import models
from data_service import DataService
from local_db_data_service import LocalDBDataService

app = FastAPI()

data_service: DataService = LocalDBDataService()
logger: Logger = getLogger("scrape_server", "logs")


class ScrapeList:
    def __init__(self) -> None:
        self._scrape_list: list[models.Board] = []
        self._scrape_tracker: dict[models.Board, datetime] = {}
        self._cool_down: float = 60 * 60 * 2
        # so _is_elligible doesn't have to call `datetime.now()` over and over
        self._current_time: datetime = datetime.now()
        self._load()

    def _update_current_time(self) -> None:
        self._current_time = datetime.now()

    def _is_elligible(self, board: models.Board) -> bool:
        return (
            board not in self._scrape_tracker
            or (self._current_time - self._scrape_tracker[board]).total_seconds()
            >= self._cool_down
        )

    def get_min_wait_time(self) -> float:
        now: datetime = datetime.now()
        return min(
            (
                (self._scrape_tracker[board] + timedelta(seconds=self._cool_down)) - now
            ).total_seconds()
            for board in self._scrape_tracker
        )

    def _load(self) -> None:
        boards: list[models.Board] = data_service.get_active_boards()
        logger.logprint(f"Loaded {len(boards)} active boards.")
        self._update_current_time()
        logger.debug(self._scrape_tracker)
        boards = [board for board in boards if self._is_elligible(board)]
        logger.logprint(f"{len(boards)} elligible boards.")
        for _ in range(10):
            random.shuffle(boards)
        self._scrape_list = boards

    def pop(self) -> models.Board | None:
        if not self._scrape_list:
            self._load()
        if not self._scrape_list:
            # no elligible boards
            return None
        board: models.Board = self._scrape_list.pop()
        self._scrape_tracker[board] = datetime.now()
        return board


@lru_cache
def get_scrape_list() -> ScrapeList:
    return ScrapeList()


class Company(BaseModel):
    id: int
    name: str
    date_added: datetime

    def to_jobglob_listing(self) -> models.Company:
        return models.Company(self.id, self.name, self.date_added)


class Listing(BaseModel):
    company: Company
    id: int
    position: str
    location: str
    url: str
    alive: bool
    date_added: datetime
    date_removed: datetime | None

    def to_jobglob_listing(self) -> models.Listing:
        return models.Listing(
            self.company.to_jobglob_listing(),
            self.id,
            self.position,
            self.location,
            self.url,
            self.alive,
            self.date_added,
            self.date_removed,
        )


@app.get("/yeet")
async def yeet() -> str:
    return "yeet"


@app.get("/board-to-scrape")
async def get_board_to_scrape(
    scrape_list: Annotated[ScrapeList, Depends(get_scrape_list)],
) -> models.Board | None:
    return scrape_list.pop()


@app.get("/board/{company_name_stem}")
async def get_board(company_name_stem: str) -> models.Board:
    return data_service.get_board(company_name_stem)


@app.get("/company/{company_id}/listings")
async def get_listings(company_id: int) -> list[models.Listing]:
    return data_service.get_company_listings(company_id)


@app.get("/listings/exists")
async def listing_exists(url: Annotated[str, Body()]) -> dict[str, bool]:
    return {"exists": data_service.listing_exists(url)}


@app.post("/listings/add", status_code=status.HTTP_201_CREATED)
async def add_listing(listing: Listing, response: Response) -> dict[str, bool | str]:
    if data_service.listing_exists(listing.url):
        logger.logprint(f"Listing with url `{listing.url}` already exists.", "DEBUG")
        response.status_code = status.HTTP_409_CONFLICT
        return {"success": False, "message": "already exists"}
    try:
        data_service.add_listing(listing.to_jobglob_listing())
        logger.logprint(f"Added listing: {listing}", "DEBUG")
        return {"success": True, "message": ""}
    except:
        print(f"Failed to add listing: {listing}.")
        logger.exception(f"Failed to add listing: {listing}.")
        return {"success": False, "message": "unknown error"}


@app.post("/listings/mark-dead")
async def mark_listings_dead(listing_ids: Annotated[list[int], Body()]) -> None:
    # TODO don't make client wait for this
    for id_ in listing_ids:
        try:
            listing: models.Listing = data_service.get_listing_from_id(id_)
            logger.logprint(f"Marking listing dead: {listing}", "DEBUG")
            if data_service.is_pinned_listing(id_):
                logger.logprint(f"Pinned listing marked as dead: {listing}", "DEBUG")
        except Exception as e:
            logger.exception(f"Error loading listing with id `{id_}`.")
            print(e)
    data_service.mark_dead(listing_ids)


@app.post("/listings/resurrect")
async def resurrect_listings(listing_ids: Annotated[list[int], Body()]) -> None:
    # TODO don't make client wait for this
    for id_ in listing_ids:
        try:
            listing: models.Listing = data_service.get_listing_from_id(id_)
            logger.logprint(f"Resurrecting listing: {listing}")
            if data_service.is_pinned_listing(id_):
                logger.logprint(f"Pinned listing resurrected: {listing}", "DEBUG")
        except Exception as e:
            logger.exception(f"Error loading listing with id `{id_}`.")
            print(e)
    data_service.resurrect_listings(listing_ids)
