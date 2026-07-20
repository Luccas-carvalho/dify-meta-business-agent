from .client import MetaBusinessAgentClient, DEFAULT_API_VERSION, DEFAULT_BASE_URL
from .resources import Resources


def resources_from_credentials(credentials):
    """Build a Resources bound to a client from a Dify credentials dict."""
    client = MetaBusinessAgentClient(
        access_token=credentials["access_token"],
        phone_number_id=credentials["phone_number_id"],
        api_version=credentials.get("api_version") or DEFAULT_API_VERSION,
        base_url=credentials.get("base_url") or DEFAULT_BASE_URL,
    )
    return Resources(client)
