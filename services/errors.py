from __future__ import annotations


class FlightLookupError(RuntimeError):
    """Base error for flight metadata lookups."""


class ProviderConfigError(FlightLookupError):
    """Raised when a provider is missing required configuration."""


class ProviderRequestError(FlightLookupError):
    """Raised when an upstream provider request fails."""

    def __init__(self, provider: str, message: str, status_code: int | None = None):
        super().__init__(message)
        self.provider = provider
        self.status_code = status_code


class FlightNotFoundError(ProviderRequestError):
    """Raised when a provider returns no matching flight."""
