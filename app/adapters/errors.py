"""Fail-Closed exception hierarchy for VendorAdapter operations."""


class AdapterError(Exception):
    """Base error raised by VendorAdapter implementations."""

    http_status: int = 503

    def __init__(self, error_code: str, message: str) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message


class AdapterValidationError(AdapterError):
    """Raised when AP entry parameters or decision input are malformed/missing."""

    http_status: int = 400


class InvalidGrantTargetError(AdapterError):
    """Raised on Open Redirect attempts, unknown sites, or invalid/replayed sessions."""

    http_status: int = 403


class AdapterIntegrationError(AdapterError):
    """Raised when vendor integration is unverified, unavailable, or fails."""

    http_status: int = 503
