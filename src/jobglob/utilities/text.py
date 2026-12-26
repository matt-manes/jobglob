from yarl import URL


def remove_trailing_path_slash(url: str) -> str:
    _url_: URL = URL(url)
    if _url_.path and _url_.path.endswith("/"):
        _url_ = _url_.with_path(
            _url_.path.removesuffix("/"), keep_query=True, keep_fragment=True
        )
    return str(_url_)


def name_to_stem(name: str) -> str:
    return name.lower().replace(" ", "_")


def stem_to_name(stem: str) -> str:
    return " ".join(word.capitalize() for word in stem.split("_"))


def normalize_name(name: str) -> str:
    return " ".join(word.capitalize() for word in name.split(" ") if word)
