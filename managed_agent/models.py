from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class CatalogItem:
    id: str
    version: str
    name: str
    description: str
    path: Path
    manifest: dict[str, Any]


@dataclass(frozen=True)
class Skill(CatalogItem):
    entrypoint: Path
    tags: tuple[str, ...]


@dataclass(frozen=True)
class Agent(CatalogItem):
    prompt: Path
    allowed_tools: tuple[str, ...]
    default_model: str


@dataclass(frozen=True)
class KnowledgeBase(CatalogItem):
    retriever_url: str
    scope: str


@dataclass(frozen=True)
class MCPServer(CatalogItem):
    transport: str
    command: tuple[str, ...]
    permissions: tuple[str, ...]


@dataclass(frozen=True)
class CapabilityRef:
    id: str
    version: str | None = None

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CapabilityRef":
        return cls(id=raw["id"], version=raw.get("version"))


@dataclass(frozen=True)
class SessionSpec:
    session_id: str
    base_image: str
    primary_agent: CapabilityRef
    skills: tuple[CapabilityRef, ...]
    subagents: tuple[CapabilityRef, ...]
    knowledge_bases: tuple[CapabilityRef, ...]
    mcp_servers: tuple[CapabilityRef, ...]
    workspace_persistence: str
    policy: dict[str, Any]

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "SessionSpec":
        return cls(
            session_id=raw["session_id"],
            base_image=raw["base_image"],
            primary_agent=CapabilityRef.from_dict(raw["primary_agent"]),
            skills=tuple(CapabilityRef.from_dict(item) for item in raw.get("skills", [])),
            subagents=tuple(CapabilityRef.from_dict(item) for item in raw.get("subagents", [])),
            knowledge_bases=tuple(
                CapabilityRef.from_dict(item) for item in raw.get("knowledge_bases", [])
            ),
            mcp_servers=tuple(CapabilityRef.from_dict(item) for item in raw.get("mcp_servers", [])),
            workspace_persistence=raw.get("workspace", {}).get("persistence", "ephemeral"),
            policy=raw.get("policy", {}),
        )


@dataclass(frozen=True)
class RuntimePlan:
    session_id: str
    base_image: str
    primary_agent: Agent
    skills: tuple[Skill, ...]
    subagents: tuple[Agent, ...]
    knowledge_bases: tuple[KnowledgeBase, ...]
    mcp_servers: tuple[MCPServer, ...]
    workspace_persistence: str
    policy: dict[str, Any]

