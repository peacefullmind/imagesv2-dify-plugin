from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from utils.client import Imagesv2Client, Imagesv2Error


class Imagesv2Provider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = (credentials.get("api_key") or "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("API key is required.")
        try:
            Imagesv2Client(api_key=api_key).me()
        except Imagesv2Error as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
        except Exception as e:  # network errors etc.
            raise ToolProviderCredentialValidationError(f"Could not reach imagesv2.ai: {e}") from e
