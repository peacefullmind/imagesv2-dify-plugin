import mimetypes
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.client import Imagesv2Client, Imagesv2Error
from utils.run import build_body, run_generation

MAX_IMAGES = 9


class EditImageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = Imagesv2Client(api_key=self.runtime.credentials["api_key"])
        files = tool_parameters.get("images") or []
        if not isinstance(files, list):
            files = [files]
        if not files:
            yield self.create_text_message("Please provide at least one input image.")
            return

        payload = []
        for i, f in enumerate(files[:MAX_IMAGES]):
            mime = getattr(f, "mime_type", None) or mimetypes.guess_type(getattr(f, "filename", "") or "")[0] or "image/png"
            name = getattr(f, "filename", None) or f"image-{i + 1}{mimetypes.guess_extension(mime) or '.png'}"
            payload.append((name, f.blob, mime))

        try:
            urls = client.upload(payload)
            body = build_body(tool_parameters, image_urls=urls)
        except (Imagesv2Error, ValueError) as e:
            yield self.create_text_message(f"imagesv2 error: {e}")
            return
        yield from run_generation(self, client, body)
