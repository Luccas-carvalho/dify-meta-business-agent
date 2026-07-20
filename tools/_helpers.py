"""Shared helpers for tool adapters (no dify_plugin imports needed here)."""
from core.errors import MetaAgentError, RateLimitError, ClientError


def error_text(err):
    if isinstance(err, RateLimitError):
        return f"Meta API rate limit (429): {err}"
    if isinstance(err, ClientError):
        return f"Meta API client error ({err.status_code}): {err}"
    if isinstance(err, MetaAgentError):
        return f"Meta API error: {err}"
    return f"Unexpected error: {err}"
