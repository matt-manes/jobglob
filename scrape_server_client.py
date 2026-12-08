import time
from dataclasses import asdict
from datetime import datetime
from typing import Any

from gruel import Response, request
from loggi import Logger, getLogger
from noiftimer import noiftimer

import models


class ScrapeServerClient:
    def __init__(self, host: str, port: str | None = None) -> None:
        self._base_url: str = host + (f":{port}" if port else "")
        self._logger: Logger = getLogger("scrape_server_client", "logs")

    def _to_board(self, data: dict[str, Any]) -> models.Board:
        data["company"] = models.Company(**data["company"])
        return models.Board(**data)

    def _to_listing(self, data: dict[str, Any]) -> models.Listing:
        data["company"] = models.Company(**data["company"])
        return models.Listing(**data)

    def _listing_to_body(self, listing: models.Listing) -> dict[str, Any]:
        body: dict[str, Any] = asdict(listing)
        return body

    def _send(self, path: str, method: str = "get", body: Any = None) -> Response:
        url: str = f"{self._base_url}{path}"
        return request(url, method, logger=self._logger, json=body)

    def get_board(self, company_name_stem: str) -> models.Board:
        response: Response = self._send(f"/board/{company_name_stem}")
        response.raise_for_status()
        return self._to_board(response.json())

    def get_board_to_scrape(self) -> models.Board:
        response: Response = self._send("/board-to-scrape")
        response.raise_for_status()
        data: Any = response.json()
        # response is either a board or the minimum time until one is elligible
        if isinstance(data, float):
            print("No elligible boards.")
            print(f"Sleeping for {noiftimer.Timer.format_time(data)}.")
            time.sleep(data)
            return self.get_board_to_scrape()
        return self._to_board(response.json())

    def get_listings(self, company_id: int) -> list[models.Listing]:
        response: Response = self._send(f"/company/{company_id}/listings")
        response.raise_for_status()
        return [self._to_listing(listing) for listing in response.json()]

    def add_listing(self, listing: models.Listing) -> dict[str, bool | str]:
        response: Response = self._send(
            "/listings/add", "post", self._listing_to_body(listing)
        )
        return response.json()

    def listing_exists(self, url: str) -> bool:
        response: Response = self._send(f"/listings/exists", body=url)
        response.raise_for_status()
        return bool(response.json()["exists"])

    def mark_listings_dead(self, listing_ids: list[int]) -> None:
        response: Response = self._send("/listings/mark-dead", "post", listing_ids)
        response.raise_for_status()

    def resurrect_listings(self, listing_ids: list[int]) -> None:
        response: Response = self._send("/listings/resurrect", "post", listing_ids)
        response.raise_for_status()

    def test(self) -> None:
        body: dict[str, Any] = {
            "company": asdict(models.Company(21, "testcomp", datetime.now())),
            "listing_ids": [1, 2, 3, 4],
        }
        body["company"]["date_added"] = body["company"]["date_added"].isoformat()
        response: Response = self._send(
            "/test",
            "post",
            body,
        )
        print(response.status_code)


def main() -> None:
    """ """
    s = ScrapeServerClient("http://127.0.0.1", "8000")
    # b = s.get_board("sram")
    # print(b)
    # l = s.get_listings(b.company.id)[0]
    # print(s.listing_exists(l.url))
    print(s.get_board_to_scrape())


if __name__ == "__main__":
    main()
