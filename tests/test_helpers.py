from core.errors import RateLimitError, ClientError, ApiError, TransportError
from tools._helpers import error_text


def test_rate_limit_message():
    assert "rate limit" in error_text(RateLimitError("slow", status_code=429)).lower()


def test_client_error_includes_status():
    assert "400" in error_text(ClientError("bad", status_code=400))


def test_api_error_generic():
    assert "Meta API error" in error_text(ApiError("boom", status_code=500))


def test_unknown_error():
    assert "Unexpected" in error_text(ValueError("x"))
