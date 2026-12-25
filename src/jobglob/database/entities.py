from abc import abstractmethod
from datetime import datetime
from typing import TypeVar, override

from pydantic import AnyHttpUrl
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from jobglob.models.board import StoredBoard
from jobglob.models.company import StoredCompany
from jobglob.models.listing import StoredListing

T = TypeVar("T")


class Base(DeclarativeBase):
    """Base class for SQLAlchemy table mappings."""

    @abstractmethod
    def to_model(self: T) -> T: ...


class CompanyRecord(Base):
    __tablename__: str = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    website: Mapped[str | None] = mapped_column(String, nullable=True)

    @override
    def to_model(self) -> StoredCompany:
        return StoredCompany.model_validate(
            {
                "name": self.name,
                "id": self.id,
                "date_added": self.date_added,
                "website": self.website,
            }
        )


class BoardRecord(Base):
    __tablename__: str = "boards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    company: Mapped[CompanyRecord] = relationship()

    @override
    def to_model(self) -> StoredBoard:
        return StoredBoard(
            id=self.id,
            url=AnyHttpUrl(self.url),
            company=self.company.to_model(),
            active=self.active,
            date_added=self.date_added,
        )


class ListingRecord(Base):
    __tablename__: str = "listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    position: Mapped[str | None] = mapped_column(String)
    location: Mapped[str | None] = mapped_column(String)
    alive: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    date_removed: Mapped[datetime | None] = mapped_column(DateTime)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    company: Mapped[CompanyRecord] = relationship()

    @override
    def to_model(self) -> StoredListing:
        return StoredListing(
            id=self.id,
            url=AnyHttpUrl(self.url),
            position=self.position,
            location=self.location,
            alive=self.alive,
            date_added=self.date_added,
            date_removed=self.date_removed,
            company=self.company.to_model(),
        )
