import pytest

from app.providers.errors import (
    VisionProviderError,
    VisionProviderResponseError,
    VisionProviderUnavailableError,
)


def test_unavailable_error_is_provider_error():
    error = VisionProviderUnavailableError("provider unavailable")

    assert isinstance(error, VisionProviderError)


def test_response_error_is_provider_error():
    error = VisionProviderResponseError("invalid provider response")

    assert isinstance(error, VisionProviderError)


def test_provider_error_can_be_caught():
    with pytest.raises(VisionProviderError):
        raise VisionProviderUnavailableError("provider unavailable")
