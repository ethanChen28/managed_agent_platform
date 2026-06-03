import unittest

from managed_agent.catalog import Catalog
from managed_agent.models import CapabilityRef


class CatalogTest(unittest.TestCase):
    def test_lists_builtin_catalog_items(self) -> None:
        catalog = Catalog("catalog")

        self.assertIn("spec-writer", catalog.skills.list_ids())
        self.assertIn("code-reviewer", catalog.agents.list_ids())
        self.assertIn("platform-docs", catalog.knowledge_bases.list_ids())
        self.assertIn("filesystem", catalog.mcp_servers.list_ids())

    def test_resolves_explicit_version(self) -> None:
        catalog = Catalog("catalog")

        skill = catalog.skills.resolve(CapabilityRef("spec-writer", "1.0.0"))

        self.assertEqual(skill.id, "spec-writer")
        self.assertEqual(skill.version, "1.0.0")


if __name__ == "__main__":
    unittest.main()

