from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.client import Imagesv2Client
from utils.run import build_body, run_generation


class TextToImageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = Imagesv2Client(api_key=self.runtime.credentials["api_key"])
        try:
            body = build_body(tool_parameters)
        except ValueError as e:
            yield self.create_text_message(str(e))
            return
        yield from run_generation(self, client, body)
