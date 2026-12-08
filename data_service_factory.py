from enum import Enum

import scrape_server_client
from config import Config
from data_service import DataService
from local_db_data_service import LocalDBDataService
from remote_data_service import RemoteDataService


class DataServiceType(Enum):
    LOCAL_SQLITE = 1
    REMOTE = 2


def get_data_service(data_service_type: DataServiceType) -> DataService:
    match data_service_type:
        case DataServiceType.LOCAL_SQLITE:
            return LocalDBDataService()
        case DataServiceType.REMOTE:
            config: Config = Config.load()
            return RemoteDataService(
                scrape_server_client.ScrapeServerClient(
                    config.scrape_server_host, config.scrape_server_port
                )
            )
