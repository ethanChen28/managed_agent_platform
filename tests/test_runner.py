import json
import shutil
import tempfile
import unittest
from pathlib import Path

from managed_agent.catalog import Catalog
from managed_agent.runner import SessionRunner, load_session_spec


class RunnerTest(unittest.TestCase):
    def test_compiles_and_injects_session_bundle(self) -> None:
        catalog = Catalog("catalog")
        spec = load_session_spec("examples/session.json")
        runner = SessionRunner(catalog)

        plan = runner.compile(spec)

        self.assertEqual(plan.session_id, "demo-platform-design")
        self.assertEqual(plan.primary_agent.id, "platform-architect")
        self.assertEqual([skill.id for skill in plan.skills], [
            "spec-writer",
            "kb-grounding",
            "test-case-generator",
        ])

        temp_root = Path(tempfile.mkdtemp())
        try:
            target = runner.inject(plan, temp_root / "session")
            config = target / ".managed-agent" / "config" / "runtime_plan.json"
            context = target / ".managed-agent" / "config" / "AGENT_CONTEXT.md"

            self.assertTrue((target / ".managed-agent" / "skills" / "spec-writer" / "SKILL.md").exists())
            self.assertTrue((target / ".managed-agent" / "agents" / "code-reviewer" / "AGENT.md").exists())
            self.assertTrue(config.exists())
            self.assertTrue(context.exists())

            raw_plan = json.loads(config.read_text(encoding="utf-8"))
            self.assertEqual(raw_plan["base_image"], "claude-agent-sdk:thin-2026-06")
            self.assertEqual(raw_plan["knowledge_bases"][0]["id"], "platform-docs")
        finally:
            shutil.rmtree(temp_root)


if __name__ == "__main__":
    unittest.main()

