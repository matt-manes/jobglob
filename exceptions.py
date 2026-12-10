class JobGlobException(Exception):
    """Base job glob exception type."""


class CouldNotFindTagException(JobGlobException):
    def __init__(self, expected_tag: str) -> None:
        super().__init__(f"Could not find tag: `{expected_tag}`.")


class MissingTokenException(JobGlobException):
    def __init__(self, board_id: int, purpose: str | None = None) -> None:
        message: str = f"No token found for board id {board_id}" + (
            "." if not purpose else f" and purpose '{purpose}'."
        )
        super().__init__(message)


class NoSuchListingException(JobGlobException):
    def __init__(self, criteria: str) -> None:
        super().__init__(f"No such listing for `{criteria}`.")


class ParseExceptions(JobGlobException):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)
