# Managed Agent Platform Prototype

This repository contains a minimal prototype for a managed agent runtime platform.
It focuses on the core mechanism: a user selects skills, sub-agents, knowledge
bases, and MCP servers for a session, then the platform compiles that selection
into a runtime injection bundle.

The current implementation is intentionally small and dependency-free for local
validation. It validates the catalog, resolves versions, and writes the files a
real runtime would mount into a sandbox. The Docker backend prepares commands by
default and only executes them when `--execute` is passed.

## What Is Included

- Built-in skills under `catalog/skills`
- Built-in sub-agents under `catalog/agents`
- Example knowledge bases under `catalog/knowledge_bases`
- Example MCP servers under `catalog/mcp_servers`
- A `SessionSpec` example under `examples/session.json`
- A Docker smoke-test spec under `examples/mock-session.json`
- A local runner that compiles and injects selected capabilities
- A mock Docker image entrypoint under `mock_agent_runtime`

## Run The Prototype

```bash
python3 -m managed_agent.cli run examples/session.json --out runs/demo-session
```

Inspect the generated runtime bundle:

```bash
find runs/demo-session -maxdepth 4 -type f | sort
```

Run the tests:

```bash
python3 -m unittest discover -s tests
```

Prepare a Docker run command without executing it:

```bash
python3 -m managed_agent.cli run examples/session.json --backend docker --out runs/docker-demo
```

Build the local mock runtime image:

```bash
docker build -f docker/mock-agent.Dockerfile -t managed-agent/mock-claude-sdk:local .
```

Prepare and execute a full mock container session:

```bash
python3 -m managed_agent.cli run examples/mock-session.json --backend docker --execute --out runs/mock-runtime
```

After it runs, inspect the container-written result:

```bash
cat runs/mock-runtime/workspace/session-result.json
```

This writes:

- `runs/docker-demo/.managed-agent/config/runtime_plan.json`
- `runs/docker-demo/.managed-agent/config/AGENT_CONTEXT.md`
- `runs/docker-demo/docker-run.sh`

Execute the generated Docker command only when the base image exists locally or
in a reachable registry:

```bash
python3 -m managed_agent.cli run examples/session.json --backend docker --execute --out runs/docker-demo
```

## Architecture Shape

The important object is `SessionSpec`, not the image.

```text
Catalog          User Selection          Runtime Bundle
-------          --------------          --------------
skills    --->   SessionSpec      --->   injected skills
agents           selected ids            injected agents
KBs              versions                retriever refs
MCPs             permissions             MCP refs
```

The base image should stay thin:

```text
base image = agent SDK + runner + system dependencies
session spec = which capabilities are active this run
runner = resolves, validates, injects, and records the runtime plan
```

For Docker execution, the platform mounts:

- `.managed-agent` to `/opt/managed-agent` as read-only runtime metadata
- `workspace` to `/workspace` as the writable session workspace

The container receives:

- `MANAGED_AGENT_SESSION_ID`
- `MANAGED_AGENT_HOME`
- `MANAGED_AGENT_CONTEXT`
- `MANAGED_AGENT_RUNTIME_PLAN`
