"""Offline checks for Rust issues and their Project #3 fields."""

from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    check_rust_issues = runpy.run_path(str(SCRIPTS / "github-roadmap-check.py"))["check_rust_issues"]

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

    def test_community_intake_still_requires_status_and_product(self):
        issue = ISSUE | {"title": "Question about RUST-CI-123"}
        self.assertEqual(self.check(issue, ITEM), [])
        errors = self.check(issue, {"status": "Done", "product": "other"})
        self.assertEqual(len(errors), 2)
        self.assertIn("Todo or In Progress", errors[0])
        self.assertIn("Product", errors[1])
