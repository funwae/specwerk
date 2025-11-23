import json
from pathlib import Path
from typing import Optional

import typer

from .config import load_workflow_spec
from .runtime.workflow_engine import WorkflowEngine
from .runtime.server import create_app

app = typer.Typer(help="SpecWerk CLI")


@app.command()
def run(
    spec_path: str = typer.Argument(..., help="Path to workflow spec YAML"),
    params: Optional[str] = typer.Option(
        None,
        "--params",
        "-p",
        help='JSON string with workflow parameters, e.g. \'{"date":"2025-11-21"}\'',
    ),
):
    """Run a workflow once from the CLI."""
    params_dict = json.loads(params) if params else {}
    spec_file = Path(spec_path)
    if not spec_file.exists():
        typer.echo(f"Spec file not found: {spec_file}")
        raise typer.Exit(code=1)

    spec = load_workflow_spec(spec_file)
    engine = WorkflowEngine()
    result = engine.run_workflow(spec, params_dict)
    typer.echo(json.dumps(result.summary(), indent=2))


@app.command()
def validate(spec_path: str):
    """Validate a workflow spec."""
    try:
        load_workflow_spec(Path(spec_path))
        typer.echo("Spec is valid ✅")
    except Exception as e:
        typer.echo(f"Spec validation failed: {e}")
        raise typer.Exit(code=1)


@app.command()
def server(
    host: str = "0.0.0.0",
    port: int = 8000,
    reload: bool = False,
):
    """Start SpecWerk HTTP API server."""
    import uvicorn

    fastapi_app = create_app()
    uvicorn.run(fastapi_app, host=host, port=port, reload=reload)


@app.command()
def forge(
    tool_path: str = typer.Argument(..., help="Path to tool spec YAML"),
):
    """Generate tool scaffold from tool spec (not implemented yet)."""
    typer.echo("Tool Forge is not yet implemented.")
    typer.echo(f"Would process tool spec: {tool_path}")
    typer.echo("This feature is coming soon!")


if __name__ == "__main__":
    app()

