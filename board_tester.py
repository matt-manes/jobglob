from gruel import request
from pathier import Pathier
from printbuddies import track

import models
from board_testing_data_service import BoardTestingDataService
from jobglob import ScraperLoader
from jobgruel import JobGruel


def is_scrapable(company: str, url: str) -> bool:
    loader: ScraperLoader = ScraperLoader()
    data_service: BoardTestingDataService = BoardTestingDataService(company, url)
    board: models.Board = data_service.get_board(company)
    class_: type[JobGruel] | None = loader.get_scraper_class(board)
    if not class_:
        return False
    scraper: JobGruel = class_(board, data_service)
    scraper.scrape()
    return len(scraper.parsed_items) > 0


def save_hit(company: str, url: str) -> None:
    path: Pathier = Pathier("output/ready-to-add.json")
    if not path.exists():
        path.dumps({})
    data: dict[str, str] = path.loads()
    data[company] = url
    path.dumps(data, indent=2)


def remove_from_original(company: str) -> None:
    path: Pathier = Pathier("output/crawled-companies-needs-review.json")
    data: dict[str, dict[str, list[str]]] = path.loads()
    del data[company]
    path.dumps(data, indent=2)


def save_miss(company: str, urls: list[str]) -> None:
    path: Pathier = Pathier("output/tester-misses.json")
    if not path.exists():
        path.dumps({})
    data: dict[str, list[str]] = path.loads()
    data[company] = urls
    path.dumps(data, indent=2)


def main() -> None:
    """ """
    data: dict[str, dict[str, list[str]]] = Pathier(
        "output/crawled-companies-needs-review.json"
    ).loads()
    for company, datum in track(data.items()):
        print(f"Checking urls for {company}")
        urls: list[str] = sorted(list(set(datum["board_urls"])), key=lambda u: len(u))
        for url in urls:
            print(f"Checking {url}")
            if is_scrapable(company, url):
                save_hit(company, request(url).url)
                remove_from_original(company)
                break


if __name__ == "__main__":
    main()
