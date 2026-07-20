"""Exception hierarchy mirroring ezchat BizAiException family."""


class MetaAgentError(Exception):
    """Base for every error raised by the Meta Business Agent client."""


class TransportError(MetaAgentError):
    """Network/connection/timeout failure (no HTTP response)."""


class InvalidResponseError(MetaAgentError):
    """2xx response whose body is not valid JSON."""


class ApiError(MetaAgentError):
    """HTTP status >= 400."""

    def __init__(self, message, status_code=None, method=None, url=None, body=None):
        super().__init__(message)
        self.status_code = status_code
        self.method = method
        self.url = url
        self.body = body


class ClientError(ApiError):
    """HTTP 400-499."""


class RateLimitError(ClientError):
    """HTTP 429."""
