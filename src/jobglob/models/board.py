from datetime import datetime
from typing import Any, override

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, PositiveInt

from jobglob.models.company import StoredCompany
from jobglob.utilities.text import remove_trailing_path_slash


class Board(BaseModel):
    model_config = ConfigDict(url_preserve_empty_path=True)
    url: AnyHttpUrl

    def __hash__(self) -> int:
        return hash(self.url)

    @override
    def model_post_init(self, context: Any) -> None:
        self.url = AnyHttpUrl(remove_trailing_path_slash(self.url.unicode_string()))


class StoredBoard(Board):
    id: PositiveInt
    company: StoredCompany
    active: bool
    date_added: datetime

    # ? Override model_post_init to skip stripping url since they should be stripped already?
