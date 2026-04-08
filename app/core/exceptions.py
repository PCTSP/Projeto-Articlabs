class AppError(Exception):
    """Base application error."""


class AuthenticationError(AppError):
    """Raised when authentication fails."""


class ValidationError(AppError):
    """Raised when a business validation fails."""
