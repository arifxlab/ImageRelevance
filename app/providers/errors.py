class VisionProviderError(Exception):
    """Base exception for vision provider failures."""


class VisionProviderUnavailableError(VisionProviderError):
    """Raised when the vision provider cannot be reached."""


class VisionProviderResponseError(VisionProviderError):
    """Raised when the provider returns an unusable response."""
