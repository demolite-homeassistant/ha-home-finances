"""Domain errors for Home Finances."""

from __future__ import annotations

ERROR_INVALID = "invalid"
ERROR_NOT_FOUND = "not_found"
ERROR_FORBIDDEN = "forbidden"


class HomeFinancesError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ValidationError(HomeFinancesError):
    def __init__(self, message: str) -> None:
        super().__init__(ERROR_INVALID, message)


class NotFoundError(HomeFinancesError):
    def __init__(self, message: str) -> None:
        super().__init__(ERROR_NOT_FOUND, message)


class ForbiddenError(HomeFinancesError):
    def __init__(self, message: str) -> None:
        super().__init__(ERROR_FORBIDDEN, message)
