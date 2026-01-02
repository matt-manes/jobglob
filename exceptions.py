class JobGlobException(Exception):
    """Base job glob exception type."""


class MissingTokenException(JobGlobException):
    def __init__(self, board_id: int, purpose: str | None = None):
        message: str = f"No token found for board id {board_id}" + (
            "." if not purpose else f" and purpose '{purpose}'."
        )
        super().__init__(message)
