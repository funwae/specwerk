from __future__ import annotations

import importlib
from typing import Any, Dict

from .base import Tool, ToolCallResult


class InternalTool(Tool):
    def __init__(self, name: str, function_path: str):
        self.name = name
        self.function_path = function_path
        module_name, func_name = function_path.rsplit(".", 1)
        module = importlib.import_module(module_name)
        self._func = getattr(module, func_name)

    def call(self, params: Dict[str, Any]) -> ToolCallResult:
        try:
            output = self._func(params)
            if not isinstance(output, dict):
                output = {"result": output}
            return ToolCallResult(success=True, output=output)
        except Exception as e:
            return ToolCallResult(success=False, output={}, error=str(e))

