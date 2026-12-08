import time
from datetime import datetime, timedelta

import data_service_factory
import logglob
import models
from data_service import DataService
from jobglob import ScraperLoader
from jobgruel import JobGruel


class RemoteGlobber:
    def __init__(self) -> None:
        self._scraper_loader = ScraperLoader()
        self._data_service: DataService = data_service_factory.get_data_service(
            data_service_factory.DataServiceType.REMOTE
        )
        self._sleep_time: float = 60

    def _scrape_board(self, board: models.Board) -> None:
        class_: type[JobGruel] | None = self._scraper_loader.get_scraper_class(board)
        if not class_:
            print(f"No scraper class could be found for {board.company.name}")
        else:
            start: datetime = datetime.now() - timedelta(seconds=2)
            scraper: JobGruel = class_(
                board,
                self._data_service,
            )
            scraper.show_parse_items_prog_bar = True
            scraper.scrape()
            print(logglob.load_log(scraper.board.company.name).filter_dates(start))

    def run(self) -> None:
        while True:
            board: models.Board | None = self._data_service.get_board_to_scrape()
            if board:
                print(f"Scraping {board.url}")
                self._scrape_board(board)
            else:
                print("No board received.")
                print(f"Sleeping for {self._sleep_time}s at {datetime.now()}.")
                time.sleep(self._sleep_time)


def main() -> None:
    """ """
    globber: RemoteGlobber = RemoteGlobber()
    globber.run()


if __name__ == "__main__":
    main()
