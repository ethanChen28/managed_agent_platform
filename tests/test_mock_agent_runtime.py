import json
import shutil
import tempfile
import unittest
from pathlib import Path

from managed_agent.catalog import Catalog
from managed_agent.runner import SessionRunner, load_session_spec
from mock_agent_runtime.runner import run_mock_session


class MockAgentRuntimeTest(unittest.TestCase):
    def test_mock_runtime_reads_injected_plan_and_writes_result(self) -> None:
        catalog = Catalog("catalog")
        spec = load_session_spec("examples/mock-session.json")
        runner = SessionRunner(catalog)
        plan = runner.compile(spec)

        temp_root = Path(tempfile.mkdtemp())
        try:
            session_dir = runner.inject(plan, temp_root / "session")
            result = run_mock_session(
                session_dir / ".managed-agent" / "config" / "runtime_plan.json",
                session_dir / ".managed-agent" / "config" / "AGENT_CONTEXT.md",
                session_dir / "workspace",
            )

            result_path = session_dir / "workspace" / "session-result.json"
            saved_result = json.loads(result_path.read_text(encoding="utf-8"))

            self.assertEqual(result["status"], "completed")
            self.assertEqual(saved_result["session_id"], "mock-runtime-smoke")
            self.assertEqual(saved_result["primary_agent"], "platform-architect@1.0.0")
            self.assertEqual(saved_result["skills"], ["spec-writer@1.0.0", "kb-grounding@1.0.0"])
            self.assertEqual(saved_result["subagents"], ["qa-engineer@1.0.0"])
            self.assertEqual(saved_result["knowledge_bases"][0]["id"], "platform-docs")
            self.assertEqual(saved_result["mcp_servers"][0]["id"], "filesystem")
            self.assertGreater(saved_result["context_bytes"], 0)
        finally:
            shutil.rmtree(temp_root)


if __name__ == "__main__":
    unittest.main()

