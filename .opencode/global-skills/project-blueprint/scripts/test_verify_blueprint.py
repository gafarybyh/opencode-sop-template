import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CHECKER = Path(__file__).with_name("verify_blueprint.py")


class BlueprintVerificationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.docs = Path(tmp.name) / "docs"
        self.docs.mkdir()

    def write(self, path, content):
        target = self.docs / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def verify(self, *args):
        return subprocess.run([sys.executable, str(CHECKER), str(self.docs), *args],
                              capture_output=True, text=True)

    def test_compact_prd_needs_no_companion_docs(self):
        self.write("PRD.md", "# Bakery catalog\n\n- **US1** (Must) View available bread.\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_scope_ignores_unrelated_docs_but_resolves_existing_sources(self):
        self.write("PRD.md", "- **US1** (Must) View available bread.\n")
        self.write("TRD.md", "| FR1 | Show stock | US1 |\n")
        self.write("features/catalog.md", "Use [TRD](../TRD.md) FR1 and US1.\n")
        self.write("legacy.md", "[Old link](missing.md)\n")
        result = self.verify("--file", "features/catalog.md", "--file", "TRD.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.verify("--strict")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[LINK] legacy.md", result.stdout)

    def test_missing_requested_file_and_path_escape_fail(self):
        self.write("../outside.md", "# Outside docs\n")
        for path in ("missing.md", "../outside.md", str(self.docs.parent / "outside.md")):
            with self.subTest(path=path):
                result = self.verify("--file", path)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_selected_docs_still_reject_broken_links_and_ghost_ids(self):
        self.write("PRD.md", "- **US1** (Must) View available bread.\n")
        self.write("APP_FLOW.md", "US2 needs a [data model](BACKEND_SCHEMA.md).\n")
        result = self.verify("--file", "APP_FLOW.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[LINK]", result.stdout)
        self.assertIn("[US-ORPHAN] US2", result.stdout)

    def test_full_blueprint_links_plan_features_and_tasks(self):
        self.write("PRD.md", "- **US1** (Must) View stock.\n")
        self.write("TRD.md", "| FR1 | Show stock | US1 |\n")
        self.write("APP_FLOW.md", "Start at [catalog requirements](PRD.md).\n")
        self.write("DESIGN_BRIEF.md", "Follow [catalog flow](APP_FLOW.md).\n")
        self.write("BACKEND_SCHEMA.md", "Store stock for FR1.\n")
        self.write("IMPLEMENTATION_PLAN.md", "[Catalog](implementations/01-catalog.md)\n")
        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: TBD\n---\nFR1: [Task](tasks/catalog/T01-stock.md)\n")
        task = "implementations/tasks/catalog/T01-stock.md"
        self.write(task, "---\nid: T01\nfeature: catalog\nstatus: todo\ndepends-on: []\n"
                   "owner: team\nestimate: TBD\nverify: stock is shown\n---\nImplements FR1.\n")
        files = sorted(path.relative_to(self.docs).as_posix() for path in self.docs.rglob("*.md"))
        scoped = [arg for path in files for arg in ("--file", path)]
        for args in ([], scoped):
            result = self.verify(*args)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.write(task, "# Missing task metadata\n")
        result = self.verify("--file", task)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[FM] task", result.stdout)


if __name__ == "__main__":
    unittest.main()
