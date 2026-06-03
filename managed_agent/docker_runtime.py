from __future__ import annotations

import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .models import RuntimePlan


@dataclass(frozen=True)
class DockerRunBundle:
    session_dir: Path
    command: tuple[str, ...]
    command_text: str
    command_script: Path


class DockerRuntime:
    def prepare(self, plan: RuntimePlan, session_dir: Path | str) -> DockerRunBundle:
        root = Path(session_dir)
        managed_agent_dir = (root / ".managed-agent").resolve()
        workspace_dir = (root / "workspace").resolve()
        command = build_docker_run_command(plan, managed_agent_dir, workspace_dir)
        command_text = shlex.join(command)
        script = root / "docker-run.sh"
        script.write_text(f"#!/usr/bin/env sh\nset -eu\n{command_text}\n", encoding="utf-8")
        script.chmod(0o755)
        return DockerRunBundle(
            session_dir=root,
            command=command,
            command_text=command_text,
            command_script=script,
        )

    def execute(self, bundle: DockerRunBundle) -> int:
        completed = subprocess.run(bundle.command, check=False)
        return completed.returncode


def build_docker_run_command(
    plan: RuntimePlan,
    managed_agent_dir: Path,
    workspace_dir: Path,
) -> tuple[str, ...]:
    command = [
        "docker",
        "run",
        "--rm",
        "--name",
        _container_name(plan.session_id),
        "--workdir",
        "/workspace",
        "--label",
        f"managed-agent.session_id={plan.session_id}",
        "-e",
        f"MANAGED_AGENT_SESSION_ID={plan.session_id}",
        "-e",
        "MANAGED_AGENT_HOME=/opt/managed-agent",
        "-e",
        "MANAGED_AGENT_CONTEXT=/opt/managed-agent/config/AGENT_CONTEXT.md",
        "-e",
        "MANAGED_AGENT_RUNTIME_PLAN=/opt/managed-agent/config/runtime_plan.json",
        "-v",
        f"{managed_agent_dir}:/opt/managed-agent:ro",
        "-v",
        f"{workspace_dir}:/workspace:rw",
    ]

    network_args = _network_args(plan.policy.get("network"))
    command.extend(network_args)
    command.append(plan.base_image)
    return tuple(command)


def _network_args(network_policy: object) -> list[str]:
    if network_policy in ("none", "restricted", "disabled"):
        return ["--network", "none"]
    if network_policy == "host":
        return ["--network", "host"]
    return []


def _container_name(session_id: str) -> str:
    safe = []
    for char in session_id.lower():
        if char.isalnum() or char in ("-", "_"):
            safe.append(char)
        else:
            safe.append("-")
    return "managed-agent-" + "".join(safe)[:80].strip("-_")

