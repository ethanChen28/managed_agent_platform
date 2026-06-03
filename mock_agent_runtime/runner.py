from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def main() -> None:
    runtime_plan_path = Path(
        os.environ.get(
            "MANAGED_AGENT_RUNTIME_PLAN",
            "/opt/managed-agent/config/runtime_plan.json",
        )
    )
    context_path = Path(
        os.environ.get(
            "MANAGED_AGENT_CONTEXT",
            "/opt/managed-agent/config/AGENT_CONTEXT.md",
        )
    )
    workspace = Path(os.environ.get("MANAGED_AGENT_WORKSPACE", "/workspace"))

    result = run_mock_session(runtime_plan_path, context_path, workspace)
    print(json.dumps(result, indent=2, ensure_ascii=False))


def run_mock_session(
    runtime_plan_path: Path,
    context_path: Path,
    workspace: Path,
) -> dict[str, Any]:
    plan = json.loads(runtime_plan_path.read_text(encoding="utf-8"))
    context = context_path.read_text(encoding="utf-8")
    workspace.mkdir(parents=True, exist_ok=True)

    result = {
        "status": "completed",
        "session_id": plan["session_id"],
        "base_image": plan["base_image"],
        "primary_agent": _item_ref(plan["primary_agent"]),
        "skills": [_item_ref(item) for item in plan.get("skills", [])],
        "subagents": [_item_ref(item) for item in plan.get("subagents", [])],
        "knowledge_bases": [
            {
                "id": item["id"],
                "version": item["version"],
                "scope": item["scope"],
                "retriever_url": item["retriever_url"],
            }
            for item in plan.get("knowledge_bases", [])
        ],
        "mcp_servers": [
            {
                "id": item["id"],
                "version": item["version"],
                "transport": item["transport"],
                "permissions": item["permissions"],
            }
            for item in plan.get("mcp_servers", [])
        ],
        "context_bytes": len(context.encode("utf-8")),
    }

    output_path = workspace / "session-result.json"
    output_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def _item_ref(item: dict[str, Any]) -> str:
    return f"{item['id']}@{item['version']}"


if __name__ == "__main__":
    main()

