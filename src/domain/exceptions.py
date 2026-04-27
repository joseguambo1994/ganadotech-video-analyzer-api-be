class DomainError(Exception):
    """Base exception for domain and application failures."""


class InvalidVideoError(DomainError):
    """Raised when the uploaded file cannot be processed as a video."""


class UnsupportedVideoFormatError(DomainError):
    """Raised when the uploaded file extension is not allowed."""


class VideoProcessingError(DomainError):
    """Raised when video detection fails unexpectedly."""
