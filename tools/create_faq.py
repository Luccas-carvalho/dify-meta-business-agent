from typing import Any, Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from core import resources_from_credentials
from core.errors import MetaAgentError
from tools._helpers import error_text


class CreateFaqTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        resources = resources_from_credentials(self.runtime.credentials)
        try:
            question = tool_parameters["question"]
            answer = tool_parameters["answer"]
            result = resources.create_faq(question, answer)
        except MetaAgentError as exc:
            yield self.create_text_message(error_text(exc))
            return
        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
