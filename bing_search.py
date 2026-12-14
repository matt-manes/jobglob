import base64
import html
import time
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup, Tag
from seleniumuser.seleniumuser import User

import exceptions


def decode_bing_url(original_url: str) -> str:
    """
    Decode the search result url from Bing.

    Parameters
    ----------
    original_url : str
        The url to decode.

    Returns
    -------
    str
        The decoded urls

    Raises
    ------
    ValueError
        If the `u` parameter is either not present or does not contain the expected Bing prefix.
    """
    clean_url: str = html.unescape(original_url)
    query_params: dict[str, list[str]] = parse_qs(urlparse(clean_url).query)
    encoded_values: list[str] = query_params.get("u", [])

    if not encoded_values:
        raise ValueError("The URL does not contain a 'u' parameter.")

    encoded_value: str = encoded_values[0]
    if not encoded_value.startswith("a1"):
        raise ValueError("The 'u' parameter does not have the expected Bing prefix.")

    payload: str = encoded_value[2:]
    padding: str = "=" * (-len(payload) % 4)
    decoded_bytes: bytes = base64.urlsafe_b64decode(payload + padding)
    return decoded_bytes.decode("utf-8")


def parse_page(soup: BeautifulSoup) -> list[str]:
    results_list: Tag | None = soup.find("ol", attrs={"id": "b_results"})
    if not results_list:
        raise exceptions.CouldNotFindTagException("<ol id='b_results'>")
    results: list[Tag] = results_list.find_all("li")
    urls: list[str] = []
    for result in results:
        h2: Tag | None = result.find("h2")
        if not h2:
            continue
        a: Tag | None = h2.find("a")
        if not a:
            continue
        val: str = str(a.get("href"))
        try:
            urls.append(decode_bing_url(val))
        except ValueError as e:
            print(f"Failed to decode '{val}'.")
            print(e)
    return urls


def search(query: str, user: User | None = None) -> list[str]:
    """
    Search Bing and return the urls of the first page of results.

    Parameters
    ----------
    query : str
        The search query.

    Returns
    -------
    list[str]
        The urls of the first page of results.

    Raises
    ------
    exceptions.CouldNotFindTagException
        If the results section could not be found.
    """
    if not user:
        should_close_user = True
        user = User(True)
    else:
        should_close_user = False
    url: str = f"https://www.bing.com/search?q={query}"
    user.get(url)
    time.sleep(1)
    soup: BeautifulSoup = user.get_soup()
    if should_close_user:
        user.close_browser()
    return parse_page(soup)
