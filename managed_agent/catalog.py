from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Generic, TypeVar

from .models import Agent, CapabilityRef, KnowledgeBase, MCPServer, Skill

T = TypeVar("T")


class CatalogError(ValueError):
    pass


class CatalogSection(Generic[T]):
    def __init__(self, root: Path, loader: Callable[[Path, dict], T]) -> None:
        self.root = root
        self.loader = loader
        self._items = self._load()

    def resolve(self, ref: CapabilityRef) -> T:
        versions = self._items.get(ref.id)
        if not versions:
            raise CatalogError(f"Unknown catalog item: {ref.id}")

        if ref.version:
            item = versions.get(ref.version)
            if not item:
                known = ", ".join(sorted(versions))
                raise CatalogError(f"Unknown version for {ref.id}: {ref.version}. Known: {known}")
            return item

        latest = sorted(versions)[-1]
        return versions[latest]

    def list_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._items))

    def _load(self) -> dict[str, dict[str, T]]:
        items: dict[str, dict[str, T]] = {}
        if not self.root.exists():
            return items

        for manifest_path in sorted(self.root.glob("*/*/manifest.json")):
            raw = json.loads(manifest_path.read_text(encoding="utf-8"))
            item_id = raw["id"]
            version = raw["version"]
            item = self.loader(manifest_path.parent, raw)
            items.setdefault(item_id, {})[version] = item
        return items


class Catalog:
    def __init__(self, root: Path | str = "catalog") -> None:
        catalog_root = Path(root)
        self.skills = CatalogSection(catalog_root / "skills", _load_skill)
        self.agents = CatalogSection(catalog_root / "agents", _load_agent)
        self.knowledge_bases = CatalogSection(catalog_root / "knowledge_bases", _load_kb)
        self.mcp_servers = CatalogSection(catalog_root / "mcp_servers", _load_mcp)


def _load_skill(path: Path, raw: dict) -> Skill:
    entrypoint = path / raw.get("entrypoint", "SKILL.md")
    return Skill(
        id=raw["id"],
        version=raw["version"],
        name=raw["name"],
        description=raw["description"],
        path=path,
        manifest=raw,
        entrypoint=entrypoint,
        tags=tuple(raw.get("tags", [])),
    )


def _load_agent(path: Path, raw: dict) -> Agent:
    prompt = path / raw.get("prompt", "AGENT.md")
    return Agent(
        id=raw["id"],
        version=raw["version"],
        name=raw["name"],
        description=raw["description"],
        path=path,
        manifest=raw,
        prompt=prompt,
        allowed_tools=tuple(raw.get("allowed_tools", [])),
        default_model=raw.get("default_model", "claude-sonnet"),
    )


def _load_kb(path: Path, raw: dict) -> KnowledgeBase:
    return KnowledgeBase(
        id=raw["id"],
        version=raw["version"],
        name=raw["name"],
        description=raw["description"],
        path=path,
        manifest=raw,
        retriever_url=raw["retriever_url"],
        scope=raw.get("scope", "project"),
    )


def _load_mcp(path: Path, raw: dict) -> MCPServer:
    return MCPServer(
        id=raw["id"],
        version=raw["version"],
        name=raw["name"],
        description=raw["description"],
        path=path,
        manifest=raw,
        transport=raw.get("transport", "stdio"),
        command=tuple(raw.get("command", [])),
        permissions=tuple(raw.get("permissions", [])),
    )

