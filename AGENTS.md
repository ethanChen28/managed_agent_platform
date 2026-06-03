# Repository Guidelines

## Project Structure & Module Organization

This repository is a minimal managed-agent runtime prototype.

- `managed_agent/`: platform code for catalog loading, session compilation, local injection, CLI, and Docker command generation.
- `mock_agent_runtime/`: container entrypoint used by the mock Docker image.
- `catalog/`: built-in versioned assets. Skills, agents, knowledge bases, and MCP servers each live under `catalog/<type>/<id>/<version>/`.
- `examples/`: sample `SessionSpec` files, including `session.json` and `mock-session.json`.
- `docker/`: Dockerfiles for runtime smoke tests.
- `tests/`: standard-library `unittest` coverage.
- `runs/`: generated local session output, ignored by git.

## Build, Test, and Development Commands

List registered catalog items:

```bash
python3 -m managed_agent.cli list
```

Compile and inject a local session bundle:

```bash
python3 -m managed_agent.cli run examples/session.json --out runs/demo-session
```

Prepare a Docker command without executing it:

```bash
python3 -m managed_agent.cli run examples/mock-session.json --backend docker --out runs/mock-runtime
```

Build and run the mock container smoke test:

```bash
docker build -f docker/mock-agent.Dockerfile -t managed-agent/mock-claude-sdk:local .
python3 -m managed_agent.cli run examples/mock-session.json --backend docker --execute --out runs/mock-runtime
```

Run tests:

```bash
python3 -m unittest discover -s tests
```

## Coding Style & Naming Conventions

Use Python 3.10+ with 4-space indentation, type hints, dataclasses for structured runtime objects, and `pathlib.Path` for filesystem paths. Keep modules small and explicit. Name tests `test_*.py`, catalog IDs in kebab-case, and Python identifiers in snake_case.

No formatter or linter is configured yet. Keep changes consistent with the existing style and avoid adding dependencies unless they are needed.

## Testing Guidelines

Tests use Python `unittest`. Add focused tests for catalog resolution, session compilation, Docker command generation, and runtime contract behavior. Prefer temp directories for generated files and clean them up after each test.

## Commit & Pull Request Guidelines

This workspace has no usable git history, so no existing commit convention is available. Use concise imperative commit messages, for example `Add mock runtime smoke test`. Pull requests should include a short summary, test results, and any runtime or Docker behavior changes. Link issues when applicable.

## Security & Configuration Tips

Do not commit generated `runs/` output, secrets, tokens, or local credentials. Treat `.managed-agent` as read-only runtime metadata and `workspace/` as the only writable session area. Keep real secrets brokered at runtime, not embedded in `SessionSpec` files or catalog manifests.
