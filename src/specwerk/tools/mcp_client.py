from __future__ import annotations

from typing import Any, Dict

from .base import Tool, ToolCallResult


class McpTool(Tool):
    """
    MVP stub. In real implementation this would speak MCP.
    For now, it can just raise NotImplementedError or call a local stub.
    """

    def __init__(self, name: str, server: str):
        self.name = name
        self.server = server

    def call(self, params: Dict[str, Any]) -> ToolCallResult:
        raise NotImplementedError("MCP tool calling not implemented in MVP")

