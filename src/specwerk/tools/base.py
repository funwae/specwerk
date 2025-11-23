from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Protocol


@dataclass
class ToolCallResult:
    success: bool
    output: Dict[str, Any]
    error: str | None = None


class Tool(Protocol):
    name: str

    def call(self, params: Dict[str, Any]) -> ToolCallResult:
        ...

