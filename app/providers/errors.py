class VisionProviderError(Exception):
    """Base exception for vision provider failures."""


class VisionProviderUnavailableError(VisionProviderError):
    """Raised when the vision provider cannot be reached."""


class VisionProviderResponseError(VisionProviderError):
    """Raised when the provider returns an unusable response."""


class EmbeddingProviderError(Exception):
    """Base exception for embedding provider failures."""


class EmbeddingProviderUnavailableError(EmbeddingProviderError):
    """Raised when the embedding provider cannot be reached."""


class EmbeddingProviderResponseError(EmbeddingProviderError):
    """Raised when the provider returns an unusable response."""
