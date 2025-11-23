from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

import yaml
from pydantic import BaseModel, Field, ValidationError


class WorkflowParameter(BaseModel):
    name: str
    type: str = "string"
    format: Optional[str] = None
    required: bool = True


class WorkflowStep(BaseModel):
    id: str
    type: Literal["tool", "code", "agent"]
    tool: Optional[str] = None
    function: Optional[str] = None
    agent: Optional[str] = None
    params: Dict[str, Any] = Field(default_factory=dict)
    input_from: Optional[List[str]] = None
    prompt_template: Optional[str] = None
    body_from: Optional[str] = None  # e.g. summarize step id


class WorkflowSection(BaseModel):
    name: str
    description: str
    schedule: Optional[str] = None
    parameters: List[WorkflowParameter] = Field(default_factory=list)
    steps: List[WorkflowStep]


class AgentConfig(BaseModel):
    name: str
    description: Optional[str] = None
    model: Dict[str, Any]
    temperature: float = 0.2
    max_tokens: int = 2048
    max_steps: int = 8
    tool_policy: Optional[Dict[str, Any]] = None


class ToolConfig(BaseModel):
    name: str
    type: Literal["mcp", "internal"]
    server: Optional[str] = None  # MCP URL
    function: Optional[str] = None  # internal python path
    host: Optional[str] = None  # linux-container, windows-rpa, etc.


class LoggingConfig(BaseModel):
    run_log_path: str = "runs"
    redact: List[str] = Field(default_factory=list)
    record_agent_prompts: bool = True
    record_agent_responses: bool = True


class WorkflowSpec(BaseModel):
    workflow: WorkflowSection
    agent: AgentConfig
    tools: List[ToolConfig]
    logging: LoggingConfig


def get_spec_version() -> str:
    """Get spec version from env var or git rev-parse."""
    env_version = os.getenv("SPECWERK_SPEC_VERSION")
    if env_version:
        return env_version

    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        return f"git:{result.stdout.strip()[:7]}"
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return "unknown"


def load_workflow_spec(path: Path) -> WorkflowSpec:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    try:
        return WorkflowSpec.model_validate(data)
    except ValidationError as e:
        raise ValueError(f"Invalid workflow spec {path}: {e}") from e

