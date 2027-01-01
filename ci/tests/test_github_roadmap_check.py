"""Offline checks for Rust issues and their Project #3 fields."""

import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    roadmap = runpy.run_path(str(SCRIPTS / "github-roadmap-check.py"))
    check_rust_issues = roadmap["check_rust_issues"]

URL = "https://example.org/issues/123"
ISSUE = {"html_url": URL, "title": "RUST-CI-123 - Sample issue", "body": "Sample details"}
ITEM = {"status": "Todo", "product": "emulebb-rust"}


class RoadmapTests(unittest.TestCase):
    def check(self, issue, item):
        errors = []
        check_rust_issues([issue], {URL: item}, errors)
        return errors

    def test_managed_issue_accepts_each_option_without_inferring_type_from_id(self):
        for kind, phase, priority in (
            ("Bug", "Phase 0", "Minor"),
            ("Task", "Phase 1", "Major"),
            ("Feature", "Phase 2", "Critical"),
        ):
            with self.subTest(kind=kind):
                issue = ISSUE | {"type": {"name": kind}}
                item = ITEM | {"phase": phase, "priority": priority}
                self.assertEqual(self.check(issue, item), [])
                nested = ITEM | {"phase": {"name": phase}, "priority": {"name": priority}}
                self.assertEqual(self.check(issue, nested), [])

    def test_missing_and_unknown_fields_are_reported_together(self):
        for issue, item in (
            (ISSUE, ITEM),
            (ISSUE | {"type": None}, ITEM | {"type": "Task", "phase": None, "priority": None}),
            (ISSUE | {"type": {"name": "Other"}}, ITEM | {"phase": "Phase 3", "priority": {"name": "Low"}}),
        ):
            with self.subTest(issue=issue, item=item):
                errors = self.check(issue, item)
                self.assertEqual(len(errors), 3)
                for field in ("Issue Type", "Phase", "Priority"):
                    self.assertTrue(any(URL in error and field in error for error in errors), errors)

    def run_inventory(self, pages, *flags):
        result = subprocess.CompletedProcess(["gh"], 0, stdout=json.dumps(pages))
        item = ITEM | {"phase": "Phase 0", "priority": "Major"}
        main = roadmap["main"]
        with (
            patch.dict(main.__globals__, run_gh=lambda _: result, project_items_by_url=lambda *_: {URL: item}),
            patch.object(sys, "argv", ["github-roadmap-check.py", *flags]),
            patch.object(sys, "stdout", new_callable=io.StringIO) as stdout,
            patch.object(sys, "stderr", new_callable=io.StringIO) as stderr,
        ):
            code = main()
        return code, stdout.getvalue(), stderr.getvalue()

    def test_managed_body_rejects_terminal_truncation_on_any_page(self):
        for fragment in (
            "Warning: truncated output (original token count: 8803)\nTotal output lines: 343\n",
            "before\u20264303 tokens truncated\u2026after",
            "before\u20261 token truncated\u2026after",
        ):
            with self.subTest(fragment=fragment):
                issue = ISSUE | {"number": 123, "type": {"name": "Task"}, "body": "Header\n" + fragment}
                for flags in ((), ("--require-no-open-bugs",)):
                    code, _, error = self.run_inventory([[{"number": 1, "pull_request": {}}], [issue]], *flags)
                    self.assertEqual(code, 1)
                    self.assertIn(f"{URL}: incomplete issue body", error)
                    self.assertNotIn(fragment, error)

    def test_body_check_accepts_prose_and_community_reports(self):
        issue = ISSUE | {"number": 123, "type": {"name": "Task"}}
        for body in ("Conserve tokens. Truncated packets get dropped.", "Restored page\nTotal output lines: 343"):
            self.assertEqual(self.run_inventory([[issue | {"body": body}]])[0], 0)
        report = issue | {"title": "External report", "body": "Terminal example\u20265 tokens truncated\u2026"}
        self.assertEqual(self.run_inventory([[report]])[0], 0)

    def test_stable_includes_bugs_on_later_pages_without_milestones(self):
        pull = {"number": 1, "pull_request": {}}
        bug = ISSUE | {"number": 123, "type": {"name": "Bug"}, "milestone": None}
        pages = [[pull], [bug]]
        self.assertEqual(self.run_inventory(pages)[0], 0)
        code, _, error = self.run_inventory(pages, "--require-no-open-bugs")
        self.assertEqual(code, 1)
        self.assertIn(f"{URL}: open Bug", error)

    def test_stable_uses_native_types_and_preserves_community_intake(self):
        for title, kind, expected in (
            ("RUST-BUG-123 - Reclassified", {"name": "Task"}, 0),
            ("External report", {"name": "Bug"}, 1),
            ("External proposal", None, 0),
            ("External proposal", {}, 1),
        ):
            with self.subTest(title=title, kind=kind):
                issue = ISSUE | {"number": 123, "title": title, "type": kind}
                code, output, _ = self.run_inventory([[issue]], "--require-no-open-bugs")
                self.assertEqual(code, expected)
                self.assertEqual("verified zero" in output, expected == 0)

    def test_incomplete_issue_inventory_cannot_clear_stable(self):
        item = ISSUE | {"number": 123, "title": "Community report"}
        typed = item | {"type": {"name": "Task"}}
        for pages in ([], [None], [[None]], [[item]], [[typed], [typed]]):
            with self.subTest(pages=pages):
                code, output, _ = self.run_inventory(pages, "--require-no-open-bugs")
                self.assertEqual(code, 1)
                self.assertNotIn("verified zero", output)
        self.assertEqual(self.run_inventory([[]], "--require-no-open-bugs")[0], 0)

    def test_community_intake_still_requires_status_and_product(self):
        issue = ISSUE | {"title": "Question about RUST-CI-123"}
        self.assertEqual(self.check(issue, ITEM), [])
        errors = self.check(issue, {"status": "Done", "product": "other"})
        self.assertEqual(len(errors), 2)
        self.assertIn("Todo or In Progress", errors[0])
        self.assertIn("Product", errors[1])
