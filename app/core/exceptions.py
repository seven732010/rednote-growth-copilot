class AppError(Exception):
    """Base application error with an optional public-facing message."""


class ConfigurationError(AppError):
    """Raised when required runtime configuration is missing or invalid."""


class ExternalServiceError(AppError):
    """Raised when an upstream dependency returns an invalid response."""


class ResourceNotFoundError(AppError):
    """Raised when an expected local resource is not available."""
