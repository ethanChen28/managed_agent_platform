import shutil
import tempfile
import unittest
from pathlib import Path

from managed_agent.catalog import Catalog
from managed_agent.docker_runtime import DockerRuntime, build_docker_run_command
from managed_agent.runner import SessionRunner, load_session_spec


class DockerRuntimeTest(unittest.TestCase):
    def test_builds_docker_command_from_runtime_plan(self) -> None:
        catalog = Catalog("catalog")
        spec = load_session_spec("examples/session.json")
        plan = SessionRunner(catalog).compile(spec)

        command = build_docker_run_command(
            plan,
            Path("/tmp/session/.managed-agent"),
            Path("/tmp/session/workspace"),
        )

        self.assertEqual(command[0:3], ("docker", "run", "--rm"))
        self.assertIn("claude-agent-sdk:thin-2026-06", command)
        self.assertIn("/tmp/session/.managed-agent:/opt/managed-agent:ro", command)
        self.assertIn("/tmp/session/workspace:/workspace:rw", command)
        self.assertIn("MANAGED_AGENT_CONTEXT=/opt/managed-agent/config/AGENT_CONTEXT.md", command)
        self.assertIn("--network", command)
        self.assertIn("none", command)

    def test_prepare_writes_executable_command_script(self) -> None:
        catalog = Catalog("catalog")
        spec = load_session_spec("examples/session.json")
        runner = SessionRunner(catalog)
        plan = runner.compile(spec)

        temp_root = Path(tempfile.mkdtemp())
        try:
            session_dir = runner.inject(plan, temp_root / "session")
            bundle = DockerRuntime().prepare(plan, session_dir)

            self.assertTrue(bundle.command_script.exists())
            self.assertTrue(bundle.command_script.stat().st_mode & 0o100)
            self.assertIn("docker run", bundle.command_text)
            self.assertIn(str((session_dir / ".managed-agent").resolve()), bundle.command_text)
            self.assertIn(str((session_dir / "workspace").resolve()), bundle.command_text)
        finally:
            shutil.rmtree(temp_root)


if __name__ == "__main__":
    unittest.main()

