# Tool Forge

Tool Forge is the **build-time** system that lets SpecWerk use AI to help generate deterministic tools.

---

## 1. Goals

- Accelerate creation of deterministic tools (MCP servers or internal adapters).
- Keep **human review** and **tests** in the loop.
- Never allow live self-modification of production tools.

---

## 2. Tool Forge Workflow

1. **Author a Tool Spec**
2. **Generate Scaffold with Tool Forge**
3. **Engineer Completes Implementation**
4. **CI Runs Tests**
5. **Deploy & Register Tool**
6. **Use Tool in Workflow Specs**

---

## 3. Tool Spec

### 3.1 Schema

Tool specs live in `specs/tools/*.yaml`.

Fields:

- `tool.name` – fully qualified name
- `tool.description` – human-friendly description
- `tool.language` – `"python"` (MVP)
- `tool.host` – `"docker"`, `"windows-rpa"`, etc.
- `tool.transport` – `"http"`, `"grpc"`, etc. (MVP: `"http"`)
- `tool.input_schema` – JSON Schema
- `tool.output_schema` – JSON Schema
- `tool.security` – auth mechanism and secrets

See example in [`03-spec-language.md`](./03-spec-language.md).

---

## 4. CLI

### 4.1 Generate Tool

```bash
specwerk forge tool specs/tools/erp.fetch_invoices.yaml
```

This will:

* Validate the tool spec.
* Call an LLM with:
  * Tool description
  * Input/output schema
  * Security constraints
* Generate a new directory:

  ```text
  examples/invoice_recon/tool_erp_mcp_server/
    pyproject.toml
    erp_mcp_server/
      __init__.py
      main.py
      handlers.py
      schemas.py
      config.py
    tests/
      test_handlers.py
  ```

Tool Forge uses a **prompt template** to produce:

* `handlers.py` – function stubs with type hints.
* `schemas.py` – Pydantic models mirroring input/output schemas.
* `test_handlers.py` – baseline unit tests to verify schema adherence.

### 4.2 Update Tool

To regenerate only tests or boilerplate:

```bash
specwerk forge tool specs/tools/erp.fetch_invoices.yaml --update-tests
```

Tool Forge will:

* Recreate tests for new schema.
* Preserve manual code sections marked with `# SPECWERK: manual region`.

---

## 5. LLM Usage

Tool Forge uses a **single, bounded call** per generation task:

* Prompt includes:
  * Tool name and description
  * Input/output schemas (as JSON)
  * Security notes
  * Expected file layout
  * Existing manual regions (if updating)

Constraints:

* Maximum token budget per generation.
* Strict output format checking.

If output fails validation:

* Process aborts with an error message.
* No files are overwritten.

---

## 6. Integration With CI/CD

Recommended pipeline:

1. Developer runs `specwerk forge tool ...`.
2. Developer fills in implementation details, runs `pytest`.
3. Developer pushes code to repo.
4. CI pipeline:
   * Runs static analysis (mypy, flake8).
   * Runs tests.
   * Builds container image.
5. Deployment pipeline:
   * Deploys container to cluster.
   * Updates MCP server registry / config.

In production:

* Workflow specs reference **versioned** tool endpoints (through your MCP registry).
* You can map tool names to concrete MCP server URLs via configuration.

---

## 7. Safety & Governance

Tool Forge enforces:

* No direct deployment:
  It never pushes images or modifies environments.

* No dynamic execution of generated code:
  Code is written to disk; human decides when to run tests and deploy.

* Clear boundaries:
  Build-time AI assistance vs runtime deterministic tools.

For more on security, see [`07-security-and-governance.md`](./07-security-and-governance.md).

