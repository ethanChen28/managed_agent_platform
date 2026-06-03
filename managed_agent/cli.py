from __future__ import annotations

import argparse
from pathlib import Path

from .catalog import Catalog
from .docker_runtime import DockerRuntime
from .runner import SessionRunner, load_session_spec


def main() -> None:
    parser = argparse.ArgumentParser(prog="managed-agent")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Compile and inject a session runtime bundle.")
    run_parser.add_argument("session_spec", type=Path)
    run_parser.add_argument("--catalog", type=Path, default=Path("catalog"))
    run_parser.add_argument("--out", type=Path, default=Path("runs/session"))
    run_parser.add_argument("--backend", choices=("local", "docker"), default="local")
    run_parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute the Docker command. By default the docker backend only prepares the command.",
    )

    list_parser = subparsers.add_parser("list", help="List built-in catalog items.")
    list_parser.add_argument("--catalog", type=Path, default=Path("catalog"))

    args = parser.parse_args()

    if args.command == "list":
        catalog = Catalog(args.catalog)
        print("skills:", ", ".join(catalog.skills.list_ids()), flush=True)
        print("agents:", ", ".join(catalog.agents.list_ids()), flush=True)
        print("knowledge_bases:", ", ".join(catalog.knowledge_bases.list_ids()), flush=True)
        print("mcp_servers:", ", ".join(catalog.mcp_servers.list_ids()), flush=True)
        return

    if args.command == "run":
        catalog = Catalog(args.catalog)
        spec = load_session_spec(args.session_spec)
        runner = SessionRunner(catalog)
        plan = runner.compile(spec)
        target = runner.inject(plan, args.out)
        print(f"session_id={plan.session_id}", flush=True)
        print(f"runtime_bundle={target}", flush=True)
        print(f"context={target / '.managed-agent' / 'config' / 'AGENT_CONTEXT.md'}", flush=True)
        if args.backend == "docker":
            docker = DockerRuntime()
            bundle = docker.prepare(plan, target)
            print(f"docker_command_file={bundle.command_script}", flush=True)
            print(f"docker_command={bundle.command_text}", flush=True)
            if args.execute:
                raise SystemExit(docker.execute(bundle))


if __name__ == "__main__":
    main()
