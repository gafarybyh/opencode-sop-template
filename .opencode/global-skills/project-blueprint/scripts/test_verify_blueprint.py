import importlib.util
import re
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

    def contract_markdown(self, feature):
        contract_sections = [
            "User decision", "Content priority", "Layout contract", "Component plan",
            "State contract", "Content contract", "Accessibility contract",
            "Acceptance criteria", "Required evidence", "References", "Open questions", "Links",
        ]
        contract = (
            "---\nfeature: %s\nstatus: draft\ndesign-contract: DESIGN.md\n" % feature
            + "app-flow: APP_FLOW.md\nviewports: mobile=390px; desktop=1440px\n"
              "states: loading; empty; ready; error\n---\n# %s UI Contract\n\n" % feature
            + "\n".join(
                "## %d. %s\n" % (index, heading)
                for index, heading in enumerate(contract_sections, 1)
            )
        )
        return contract.replace(
            "## 9. Required evidence\n",
            "## 9. Required evidence\n"
            "| Acceptance ID | Viewport / state | Command | Artifact |\n"
            "| --- | --- | --- | --- |\n"
            "| AC1 | mobile=390px; ready | render | catalog.png |\n")

    def write_valid_ui_scope(self):
        design = (
            "# Design Contract\n\n"
            "## 1. Art direction and design principles\n"
            "Direction: a paper ledger the baker reads in daylight.\n"
            "Register: restrained.\n"
            "| Decision | Chosen direction | Rationale |\n"
            "|---|---|---|\n"
            "| Composition | single column, one accent per row | one-hand use |\n\n"
            "| Principle | Observable rule | Counterexample |\n"
            "|---|---|---|\n"
            "| Calm | one accent, border-only cards | competing accents per card |\n\n"
            "## 2. Authoritative sources\n"
            "| Artifact | Authoritative path or link | Owner |\n"
            "|---|---|---|\n"
            "| Tokens | tokens.json | team |\n\n"
            "## 3. Visual rules\n"
            "### Typography\n"
            "- Roles: heading 20/600, body 16/400; tabular figures for amounts.\n\n"
            "### Color\n"
            "- One accent for unpaid; text 4.5:1 and boundaries 3:1.\n\n"
            "### Spacing, shape, and elevation\n"
            "- 4px spacing scale; radius 8px; no shadow, border only.\n\n"
            "### Motion\n"
            "- 120ms ease-out for the status change; reduced motion removes it.\n\n"
            "## 4. Component selection\n"
            "| Need | Approved component or pattern | Use when | Source |\n"
            "|---|---|---|---|\n"
            "| Primary action | button | always | src/button |\n\n"
            "## 5. Interaction and accessibility\n"
            "- Native controls, visible focus, 44px targets.\n\n"
            "## 6. Modern web guidance\n"
            "| Capability | Guide ID | Retrieved | Applied rule or fallback | Exception / owner |\n"
            "|---|---|---|---|---|\n"
            "| layout | g1 | 2026-12-28 | grid | - |\n\n"
            "## 7. Project-specific anti-patterns\n"
            "| Pattern | Why it conflicts with this product | Approved exception |\n"
            "|---|---|---|\n"
            "| Modal dialog for adding a row | interrupts the one-hand flow | none |\n"
            "| Summary above the list | hides the rows the user needs | none |\n\n"
            "## 8. Exception process\n"
            "- Propose, approve, and record a deviation.\n\n"
            "## 9. Verification handoff\n"
            "- Evidence per contract.\n\n"
            "## 10. Open questions\n"
            "No BLOCKING design question remains open.\n"
            "RESOLVED: BLOCKING decided; unrelated OPTIONAL item remains TBD\n"
            "```md\n| Q2 | TBD | Fenced example | designer | today | BLOCKING |\n```\n"
        )
        self.write("DESIGN.md", design)
        self.write("APP_FLOW.md", "# Flow\n")
        self.write("design/patterns/01-catalog.md", self.contract_markdown("catalog"))
        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: 2d\nui: true\n"
                   "ui-contract: design/patterns/01-catalog.md\n---\n# Catalog\n")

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

    def test_scoped_requirement_ids_resolve_to_unchanged_sources(self):
        self.write("PRD.md", "- **REQ-LOGIN-001** (Must) Sign in.\n")
        self.write("TRD.md", "| `REQ-COOKIE-001` | Expire session cookie | REQ-LOGIN-001 |\n")
        self.write("features/sign-in.md", "Implement REQ-LOGIN-001 and `REQ-COOKIE-001`.\n")
        self.write("legacy.md", "Do not verify this REQ-OLD-001 for the selected feature.\n")
        result = self.verify("--file", "features/sign-in.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("REQ defined in PRD/TRD: REQ-COOKIE-001, REQ-LOGIN-001", result.stdout)
        self.assertNotIn("[REQ-MANUAL]", result.stdout)
        self.assertNotIn("REQ-OLD-001", result.stdout)

    def test_requirement_orphan_cannot_be_defined_by_a_downstream_file(self):
        self.write("PRD.md", "- **REQ-AUTH-001** (Must) Sign in.\n")
        self.write("features/sign-in.md", "# Sign-in\n- **REQ-AUTH-002** No source.\n")
        result = self.verify("--file", "features/sign-in.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[REQ-ORPHAN] REQ-AUTH-002", result.stdout)
        self.assertIn("features/sign-in.md:2", result.stdout)

    def test_requirement_ids_do_not_create_spurious_legacy_references(self):
        self.write("PRD.md", "- **US1** (Must) Sign in.\n- **REQ-US2** Use a passkey.\n")
        self.write("TRD.md", "| FR1 | Sign in | US1 |\n| REQ-FR2 | Validate passkey | REQ-US2 |\n")
        self.write("features/sign-in.md", "Implement REQ-US2 and REQ-FR2.\n")
        result = self.verify("--file", "features/sign-in.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("[US-ORPHAN]", result.stdout)
        self.assertNotIn("[FR-ORPHAN]", result.stdout)

    def test_requirements_without_recognized_definitions_need_manual_review(self):
        self.write("features/sign-in.md", "Implement REQ-LOGIN.\n"
                   "~~~md\nExample REQ-EXAMPLE.\n~~~\n")
        for prd in (None, "See REQ-LOGIN in the inherited product brief.\n"
                          "```md\n- **REQ-LOGIN** Sample, not a definition.\n```\n"):
            with self.subTest(prd=prd):
                if prd is not None:
                    self.write("PRD.md", prd)
                result = self.verify("--strict", "--file", "features/sign-in.md")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("[REQ-MANUAL] REQ-LOGIN (at features/sign-in.md:1)", result.stdout)
                self.assertNotIn("REQ-EXAMPLE", result.stdout)
                self.assertNotIn("[REQ-ORPHAN]", result.stdout)

    def test_duplicate_requirement_definitions_fail_only_in_scope(self):
        self.write("PRD.md", "- **REQ-AUTH-001** (Must) Sign in.\n"
                   "- **REQ-AUTH-002** (Must) Sign out.\n")
        self.write("TRD.md", "| REQ-AUTH-001 | Conflicting definition |\n")
        self.write("features/sign-in.md", "Implement REQ-AUTH-001.\n")
        self.write("features/sign-out.md", "Implement REQ-AUTH-002.\n")
        result = self.verify("--file", "features/sign-out.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.verify("--file", "features/sign-in.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[REQ-DUPLICATE] REQ-AUTH-001", result.stdout)
        self.assertIn("PRD.md:1, TRD.md:1", result.stdout)

    def test_ui_feature_loads_root_design_and_pattern_companions(self):
        self.write_valid_ui_scope()
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_ui_companions_receive_general_mechanical_checks(self):
        self.write_valid_ui_scope()
        self.write("PRD.md", "- **US1** (Must) View stock.\n")
        pattern = self.docs / "design" / "patterns" / "01-catalog.md"
        with pattern.open("a", encoding="utf-8") as handle:
            handle.write("\n[Broken](missing.md)\nUS2\ncaf\u00e9 \u2014 done\n")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[LINK]", result.stdout)
        self.assertIn("[US-ORPHAN] US2", result.stdout)
        self.assertIn("[ENCODING]", result.stdout)

    def test_non_ascii_prose_is_allowed_but_typography_is_not(self):
        self.write("PRD.md", "# Ringkasan\n\nProduk untuk caf\u00e9 dan r\u00e9sum\u00e9: \u4e2d\u6587\u3001\u0627\u0644\u0639\u0631\u0628\u064a\u0629.\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.write("PRD.md", "# Ringkasan\n\nSelesai \u2014 cepat \u2192 rilis.\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[ENCODING]", result.stdout)

    def test_ui_feature_requires_a_pattern_and_concrete_metadata(self):
        self.write_valid_ui_scope()
        feature = self.docs / "implementations" / "01-catalog.md"
        feature.write_text(feature.read_text(encoding="utf-8").replace(
            "ui-contract: design/patterns/01-catalog.md", "ui-contract: []"), encoding="utf-8")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("empty ui-contract", result.stdout)

        self.write_valid_ui_scope()
        pattern = self.docs / "design" / "patterns" / "01-catalog.md"
        pattern.write_text(pattern.read_text(encoding="utf-8").replace(
            "viewports: mobile=390px; desktop=1440px", "viewports: TBD"), encoding="utf-8")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("needs concrete viewports", result.stdout)

    def test_ui_contract_rejects_non_concrete_viewport_sizes(self):
        for invalid in ("mobile", "mobile=abc", "mobile=390px; desktop"):
            with self.subTest(invalid=invalid):
                self.write_valid_ui_scope()
                pattern = self.docs / "design" / "patterns" / "01-catalog.md"
                pattern.write_text(pattern.read_text(encoding="utf-8").replace(
                    "viewports: mobile=390px; desktop=1440px",
                    "viewports: " + invalid), encoding="utf-8")
                result = self.verify("--file", "implementations/01-catalog.md")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("needs concrete viewports", result.stdout)

    def test_ui_contract_rejects_vague_state_declarations(self):
        for invalid in ("TBD", "all states", "semua state penting", "loading; various",
                        "empty state"):
            with self.subTest(invalid=invalid):
                self.write_valid_ui_scope()
                pattern = self.docs / "design" / "patterns" / "01-catalog.md"
                pattern.write_text(pattern.read_text(encoding="utf-8").replace(
                    "states: loading; empty; ready; error",
                    "states: " + invalid), encoding="utf-8")
                result = self.verify("--file", "implementations/01-catalog.md")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("needs concrete states", result.stdout)

    def test_canvas_contract_requires_question_fallback_policy_and_section(self):
        self.write_valid_ui_scope()
        pattern = self.docs / "design" / "patterns" / "01-catalog.md"
        base = pattern.read_text(encoding="utf-8")
        states_line = "states: loading; empty; ready; error\n"
        canvas_keys = ("canvas: true\n"
                       "canvas-question: Which outlet drags prep time over the fortnight?\n"
                       "canvas-fallback: Three 2D small multiples plus the value table\n"
                       "motion-policy: static until dragged\n")

        cases = [
            ("missing fallback", canvas_keys.replace(
                "canvas-fallback: Three 2D small multiples plus the value table\n", ""),
             "needs a concrete canvas-fallback"),
            ("placeholder fallback", canvas_keys.replace(
                "Three 2D small multiples plus the value table", "TBD"),
             "needs a concrete canvas-fallback"),
            ("no numbered section", canvas_keys, "needs a numbered 3D or canvas section"),
        ]
        for label, keys, expected in cases:
            with self.subTest(case=label):
                pattern.write_text(base.replace(states_line, states_line + keys),
                                   encoding="utf-8")
                result = self.verify("--file", "implementations/01-catalog.md")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(expected, result.stdout)

        pattern.write_text(
            base.replace(states_line, states_line + canvas_keys)
            + "\n## 13. 3D or canvas plan\n- Question for 2D: outlet comparison.\n",
            encoding="utf-8")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_canvas_flag_rejects_non_boolean(self):
        self.write_valid_ui_scope()
        pattern = self.docs / "design" / "patterns" / "01-catalog.md"
        pattern.write_text(pattern.read_text(encoding="utf-8").replace(
            "states: loading; empty; ready; error\n",
            "states: loading; empty; ready; error\ncanvas: maybe\n"), encoding="utf-8")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("canvas must be true or false", result.stdout)

    def test_ui_contract_rejects_open_blocking_questions_and_empty_evidence(self):
        self.write_valid_ui_scope()
        pattern = self.docs / "design" / "patterns" / "01-catalog.md"
        with pattern.open("a", encoding="utf-8") as handle:
            handle.write("\n| Q1 | TBD | Choose tokens | designer | today | BLOCKING |\n")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[BLOCKING]", result.stdout)

        self.write_valid_ui_scope()
        pattern.write_text(pattern.read_text(encoding="utf-8").replace(
            "| AC1 | mobile=390px; ready | render | catalog.png |\n", ""), encoding="utf-8")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[UI-EVIDENCE]", result.stdout)

    def test_design_rules_reject_unobservable_wording(self):
        self.write_valid_ui_scope()
        design = self.docs / "DESIGN.md"
        base = design.read_text(encoding="utf-8")
        for word in ("modern", "seamless", "premium"):
            with self.subTest(word=word):
                design.write_text(base.replace(
                    "| Calm | one accent, border-only cards | competing accents per card |",
                    "| Calm | a %s surface | competing accents per card |" % word),
                    encoding="utf-8")
                result = self.verify()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("[DESIGN-VAGUE]", result.stdout)

    def test_art_direction_rows_are_scanned_and_legacy_heading_still_passes(self):
        self.write_valid_ui_scope()
        design = self.docs / "DESIGN.md"
        base = design.read_text(encoding="utf-8")
        design.write_text(base.replace(
            "| Composition | single column, one accent per row | one-hand use |",
            "| Composition | a modern layout | one-hand use |"), encoding="utf-8")
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[DESIGN-VAGUE]", result.stdout)

        legacy = base.replace("## 1. Art direction and design principles",
                              "## 1. Design principles")
        design.write_text(legacy, encoding="utf-8")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_design_rules_reject_vague_motion_and_missing_numerals(self):
        self.write_valid_ui_scope()
        design = self.docs / "DESIGN.md"
        base = design.read_text(encoding="utf-8")

        design.write_text(base.replace(
            "- 120ms ease-out for the status change; reduced motion removes it.",
            "- short ease-out for the status change; reduced motion removes it."),
            encoding="utf-8")
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[DESIGN-MOTION]", result.stdout)

        design.write_text(base.replace(
            "- Roles: heading 20/600, body 16/400; tabular figures for amounts.",
            "- Roles: heading 20/600, body 16/400."), encoding="utf-8")
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[DESIGN-NUMERALS]", result.stdout)

        design.write_text(base.replace(
            "- One accent for unpaid; text 4.5:1 and boundaries 3:1.",
            "- One accent for unpaid; contrast is comfortable."), encoding="utf-8")
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[DESIGN-CONTRAST]", result.stdout)

    def test_unfilled_ui_contract_template_has_no_concrete_evidence(self):
        spec = importlib.util.spec_from_file_location("verify_blueprint", CHECKER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        template = CHECKER.parent.parent / "references" / "ui-contract.md"
        self.assertFalse(module.has_evidence_content(template.read_text(encoding="utf-8")))
        heading = "## 9. Required evidence\n"
        self.assertFalse(module.has_evidence_content(
            heading + "| AC1 | mobile=390px; ready | render | N/A |\n"))
        self.assertFalse(module.has_evidence_content(
            heading + "| AC1 | mobile=390px; ready | render | catalog.png | extra |\n"))
        self.assertTrue(module.has_evidence_content(
            heading + "| AC1 | mobile=390px; ready | render | catalog.png |\n"))

    def test_nested_design_contract_is_rejected(self):
        self.write("design/DESIGN.md", "# Wrong location\n")
        result = self.verify("--file", "design/DESIGN.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[UI-LOCATION]", result.stdout)

    def test_non_ui_feature_does_not_require_design_documents(self):
        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: 2d\nui: false\nui-contract: []\n---\n# Catalog\n")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_feature_requires_ui_metadata(self):
        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: 2d\n---\n# Catalog\n")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("missing keys: ui:", result.stdout)

    def test_feature_ui_key_uses_exact_top_level_parsing(self):
        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: 2d\nnot-ui: false\n---\n# Catalog\n")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("missing keys: ui:", result.stdout)

        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: 2d\nui : false\nui-contract: []\n---\n# Catalog\n")
        result = self.verify("--file", "implementations/01-catalog.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_ui_templates_are_ascii_without_bom(self):
        references = CHECKER.parent.parent / "references"
        for name in ("design-system.md", "ui-contract.md", "ui-verification.md"):
            with self.subTest(name=name):
                raw = (references / name).read_bytes()
                self.assertTrue(raw.isascii(), name)
                self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), name)

    def test_task_template_is_ascii_without_bom(self):
        template = CHECKER.parent.parent / "references" / "task.md"
        self.assertTrue(template.read_bytes().isascii(), str(template))

    def test_links_ignore_titles_and_fenced_code_blocks(self):
        self.write("PRD.md", "# P\nSee [TRD](TRD.md \"Technical requirements\") and [angle](<APP_FLOW.md>).\n"
                   "```md\nExample: [sample](does-not-exist.md)\n```\n"
                   "~~~\n[also sample](missing.md)\n~~~\n")
        self.write("TRD.md", "# TRD\n")
        self.write("APP_FLOW.md", "# Flow\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_real_broken_link_still_fails_with_location(self):
        self.write("PRD.md", "# P\nSee [data model](BACKEND_SCHEMA.md).\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[LINK] PRD.md:2 -> BACKEND_SCHEMA.md", result.stdout)

    def test_ghost_ids_inside_fences_are_ignored(self):
        self.write("PRD.md", "- **US1** (Must) View stock.\n")
        self.write("APP_FLOW.md", "# Flow\n```md\nDo not cite US9 here.\n```\n"
                   "~~~\nFR7 is also an example.\n~~~\n")
        self.write("TRD.md", "| FR1 | Show stock | US1 |\n")
        result = self.verify("--file", "APP_FLOW.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.write("APP_FLOW.md", "# Flow\nUS2 is a real reference.\n")
        result = self.verify("--file", "APP_FLOW.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[US-ORPHAN] US2", result.stdout)

    def test_nonconforming_feature_files_are_not_silently_skipped(self):
        long_body = "# Catalog\n" + "filler\n" * 240
        self.write("implementations/catalog.md",
                   "---\nfeature: catalog\nstatus: todo\n---\n" + long_body)
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[LAYOUT] implementations/catalog.md", result.stdout)
        self.assertIn("[SIZE] feature implementations/catalog.md", result.stdout)
        self.assertIn("missing keys", result.stdout)

        self.write("implementations/catalog.md", "# Notes\nNo frontmatter here.\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[LAYOUT] implementations/catalog.md", result.stdout)

    def test_open_blocking_question_in_a_core_doc_fails(self):
        self.write("PRD.md", "# P\n## 11. Open questions\n"
                   "| # | Question | Owner | Needed by |\n|---|---|---|---|\n"
                   "| Q1 | BLOCKING: which DB engine? TBD | me | now |\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[BLOCKING] PRD.md:5", result.stdout)

        self.write("PRD.md", "# P\n## 11. Open questions\n"
                   "| # | Question | Owner | Needed by |\n|---|---|---|---|\n"
                   "| Q1 | OPTIONAL: which cache? TBD | me | M2 |\n"
                   "RESOLVED: BLOCKING DB engine decided as PostgreSQL.\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_inconsistent_headers_warn_without_failing(self):
        self.write("PRD.md", "# P\n| Field | Value |\n|---|---|\n"
                   "| Last updated | 2026-03-12 |\n| Version | v0.1 |\n")
        self.write("TRD.md", "# T\n| Field | Value |\n|---|---|\n"
                   "| Last updated | 2026-03-14 |\n| Version | v0.2 |\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[HEADER] Last updated differs", result.stdout)
        self.assertIn("[HEADER] Version differs", result.stdout)

    def test_orphan_ui_contract_warns_only_with_features_in_scope(self):
        self.write_valid_ui_scope()
        self.write("design/patterns/02-legacy.md", self.contract_markdown("legacy"))
        result = self.verify()
        self.assertIn("[UI-ORPHAN] design/patterns/02-legacy.md", result.stdout)
        result = self.verify("--file", "design/patterns/02-legacy.md")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("[UI-ORPHAN]", result.stdout)

    def test_examples_pass_verification(self):
        examples = CHECKER.parent.parent / "examples"
        for name in ("compact", "full"):
            with self.subTest(example=name):
                result = subprocess.run([sys.executable, str(CHECKER), str(examples / name)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("PASS: no mechanical failures", result.stdout)
                self.assertNotIn("WARN", result.stdout)

    def test_templates_still_declare_the_required_sections_and_keys(self):
        spec = importlib.util.spec_from_file_location("verify_blueprint", CHECKER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        references = CHECKER.parent.parent / "references"
        for name, required in (("ui-contract.md", module.UI_CONTRACT_SECTIONS),
                               ("design-system.md", module.DESIGN_SECTIONS)):
            with self.subTest(template=name):
                headings = {line.strip() for line in
                            (references / name).read_text(encoding="utf-8").splitlines()}
                self.assertEqual([heading for heading in required if heading not in headings], [])
        for name, keys in (("feature.md", module.FEATURE_KEYS), ("task.md", module.TASK_KEYS)):
            with self.subTest(template=name):
                text = (references / name).read_text(encoding="utf-8")
                self.assertEqual([key for key in keys if key + ":" not in text], [])

    def test_full_blueprint_links_plan_features_and_tasks(self):
        self.write("PRD.md", "- **US1** (Must) View stock.\n")
        self.write("TRD.md", "| FR1 | Show stock | US1 |\n")
        self.write("APP_FLOW.md", "Start at [catalog requirements](PRD.md).\n")
        self.write("DESIGN_BRIEF.md", "Follow [catalog flow](APP_FLOW.md).\n")
        self.write("BACKEND_SCHEMA.md", "Store stock for FR1.\n")
        self.write("IMPLEMENTATION_PLAN.md", "[Catalog](implementations/01-catalog.md)\n")
        self.write("implementations/01-catalog.md",
                   "---\nfeature: catalog\nstatus: todo\ndepends-on: []\nowner: team\n"
                   "priority: must\nestimate: TBD\nui: false\nui-contract: []\n"
                   "---\nFR1: [Task](tasks/catalog/T01-stock.md)\n")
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


    def test_prd_metric_needs_a_guardrail(self):
        self.write("PRD.md",
                   "# P\n\n## 2. Problem statement\nEvidence: 4 interviews, 2026-03.\n\n"
                   "## 3. Goals & success metrics\n"
                   "| Goal | Metric | Target |\n|---|---|---|\n| A | B | 1 |\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[PRD-GUARDRAIL]", result.stdout)

    def test_prd_problem_needs_evidence(self):
        self.write("PRD.md",
                   "# P\n\n## 2. Problem statement\nBakers lose orders.\n\n"
                   "## 3. Goals & success metrics\n"
                   "| Goal | Metric | Target | Guardrail |\n|---|---|---|---|\n"
                   "| A | B | 1 | none (new) |\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[PRD-EVIDENCE]", result.stdout)

    def test_compact_prd_needs_evidence_and_guardrail(self):
        self.write("PRD.md", "# P\n\n## Goal and users\nBakers lose orders.\n")
        result = self.verify("--file", "PRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Goal and users needs an Evidence line", result.stdout)
        self.assertIn("Goal and users needs a guardrail metric", result.stdout)

    def test_trd_fr_needs_a_verify_method(self):
        self.write("TRD.md",
                   "# T\n\n## 3. Functional requirements\n"
                   "| ID | Requirement | Priority | Acceptance |\n|---|---|---|---|\n"
                   "| FR1 | Add order | Must | 201 |\n")
        result = self.verify("--file", "TRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[TRD-VERIFY]", result.stdout)

    def test_trd_functional_requirements_need_a_test_strategy(self):
        self.write("TRD.md",
                   "# T\n\n## 3. Functional requirements\n"
                   "| ID | Requirement | Priority | Acceptance | Verify by |\n"
                   "|---|---|---|---|---|\n"
                   "| FR1 | Add order | Must | 201 | test |\n")
        result = self.verify("--file", "TRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[TRD-TEST]", result.stdout)

    def test_trd_test_strategy_must_cover_risk_areas(self):
        self.write("TRD.md",
                   "# T\n\n## 3. Functional requirements\n"
                   "| ID | Requirement | Priority | Acceptance | Verify by |\n"
                   "|---|---|---|---|---|\n"
                   "| FR1 | Add order | Must | 201 | test |\n\n"
                   "## 10. Verification and test strategy\n"
                   "| Level | Gate | Owner |\n|---|---|---|\n"
                   "| Unit | pass | dev |\n")
        result = self.verify("--file", "TRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for area in ("accessibility", "performance", "security", "migration"):
            self.assertIn("does not cover %s" % area, result.stdout)

    def test_trd_api_contract_needs_core_policies(self):
        self.write("TRD.md", "# T\n\n## 8. Interfaces\n- REST over HTTPS.\n")
        result = self.verify("--file", "TRD.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for policy in ("error model", "versioning", "idempotency", "pagination"):
            self.assertIn("does not state the %s policy" % policy, result.stdout)

    def test_glossary_needs_unique_terms_and_a_source(self):
        self.write("GLOSSARY.md",
                   "# G\n\n## 1. Terms\n"
                   "| Term | Definition | Source |\n|---|---|---|\n"
                   "| Order | A request. | PRD.md |\n"
                   "| Order | A booking. | |\n")
        result = self.verify("--file", "GLOSSARY.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("defines 'Order' more than once", result.stdout)
        self.assertIn("term 'Order' has no source of truth", result.stdout)

    def test_adr_needs_frontmatter_sections_and_deciders(self):
        self.write("decisions/ADR-001-sync.md",
                   "# ADR\n\n## Context\nX.\n\n## Decision\nY.\n\n## Consequences\nZ.\n")
        result = self.verify("--file", "decisions/ADR-001-sync.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("has no frontmatter", result.stdout)

        self.write("decisions/ADR-001-sync.md",
                   "---\nid: ADR-001\ntitle: Sync\nstatus: accepted\ndate: 2026-03-10\n"
                   "deciders: []\n---\n# ADR\n\n## Context\nX.\n\n## Decision\nY.\n\n"
                   "## Consequences\nZ.\n")
        result = self.verify("--file", "decisions/ADR-001-sync.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("accepted but names no deciders", result.stdout)

    def test_valid_glossary_and_adr_pass(self):
        self.write("GLOSSARY.md",
                   "# G\n\n## 1. Terms\n"
                   "| Term | Definition | Source |\n|---|---|---|\n"
                   "| Order | A request. | PRD.md |\n")
        self.write("decisions/ADR-001-sync.md",
                   "---\nid: ADR-001\ntitle: Sync\nstatus: accepted\ndate: 2026-03-10\n"
                   "deciders: Product lead\n---\n# ADR\n\n## Context\nX.\n\n## Decision\nY.\n\n"
                   "## Consequences\nZ.\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_optional_glossary_and_adr_are_not_required(self):
        self.write("PRD.md",
                   "# P\n\n## 2. Problem statement\nEvidence: 4 interviews, 2026-03.\n\n"
                   "## 3. Goals & success metrics\n"
                   "| Goal | Metric | Target | Guardrail |\n|---|---|---|---|\n"
                   "| A | B | 1 | none (new) |\n")
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_adr_file_name_must_follow_the_convention(self):
        self.write("decisions/001-sync.md",
                   "---\nid: ADR-001\ntitle: Sync\nstatus: accepted\ndate: 2026-03-10\n"
                   "deciders: Product lead\n---\n# ADR\n\n## Context\nX.\n\n"
                   "## Decision\nY.\n\n## Consequences\nZ.\n")
        result = self.verify("--file", "decisions/001-sync.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("must be named ADR-NNN-<slug>.md", result.stdout)

    def test_discovery_needs_confidence_and_evidence(self):
        self.write("DISCOVERY.md", "# D\n\n## 3. Findings\n- Users struggle.\n")
        result = self.verify("--file", "DISCOVERY.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("[DISCOVERY]", result.stdout)
        self.assertIn("confidence level", result.stdout)
        self.assertIn("evidence source", result.stdout)

class FullExampleInvariantTests(unittest.TestCase):
    """Structural invariants of the full example that can be parsed.

    Prose quality is not asserted here: a reworded but correct document must keep
    passing. Semantic defects are measured by evals/corpus.json instead.
    """

    @classmethod
    def setUpClass(cls):
        cls.full = CHECKER.parent.parent / "examples" / "full"

    def read(self, rel):
        return (self.full / rel).read_text(encoding="utf-8")

    def section(self, rel, heading):
        pattern = (r"(?ms)^##\s+\d+\.\s+" + re.escape(heading) +
                   r"\s*$\n(.*?)(?=^##\s+|\Z)")
        match = re.search(pattern, self.read(rel))
        self.assertIsNotNone(match, "%s has no section %s" % (rel, heading))
        return match.group(1)

    def test_feature_task_references_exist(self):
        for feature in (self.full / "implementations").glob("*.md"):
            text = feature.read_text(encoding="utf-8")
            refs = sorted(set(re.findall(
                r"tasks/[a-z0-9-]+/T\d+-[a-z0-9-]+\.md", text)))
            self.assertTrue(refs, "%s has no task references" % feature.name)
            for ref in refs:
                with self.subTest(feature=feature.name, task=ref):
                    self.assertTrue((feature.parent / ref).is_file(),
                                    "%s references missing %s" % (feature.name, ref))

    def test_plan_feature_nodes_have_specs(self):
        plan = self.read("IMPLEMENTATION_PLAN.md")
        labels = re.findall(r"\[(\d{2})\s+([^\]]+)\]", plan)
        self.assertTrue(labels, "plan has no numbered feature diagram nodes")
        for number, label in labels:
            with self.subTest(feature=label):
                matches = list((self.full / "implementations").glob(number + "-*.md"))
                self.assertTrue(matches, "plan node %s %s has no feature spec" %
                                (number, label))

    def test_task_endpoints_are_declared_in_trd(self):
        def endpoints(text):
            found = set()
            pairs = re.findall(r"\b(GET|POST|PATCH|PUT|DELETE)\s+(\S+)", text)
            for method, path in pairs:
                path = path.rstrip(".,;)")
                if path.startswith("/orders"):
                    found.add((method, path))
            return found

        declared = endpoints(self.read("TRD.md"))
        used = set()
        for task in (self.full / "implementations" / "tasks").rglob("T*.md"):
            used.update(endpoints(task.read_text(encoding="utf-8")))
        self.assertTrue(used, "no task endpoints were found")
        self.assertEqual(used - declared, set(),
                         "tasks use method/endpoint pairs absent from TRD Sec. 8")
        required = {
            ("GET", "/orders?market_day_id={id}"),
            ("GET", "/orders/day-total?market_day_id={id}"),
            ("POST", "/orders"),
            ("PATCH", "/orders/{id}"),
        }
        self.assertEqual(required - declared, set(),
                         "TRD lacks required market-day endpoint contracts")
        self.assertEqual(required - used, set(),
                         "tasks do not exercise every required endpoint contract")

    def test_pickup_slot_is_modeled_with_one_canonical_format(self):
        schema = self.read("BACKEND_SCHEMA.md")
        self.assertIn("| pickup_slot | text | no | - | format HH:MM |", schema)
        for rel in ("PRD.md", "TRD.md", "APP_FLOW.md", "BACKEND_SCHEMA.md",
                    "design/patterns/01-stock-list.md"):
            with self.subTest(document=rel):
                self.assertIn("HH:MM", self.read(rel))
        contract = self.read("design/patterns/01-stock-list.md")
        self.assertIn("HH:MM 24-hour format", contract)
        self.assertNotIn("time or a range", contract)

    def test_deferred_phone_is_not_p1_schema(self):
        schema = self.read("BACKEND_SCHEMA.md")
        self.assertNotIn("| customer_phone |", schema)
        self.assertIn("customer_phone is deferred beyond P1", schema)
        self.assertIn("customer phone is out of scope in P1", self.read("TRD.md"))

    def test_migration_references_are_current(self):
        schema = self.read("BACKEND_SCHEMA.md")
        self.assertIn("Latest migration: 0002_add_pickup_slot", schema)
        self.assertIn("Base migration: 0001_init remains unchanged", schema)
        paths = [self.full / "IMPLEMENTATION_PLAN.md",
                 self.full / "implementations" / "01-stock-list.md"]
        paths.extend((self.full / "implementations" / "tasks").rglob("T*.md"))
        for path in paths:
            with self.subTest(document=path.name):
                self.assertIsNone(re.search(r"(?i)migration\s+0001\b",
                                            path.read_text(encoding="utf-8")))

    def test_ui_states_match_flow_and_have_evidence(self):
        contract = self.read("design/patterns/01-stock-list.md")
        match = re.search(r"(?m)^states:\s*(.+)$", contract)
        self.assertIsNotNone(match)
        states = {value.strip() for value in match.group(1).split(";")}
        flow_header = self.section("APP_FLOW.md", "Screen states").splitlines()[0]
        flow_cells = [cell.strip().lower() for cell in flow_header.strip("|").split("|")]
        self.assertEqual(states, set(flow_cells[1:]))
        evidence = self.section("design/patterns/01-stock-list.md", "Required evidence")
        evidence_states = set()
        for line in evidence.splitlines():
            if not line.startswith("| AC"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            state_cell = cells[1].split(";", 1)[1]
            evidence_states.update(value.strip() for value in state_cell.split(","))
        self.assertEqual(states, evidence_states)

    def test_ui_authoritative_artifacts_have_owning_tasks(self):
        first = self.section("implementations/tasks/stock-list/T01-list-orders.md",
                             "Files touched")
        second = self.section("implementations/tasks/stock-list/T02-add-order.md",
                              "Files touched")
        self.assertIn("design/tokens.json", first)
        self.assertIn("src/components/ui/button.tsx", first)
        self.assertIn("src/components/ui/input.tsx", second)

    def test_rows_and_timestamps_cover_declared_fields(self):
        acceptance = self.section("implementations/tasks/stock-list/T01-list-orders.md",
                                  "Acceptance / Done when")
        self.assertIn("customer name", acceptance)
        self.assertIn("pickup slot", acceptance)
        schema = self.read("BACKEND_SCHEMA.md")
        erd_match = re.search(r"```mermaid\s*erDiagram\s*(.*?)```", schema, re.S)
        self.assertIsNotNone(erd_match)
        for entity in ("MARKET_DAY", "ORDER"):
            block = re.search(r"\b" + entity + r"\s*\{(.*?)\}",
                              erd_match.group(1), re.S).group(1)
            self.assertIn("timestamptz created_at", block)
            self.assertIn("timestamptz updated_at", block)
        for table in ("market_days", "orders"):
            match = re.search(r"(?ms)^### " + table + r"\s*$\n(.*?)(?=^### |\Z)",
                              schema)
            self.assertIsNotNone(match)
            self.assertIn("| created_at |", match.group(1))
            self.assertIn("| updated_at |", match.group(1))

    def test_acceptance_evidence_ids_are_closed(self):
        acceptance = self.section("design/patterns/01-stock-list.md", "Acceptance criteria")
        evidence = self.section("design/patterns/01-stock-list.md", "Required evidence")
        count = len(re.findall(r"(?m)^- \[ \] ", acceptance))
        expected = set(range(1, count + 1))
        covered = set()
        for line in evidence.splitlines():
            if not line.startswith("| AC"):
                continue
            label = line.strip("|").split("|", 1)[0].strip()
            match = re.fullmatch(r"AC(\d+)(?:-AC(\d+))?", label)
            self.assertIsNotNone(match, label)
            start = int(match.group(1))
            end = int(match.group(2) or start)
            covered.update(range(start, end + 1))
        self.assertEqual(expected, covered)
        self.assertIn("screen-reader", evidence)
        self.assertIn("npm test -- stock-list", evidence)

    def test_backend_work_has_an_owning_task(self):
        rel = "implementations/tasks/stock-list/T03-sync-api.md"
        path = self.full / rel
        self.assertTrue(path.is_file(), "sync API and schema work have no owning task")
        text = path.read_text(encoding="utf-8")
        for token in ("Backend lead", "migration 0002", "GET /orders?market_day_id={id}",
                      "GET /orders/day-total?market_day_id={id}", "POST /orders",
                      "PATCH /orders/{id}"):
            with self.subTest(token=token):
                self.assertIn(token, text)
        self.assertIn("T03-sync-api.md", self.read("implementations/01-stock-list.md"))
        self.assertIn("T03", self.section("IMPLEMENTATION_PLAN.md",
                                          "Dependencies & critical path"))

    def test_task_dependencies_are_consistent(self):
        first = self.read("implementations/tasks/stock-list/T01-list-orders.md")
        second = self.read("implementations/tasks/stock-list/T02-add-order.md")
        third_path = self.full / "implementations/tasks/stock-list/T03-sync-api.md"
        self.assertTrue(third_path.is_file())
        third = third_path.read_text(encoding="utf-8")
        self.assertIn("depends-on: [T03]", first)
        self.assertIn("depends-on: [T01, T03]", second)
        self.assertIn("depends-on: []", third)
        self.assertIn("Depends on: T03", self.section(
            "implementations/tasks/stock-list/T01-list-orders.md", "Depends on / blocks"))
        self.assertIn("Depends on: T01 and T03", self.section(
            "implementations/tasks/stock-list/T02-add-order.md", "Depends on / blocks"))
        self.assertIn("Blocks: T01 and T02", self.section(
            "implementations/tasks/stock-list/T03-sync-api.md", "Depends on / blocks"))

if __name__ == "__main__":
    unittest.main()
