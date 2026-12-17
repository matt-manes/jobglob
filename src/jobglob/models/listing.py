from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, PositiveInt

from jobglob.models.company import StoredCompany


class Listing(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        url_preserve_empty_path=True,
        validate_assignment=True,
    )
    position: str | None = None
    location: str | None = None
    url: AnyHttpUrl | None = None
    alive: bool = True
    company: StoredCompany

    def prune_strings(self) -> None:
        """
        Remove trailing whitespace and normalize spacing between words in string fields.
        """
        if self.position:
            self.position = " ".join(self.position.strip().split())
        if self.location:
            self.location = " ".join(self.location.strip().split())


class StoredListing(Listing):
    id: PositiveInt
    date_added: datetime = datetime.now()
    date_removed: datetime | None = None


class Application(BaseModel):
    listing: StoredListing
    id: PositiveInt
    date_added: datetime = datetime.now()


class Rejection(BaseModel):
    application: Application
    id: PositiveInt
    date_added: datetime = datetime.now()
