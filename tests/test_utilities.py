import pytest

from jobglob.utilities.text import (
    name_to_stem,
    normalize_name,
    remove_trailing_path_slash,
    stem_to_name,
)


@pytest.mark.parametrize(
    ["url", "expected"],
    [
        ("https://somesite.com", "https://somesite.com"),
        ("https://somesite.com/", "https://somesite.com"),
        ("https://somesite.com/a/page", "https://somesite.com/a/page"),
        ("https://somesite.com/a/page/", "https://somesite.com/a/page"),
        (
            "https://somesite.com/a/page/?key=value",
            "https://somesite.com/a/page?key=value",
        ),
        (
            "https://somesite.com/a/page?key=value",
            "https://somesite.com/a/page?key=value",
        ),
    ],
)
def test_remove_trailing_path_slash(url: str, expected: str) -> None:
    assert remove_trailing_path_slash(url) == expected


def test_name_to_stem() -> None:
    assert name_to_stem("Some Company Name") == "some_company_name"


def test_stem_to_name() -> None:
    assert stem_to_name("some_company_name") == "Some Company Name"


def test_normalize_name() -> None:
    assert normalize_name("  sOme    CompANY nAmE") == "Some Company Name"
