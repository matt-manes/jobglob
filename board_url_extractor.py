import abc
import importlib
import importlib.machinery
import re
from pathlib import Path
from types import ModuleType

import yarl
from typing_extensions import override

from board_detector import BoardDetector
from board_meta import BoardMeta


class BoardUrlExtractor(abc.ABC):
    @abc.abstractmethod
    def _extract(self, url: str) -> str | None:
        """
        Extract the job board url from the given url.

        Implementors should (generally) override this and not `extract`.
        `extract` wraps this method and ensures the url is returned with the "https://" scheme.

        Parameters
        ----------
        url : str
            A url containing data related to the actual job board url (e.g. url for a specific listing).

        Returns
        -------
        str | None
            The job board url or `None` if the url can't be extracted.
        """

    def extract(self, url: str) -> str | None:
        """
        Extract the job board url from the given url if able.

        Parameters
        ----------
        url : str
            A url containing data related to the actual job board url (e.g. url for a specific listing).

        Returns
        -------
        str | None
            The job board url or `None` if the url can't be extracted.
        """
        extracted: str | None = self._extract(url)
        return (
            str(yarl.URL(extracted).with_scheme("https").with_fragment(None))
            if extracted
            else extracted
        )


class RegexBoardUrlExtractor(BoardUrlExtractor, abc.ABC):
    @property
    def _ats_name(self) -> str:
        """
        The ats name used as a _ats_name in `BoardMeta.url_regexes`.

        Returns
        -------
        str
            The corresponding regex pattern.
        """
        return self.__class__.__name__.lower().removesuffix("urlextractor")

    @property
    def _path_to_append(self) -> str | None:
        """
        Append this path to the extracted url.
        If this isn't overridden, then nothing is appended.

        Returns
        -------
        str|None
            The path, if any, to append to the extracted url.
        """
        return None

    @override
    def _extract(self, url: str) -> str | None:
        board_meta: BoardMeta = BoardMeta.load()
        if self._ats_name not in board_meta.url_regexes:
            raise ValueError(
                f"ATS '{self._ats_name}' has a regex url extractor class, but no regex pattern found in `BoardMeta.url_regexes`."
            )
        matches: list[str] = re.findall(board_meta.url_regexes[self._ats_name], url)
        extracted: str | None = matches[0] if matches else None
        if extracted and self._path_to_append:
            return str(yarl.URL(extracted) / self._path_to_append)
        return extracted


class RegexBoardDefaultAppendedPathUrlExtractor(RegexBoardUrlExtractor):
    @property
    @override
    def _path_to_append(self) -> str | None:
        return "jobs"


class AshbyUrlExtractor(RegexBoardUrlExtractor): ...


class UltiProUrlExtractor(RegexBoardUrlExtractor): ...


class IcimsUrlExtractor(RegexBoardUrlExtractor):
    @property
    @override
    def _path_to_append(self) -> str | None:
        return "jobs/search"


class TaleoUrlExtractor(BoardUrlExtractor):
    @override
    def _extract(self, url: str) -> str | None:
        if "taleo.net" not in url:
            return None
        matched_url: yarl.URL = yarl.URL(url)
        matched_url = matched_url.with_query(
            {"org": matched_url.query["org"]} if "org" in matched_url.query else {}
        )
        return str(matched_url)


class MyWorkDayUrlExtractor(RegexBoardUrlExtractor):
    @override
    def _extract(self, url: str) -> str | None:
        url = str(yarl.URL(url).with_query({}))
        return super()._extract(url)


class WorkForceNowUrlExtractor(BoardUrlExtractor):
    # TODO Possibly convert to regex so it could match out of larger text?
    # Would have to figure out how to handle 'cid' not being guaranteed to be the first query param
    @override
    def _extract(self, url: str) -> str | None:
        base_url: str = (
            "https://workforcenow.adp.com/mascsr/default/mdf/recruitment/recruitment.html"
        )
        if base_url not in url:
            return None
        matched_url: yarl.URL = yarl.URL(url)
        if "cid" not in matched_url.query or not matched_url.query["cid"]:
            return None
        return str(matched_url.with_query({"cid": matched_url.query["cid"]}))


class SmartRecruiterUrlExtractor(RegexBoardUrlExtractor): ...


class GreenhouseUrlExtractor(RegexBoardUrlExtractor):
    @override
    def _extract(self, url: str) -> str | None:
        extracted: str | None = super()._extract(url)
        if not extracted or "/js" not in extracted:
            return extracted
        # sometimes the url will have a /js part to the path
        url_: yarl.URL = yarl.URL(extracted)
        return str(
            url_.with_path(
                "/".join(path for path in url_.parts if path not in {"js", "/"})
            ).with_query(url_.query)
        )


class PaylocityUrlExtractor(RegexBoardUrlExtractor): ...


class LeverUrlExtractor(RegexBoardUrlExtractor): ...


class BambooUrlExtractor(RegexBoardUrlExtractor): ...


class WorkableUrlExtractor(RegexBoardUrlExtractor): ...


class EasyApplyUrlExtractor(RegexBoardUrlExtractor): ...


class JobviteUrlExtractor(RegexBoardUrlExtractor): ...


class ApplyToJobUrlExtractor(RegexBoardUrlExtractor): ...


class RecruiteeUrlExtractor(RegexBoardUrlExtractor): ...


class BreezyUrlExtractor(RegexBoardUrlExtractor): ...


class TeamTailorUrlExtractor(RegexBoardDefaultAppendedPathUrlExtractor): ...


class PaycomUrlExtractor(RegexBoardUrlExtractor): ...


class DoverUrlExtractor(RegexBoardUrlExtractor): ...


class RipplingUrlExtractor(RegexBoardDefaultAppendedPathUrlExtractor): ...


class ApplicantPoolUrlExtractor(RegexBoardDefaultAppendedPathUrlExtractor): ...


class HibobUrlExtractor(RegexBoardDefaultAppendedPathUrlExtractor): ...


class GemUrlExtractor(RegexBoardUrlExtractor): ...


class KulaUrlExtractor(RegexBoardUrlExtractor): ...


class UrlExtractorFactory:
    @staticmethod
    def _get_extractor_mapping() -> dict[str, type[BoardUrlExtractor]]:
        """
        Builds a map between ats names and `UrlExtractor` subclasses.

        Returns
        -------
        dict[str, type[BoardUrlExtractor]]
            _description_
        """
        path: Path = Path(__file__)
        module: ModuleType = importlib.machinery.SourceFileLoader(
            path.stem, str(path)
        ).load_module()
        boards: list[str] = BoardMeta.load().boards
        mapping: dict[str, type[BoardUrlExtractor]] = {}
        for obj_name in dir(module):
            name: str = obj_name.lower()
            for board in boards:
                if board in name:
                    mapping[board] = getattr(module, obj_name)
                    break
        return mapping

    @classmethod
    def get_extractor(cls, ats: str) -> BoardUrlExtractor | None:
        extractors: dict[str, type[BoardUrlExtractor]] = cls._get_extractor_mapping()
        return extractors[ats]() if ats in extractors else None


def extract_board_url(url: str) -> str | None:
    ats: str | None = BoardDetector().get_board_type_from_text(url)
    # TODO get rid of this
    # the problem is the board detector (using board_meta.url_chunks) distinguishes "greenhouse" from "greenhouse_embed"
    # but board_meta.boards only has "greenhouse" as a board, so UrlExtractorFactor.get_extractor
    # (using board_meta.boards) returns None.
    # quick scan looks like "greenhouse_embed" is only used explicitly in helpers.py and jobglob.py
    # where it's checked for and converted to "greenhouse" like below.
    # Removing it might have side effects on BoardScraper.board_stubs where board_meta.url_chunks is used.
    ats = "greenhouse" if ats == "greenhouse_embed" else ats
    if not ats:
        return None
    extractor: BoardUrlExtractor | None = UrlExtractorFactory.get_extractor(ats)
    if not extractor:
        return None
    return extractor.extract(url)
