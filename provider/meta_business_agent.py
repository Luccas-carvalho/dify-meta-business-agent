from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from core import resources_from_credentials
from core.errors import ClientError, MetaAgentError


class MetaBusinessAgentProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        for key in ("access_token", "phone_number_id"):
            if not credentials.get(key):
                raise ToolProviderCredentialValidationError(f"Missing required credential: {key}")
        try:
            resources_from_credentials(credentials).check_eligibility()
        except ClientError as exc:
            # 401/403 => bad token. Other 4xx (e.g. number not eligible) still proves the
            # credentials authenticate, so accept them.
            if exc.status_code in (401, 403):
                raise ToolProviderCredentialValidationError(
                    f"Invalid Meta credentials: {exc}"
                ) from exc
        except MetaAgentError as exc:
            raise ToolProviderCredentialValidationError(
                f"Could not reach the Meta API: {exc}"
            ) from exc
