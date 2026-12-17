from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, PositiveInt

from jobglob.models.company import StoredCompany


class Board(BaseModel):
    model_config = ConfigDict(url_preserve_empty_path=True)
    url: AnyHttpUrl

    def __hash__(self) -> int:
        return hash(self.url)


class StoredBoard(Board):
    id: PositiveInt
    company: StoredCompany
    active: bool
    date_added: datetime
