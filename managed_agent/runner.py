from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .catalog import Catalog
from .models import RuntimePlan, SessionSpec


class SessionRunner:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog

    def compile(self, spec: SessionSpec) -> RuntimePlan:
        return RuntimePlan(
            session_id=spec.session_id,
            base_image=spec.base_image,
            primary_agent=self.catalog.agents.resolve(spec.primary_agent),
            skills=tuple(self.catalog.skills.resolve(ref) for ref in spec.skills),
            subagents=tuple(self.catalog.agents.resolve(ref) for ref in spec.subagents),
            knowledge_bases=tuple(
                self.catalog.knowledge_bases.resolve(ref) for ref in spec.knowledge_bases
            ),
            mcp_servers=tuple(self.catalog.mcp_servers.resolve(ref) for ref in spec.mcp_servers),
            workspace_persistence=spec.workspace_persistence,
            policy=spec.policy,
        )

    def inject(self, plan: RuntimePlan, out_dir: Path | str) -> Path:
        target = Path(out_dir)
        target.mkdir(parents=True, exist_ok=True)

        injected = target / ".managed-agent"
        skills_dir = injected / "skills"
        agents_dir = injected / "agents"
        config_dir = injected / "config"
        workspace_dir = target / "workspace"

        for directory in (skills_dir, agents_dir, config_dir, workspace_dir):
            directory.mkdir(parents=True, exist_ok=True)

        for skill in plan.skills:
            skill_target = skills_dir / skill.id
            if skill_target.exists():
                shutil.rmtree(skill_target)
            shutil.copytree(skill.path, skill_target)

        for agent in (plan.primary_agent, *plan.subagents):
            agent_target = agents_dir / agent.id
            if agent_target.exists():
                shutil.rmtree(agent_target)
            shutil.copytree(agent.path, agent_target)

        (config_dir / "runtime_plan.json").write_text(
            json.dumps(_runtime_plan_to_json(plan), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (config_dir / "AGENT_CONTEXT.md").write_text(
            render_agent_context(plan),
            encoding="utf-8",
        )
        return target


def load_session_spec(path: Path | str) -> SessionSpec:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return SessionSpec.from_dict(raw)


def render_agent_context(plan: RuntimePlan) -> str:
    lines = [
        f"# Session {plan.session_id}",
        "",
        f"Base image: `{plan.base_image}`",
        f"Primary agent: `{plan.primary_agent.id}@{plan.primary_agent.version}`",
        "",
        "## Active Skills",
        *[
            f"- `{skill.id}@{skill.version}`: {skill.description}"
            for skill in plan.skills
        ],
        "",
        "## Subagents",
        *[
            f"- `{agent.id}@{agent.version}`: {agent.description}"
            for agent in plan.subagents
        ],
        "",
        "## Knowledge Bases",
        *[
            f"- `{kb.id}@{kb.version}` scope={kb.scope} retriever={kb.retriever_url}"
            for kb in plan.knowledge_bases
        ],
        "",
        "## MCP Servers",
        *[
            f"- `{server.id}@{server.version}` transport={server.transport} permissions={', '.join(server.permissions)}"
            for server in plan.mcp_servers
        ],
        "",
        "## Policy",
        f"```json\n{json.dumps(plan.policy, indent=2, ensure_ascii=False)}\n```",
        "",
    ]
    return "\n".join(lines)


def _runtime_plan_to_json(plan: RuntimePlan) -> dict[str, Any]:
    raw = asdict(plan)
    return _stringify_paths(raw)


def _stringify_paths(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {key: _stringify_paths(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_stringify_paths(item) for item in value]
    return value

