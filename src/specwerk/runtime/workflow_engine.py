from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from importlib import import_module
from typing import Any, Dict

from jinja2 import Environment, BaseLoader

from ..config import WorkflowSpec, WorkflowStep, ToolConfig
from ..runtime.logging import RunLog, StepLog
from ..runtime.agent import AgentClient
from ..tools.internal_tool import InternalTool
from ..tools.mcp_client import McpTool
from ..tools.base import ToolCallResult


@dataclass
class WorkflowResult:
    run_id: str
    workflow_id: str
    status: str
    last_step_output: Dict[str, Any]

    def summary(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "workflow_id": self.workflow_id,
            "status": self.status,
            "last_step_output": self.last_step_output,
        }


class WorkflowEngine:
    def __init__(self):
        self.jinja_env = Environment(loader=BaseLoader())
        # Add to_json filter
        self.jinja_env.filters["to_json"] = lambda v: json.dumps(v, ensure_ascii=False, indent=2)

    def _build_tool(self, cfg: ToolConfig):
        if cfg.type == "internal":
            if not cfg.function:
                raise ValueError(f"Internal tool {cfg.name} missing function path")
            return InternalTool(cfg.name, cfg.function)
        elif cfg.type == "mcp":
            if not cfg.server:
                raise ValueError(f"MCP tool {cfg.name} missing server")
            return McpTool(cfg.name, cfg.server)
        else:
            raise ValueError(f"Unknown tool type: {cfg.type}")

    def run_workflow(self, spec: WorkflowSpec, parameters: Dict[str, Any]) -> WorkflowResult:
        workflow_id = spec.workflow.name
        run_log = RunLog(workflow_id, spec.logging, parameters)

        tools_by_name = {t.name: self._build_tool(t) for t in spec.tools}
        agent_client = AgentClient(spec.agent)

        # For referencing previous outputs
        step_outputs: Dict[str, Dict[str, Any]] = {}

        last_output: Dict[str, Any] = {}

        for step in spec.workflow.steps:
            started = datetime.utcnow().isoformat()
            step_input = {
                "parameters": parameters,
                "steps": {sid: {"output": out} for sid, out in step_outputs.items()},
            }

            error = None
            output: Dict[str, Any] = {}

            try:
                if step.type == "tool":
                    output = self._exec_tool_step(step, spec, tools_by_name, step_input)
                elif step.type == "code":
                    output = self._exec_code_step(step, step_input)
                elif step.type == "agent":
                    output = self._exec_agent_step(step, spec, agent_client, step_input)
                else:
                    raise ValueError(f"Unknown step type: {step.type}")
            except Exception as e:
                error = str(e)

            finished = datetime.utcnow().isoformat()

            step_log = StepLog(
                step_id=step.id,
                step_type=step.type,
                started_at=started,
                finished_at=finished,
                input=step_input,
                output=output if not error else {},
                error=error,
                agent_prompt=step.prompt_template if step.type == "agent" else None,
                agent_response=output.get("text") if step.type == "agent" and not error else None,
            )
            run_log.add_step(step_log)

            if error:
                from ..config import get_spec_version
                run_log.write(get_spec_version())
                return WorkflowResult(
                    run_id=run_log.run_id,
                    workflow_id=workflow_id,
                    status="error",
                    last_step_output={"error": error},
                )

            step_outputs[step.id] = output
            last_output = output

        from ..config import get_spec_version
        run_log.write(get_spec_version())
        return WorkflowResult(
            run_id=run_log.run_id,
            workflow_id=workflow_id,
            status="success",
            last_step_output=last_output,
        )

    def _exec_tool_step(
        self,
        step: WorkflowStep,
        spec: WorkflowSpec,
        tools_by_name: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        if not step.tool:
            raise ValueError(f"Step {step.id} of type tool is missing 'tool' field")
        tool = tools_by_name.get(step.tool)
        if not tool:
            raise ValueError(f"Tool not configured: {step.tool}")
        # Render params with Jinja
        rendered_params = {}
        # Build context for Jinja rendering
        jinja_context = {
            "parameters": context["parameters"],
            "workflow": {"parameters": context["parameters"]},
            "steps": context["steps"],
        }
        for k, v in step.params.items():
            if isinstance(v, str) and "{{" in v:
                template = self.jinja_env.from_string(v)
                rendered_params[k] = template.render(**jinja_context)
            else:
                rendered_params[k] = v
        result: ToolCallResult = tool.call(rendered_params)
        if not result.success:
            raise RuntimeError(result.error or f"Tool {step.tool} failed")
        # Special case: body_from
        if step.body_from:
            # assume we want to add 'body' param from referenced step output
            # but for MVP, we simply pass result.output as is
            pass
        return result.output

    def _exec_code_step(self, step: WorkflowStep, context: Dict[str, Any]) -> Dict[str, Any]:
        if not step.function:
            raise ValueError(f"Step {step.id} of type code is missing 'function' field")
        module_name, func_name = step.function.rsplit(".", 1)
        module = import_module(module_name)
        func = getattr(module, func_name)
        result = func(context)
        if not isinstance(result, dict):
            raise ValueError(f"Code step {step.id} must return dict, got {type(result)}")
        return result

    def _exec_agent_step(
        self,
        step: WorkflowStep,
        spec: WorkflowSpec,
        agent_client: AgentClient,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        if not step.prompt_template:
            raise ValueError(f"Agent step {step.id} missing prompt_template")
        # Build context for Jinja rendering
        jinja_context = {
            "parameters": context["parameters"],
            "workflow": {"parameters": context["parameters"]},
            "steps": context["steps"],
        }
        template = self.jinja_env.from_string(step.prompt_template)
        prompt = template.render(**jinja_context)
        text = agent_client.complete(prompt)
        return {"text": text}

