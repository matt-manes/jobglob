from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, PositiveInt


class Company(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, url_preserve_empty_path=True)
    name: str
    website: AnyHttpUrl | None = None


class StoredCompany(Company):
    id: PositiveInt
    date_added: datetime
