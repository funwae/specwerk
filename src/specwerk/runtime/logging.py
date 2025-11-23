from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from ..config import LoggingConfig


@dataclass
class StepLog:
    step_id: str
    step_type: str
    started_at: str
    finished_at: str
    input: Dict[str, Any]
    output: Dict[str, Any]
    error: Optional[str] = None
    agent_prompt: Optional[str] = None
    agent_response: Optional[str] = None


@dataclass
class RunHeader:
    run_id: str
    workflow_id: str
    spec_version: str
    started_at: str
    parameters: Dict[str, Any]


class RunLog:
    def __init__(self, workflow_id: str, logging_cfg: LoggingConfig, parameters: Dict[str, Any]):
        self.run_id = str(uuid4())
        self.workflow_id = workflow_id
        self.logging_cfg = logging_cfg
        self.parameters = parameters
        self.steps: List[StepLog] = []
        self.started_at = datetime.utcnow().isoformat()
        Path(logging_cfg.run_log_path).mkdir(parents=True, exist_ok=True)
        self.log_path = Path(logging_cfg.run_log_path) / f"{self.run_id}.jsonl"

    def add_step(self, step_log: StepLog) -> None:
        self.steps.append(step_log)

    def _redact(self, obj: Any) -> Any:
        # Simple key-based redaction
        if isinstance(obj, dict):
            return {
                k: ("REDACTED" if k in self.logging_cfg.redact else self._redact(v))
                for k, v in obj.items()
            }
        if isinstance(obj, list):
            return [self._redact(v) for v in obj]
        return obj

    def write(self, spec_version: str = "unknown") -> None:
        header = RunHeader(
            run_id=self.run_id,
            workflow_id=self.workflow_id,
            spec_version=spec_version,
            started_at=self.started_at,
            parameters=self._redact(self.parameters),
        )
        with self.log_path.open("w", encoding="utf-8") as f:
            f.write(json.dumps(asdict(header)) + "\n")
            for step in self.steps:
                sanitized = asdict(step)
                sanitized["input"] = self._redact(sanitized["input"])
                sanitized["output"] = self._redact(sanitized["output"])
                if not self.logging_cfg.record_agent_prompts:
                    sanitized["agent_prompt"] = "REDACTED"
                if not self.logging_cfg.record_agent_responses:
                    sanitized["agent_response"] = "REDACTED"
                f.write(json.dumps(sanitized) + "\n")

