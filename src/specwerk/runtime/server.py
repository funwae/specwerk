from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ..config import load_workflow_spec, WorkflowSpec, get_spec_version
from .workflow_engine import WorkflowEngine


class WorkflowSummary(BaseModel):
    id: str
    description: str


class RunRequest(BaseModel):
    parameters: Dict[str, Any] = {}


class RunResponse(BaseModel):
    run_id: str
    workflow_id: str
    status: str
    last_step_output: Dict[str, Any]


class RunDetail(BaseModel):
    run_id: str
    workflow_id: str
    spec_version: str
    started_at: str
    parameters: Dict[str, Any]
    steps: List[Dict[str, Any]]


def _list_spec_files(spec_dir: Path) -> List[Path]:
    return sorted(spec_dir.glob("*.yaml"))


def _load_run_log(run_id: str, runs_dir: Path) -> Dict[str, Any] | None:
    """Load a run log from JSONL file."""
    log_file = runs_dir / f"{run_id}.jsonl"
    if not log_file.exists():
        return None

    steps = []
    header = None
    with log_file.open("r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            if "run_id" in data and "workflow_id" in data:
                header = data
            else:
                steps.append(data)

    if not header:
        return None

    return {
        "run_id": header["run_id"],
        "workflow_id": header["workflow_id"],
        "spec_version": header.get("spec_version", "unknown"),
        "started_at": header["started_at"],
        "parameters": header["parameters"],
        "steps": steps,
    }


def create_app(spec_dir: Path | None = None) -> FastAPI:
    spec_dir = spec_dir or Path("specs")
    engine = WorkflowEngine()

    app = FastAPI(title="SpecWerk API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # tighten later
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/workflows", response_model=List[WorkflowSummary])
    def list_workflows():
        workflows: List[WorkflowSummary] = []
        for path in _list_spec_files(spec_dir):
            try:
                spec = load_workflow_spec(path)
                workflows.append(
                    WorkflowSummary(
                        id=spec.workflow.name,
                        description=spec.workflow.description,
                    )
                )
            except Exception:
                continue
        return workflows

    @app.get("/api/workflows/{workflow_id}", response_model=WorkflowSpec)
    def get_workflow(workflow_id: str):
        for path in _list_spec_files(spec_dir):
            try:
                spec = load_workflow_spec(path)
                if spec.workflow.name == workflow_id:
                    return spec
            except Exception:
                continue
        raise HTTPException(status_code=404, detail="Workflow not found")

    @app.post("/api/workflows/{workflow_id}/run", response_model=RunResponse)
    def run_workflow(workflow_id: str, req: RunRequest):
        for path in _list_spec_files(spec_dir):
            try:
                spec = load_workflow_spec(path)
                if spec.workflow.name == workflow_id:
                    result = engine.run_workflow(spec, req.parameters)
                    return RunResponse(
                        run_id=result.run_id,
                        workflow_id=result.workflow_id,
                        status=result.status,
                        last_step_output=result.last_step_output,
                    )
            except Exception:
                continue
        raise HTTPException(status_code=404, detail="Workflow not found")

    @app.get("/api/runs/{run_id}", response_model=RunDetail)
    def get_run(run_id: str):
        # Try to find runs in common locations
        runs_dirs = [
            Path("runs"),
            Path("runs/invoice-recon"),
        ]
        for runs_dir in runs_dirs:
            if runs_dir.exists():
                run_data = _load_run_log(run_id, runs_dir)
                if run_data:
                    return RunDetail(**run_data)
        raise HTTPException(status_code=404, detail="Run not found")

    @app.get("/api/runs")
    def list_runs(workflow_id: str | None = None, limit: int = 20):
        """List recent runs (MVP stub - returns empty list)."""
        # In a real implementation, this would scan runs/ directories
        # and return recent runs, optionally filtered by workflow_id
        return {"runs": []}

    return app

