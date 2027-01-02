"""Offline cases for the Rust release status command."""

from __future__ import annotations

import base64
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import runpy
import subprocess
import unittest
from unittest.mock import Mock, patch


REPORT = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/rust-release-readiness.py"))
REPO = REPORT["REPO"]
SHA = "a" * 40
STAMP = "2026-12-22T10:30:00Z"
PRIVATE = "untrusted-path-or-token-marker"


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.head = SHA
        self.scope = f"[0.1.1 milestone](https://github.com/{REPO}/milestone/7)"
        self.version = "0.1.1"
        self.run = {"id": 12, "run_attempt": 3, "status": "in_progress", "conclusion": None, "updated_at": STAMP,
                    "repository": {"full_name": REPO}, "head_repository": {"full_name": REPO},
                    "head_branch": "main", "head_sha": SHA, "path": ".github/workflows/release.yml"}
        self.jobs = [
            {"id": 39, "run_id": 12, "run_attempt": 2, "name": PRIVATE, "conclusion": "success"},
            {"id": 42, "run_id": 12, "run_attempt": 3, "name": "OpenBSD-arm64 / " + PRIVATE, "status": "in_progress"},
            {"id": 44, "run_id": 12, "run_attempt": 3, "name": "IBM Z / " + PRIVATE, "conclusion": "failure"},
        ]
        self.issue = {"number": 7, "state": "open", "milestone": {"number": 7}, "updated_at": STAMP,
                      "issue_dependencies_summary": {"blocked_by": 1}, "body": PRIVATE, "title": PRIVATE}
        self.dependencies = [{"number": 83, "state": "open", "repository_url": "https://api.github.com/repos/" + REPO}]
        self.followup = {}
        self.reads = 0
        self.annotations = {}
        self.history = []
        # Patch the shared transport so the tests exercise the real GET-only readers.
        namespace = REPORT["ACTIONS"]["read_api"].__globals__
        self.enterContext(patch.dict(namespace, {"run_gh": self.transport}))

    def transport(self, arguments, **_):
        self.assertEqual(arguments[:3], ["api", "--method", "GET"])
        endpoint = arguments[-1]
        root = f"repos/{REPO}"
        if endpoint == root + "/milestones/7":
            return {"number": 7, "title": "0.1.1"}
        if endpoint.endswith("/git/ref/heads/main"):
            return {"ref": "refs/heads/main", "object": {"sha": self.head if endpoint.startswith(root) else "c" * 40}}
        if "/contents/" in endpoint:
            path = endpoint.split("/contents/")[1].split("?ref=")[0]
            body = self.scope if path == REPORT["SCOPE"] else f'[workspace.package]\nversion="{self.version}"'
            return {"encoding": "base64", "content": base64.b64encode(body.encode()).decode(), "path": path}
        if endpoint.startswith(root + "/issues?"):
            return [[{"pull_request": {}}], [self.issue]]
        if endpoint.startswith(root + "/issues/7/dependencies/blocked_by?"):
            return [self.dependencies]
        if endpoint == root + "/actions/runs/12":
            self.reads += 1
            return self.run | (self.followup if self.reads > 1 else {})
        if endpoint.startswith(root + "/actions/runs/12/attempts/3/jobs?"):
            return [{"jobs": self.jobs[:1]}, {"jobs": self.jobs[1:]}]
        if endpoint.startswith(root + "/check-runs/") and endpoint.endswith("/annotations?per_page=100"):
            return [self.annotations[int(endpoint.split("/")[-2])]]
        if endpoint.startswith(root + "/actions/runs/12/jobs?filter=all&"):
            return [{"jobs": self.history}]
        self.fail(endpoint)

    def report(self, attempt=3):
        return REPORT["digest"](7, SHA, 12, attempt)

    def test_mixed_attempts_and_blockers_have_links_but_no_untrusted_text(self):
        report = self.report()
        self.assertTrue(report["matchesRequestedMainAttempt"])
        self.assertEqual(report["warnings"], [])
        self.assertEqual(report["jobs"], {"success": 1, "in_progress": 1, "failure": 1})
        self.assertEqual(report["issues"][0]["blockedBy"], [83])
        self.assertEqual(len(report["issues"]), 1)
        markdown = REPORT["markdown"](report)
        self.assertIn("issues/83", markdown)
        self.assertIn("actions/runs/12/job/42", markdown)
        self.assertIn("OpenBSD-arm64", markdown)
        self.assertIn("does not authorize publication", markdown)
        self.assertNotIn(PRIVATE, markdown + json.dumps(report))

    def test_android_guests_are_distinct_and_timing_uses_job_timestamps(self):
        job = self.jobs[-1] | {"created_at": STAMP, "started_at": "2026-12-22T10:30:02Z",
                               "completed_at": "2026-12-22T10:43:51Z", "status": "completed"}
        self.jobs = [job | {"id": api, "name": f"Android application runtime (apk{api})"} for api in (33, 36)]
        self.jobs.append(job | {"id": 37, "name": "Android application runtime (apk37) " + PRIVATE})
        report = self.report()
        self.assertEqual([row["platform"] for row in report["attention"]], ["Android API 33", "Android API 36", "Android"])
        self.assertEqual(report["attention"][0]["executionSeconds"], 829)
        self.assertEqual(report["attention"][0]["queueSeconds"], 2)
        summary = REPORT["markdown"](report)
        self.assertIn("Android API 33", summary)
        self.assertIn("Android API 36", summary)
        self.assertIn("queue 2s", summary)
        self.assertIn("execution 829s", summary)
        self.assertNotIn(PRIVATE, summary)

    def test_android_proof_loss_remains_a_failure_with_execution_time(self):
        self.jobs = [self.jobs[-1] | {
            "name": "Android application runtime (apk32)", "runner_id": 11, "status": "completed",
            "check_run_url": f"https://api.github.com/repos/{REPO}/check-runs/44",
            "created_at": STAMP, "started_at": STAMP, "completed_at": "2026-12-22T10:45:01Z",
            "steps": [{"name": PRIVATE, "status": "in_progress", "conclusion": None}],
        }]
        self.annotations[44] = [{"annotation_level": "failure",
                                 "message": REPORT["ACTIONS"]["HOSTED_RUNNER_COMMUNICATION_LOSS"]}]
        report = self.report()
        self.assertEqual(report["jobs"], {"failure": 1})
        self.assertEqual(report["attention"][0]["kind"], "hosted-runner-communication-loss")
        self.assertEqual(report["attention"][0]["executionSeconds"], 901)
        self.assertIn("hosted-runner-communication-loss", REPORT["markdown"](report))
        self.assertNotIn(PRIVATE, json.dumps(report))

    def test_unassigned_runner_requires_an_explicit_failure_annotation(self):
        self.jobs = [self.jobs[-1] | {"name": "macos-ARM64 package", "conclusion": "cancelled",
                                     "created_at": STAMP, "started_at": STAMP, "completed_at": "2026-12-22T10:45:01Z"}]
        self.annotations[44] = [{"annotation_level": "failure", "message": PRIVATE}]
        report = self.report()
        self.assertEqual(report["attention"][0]["kind"], "unknown")
        self.assertNotIn(PRIVATE, json.dumps(report))
        self.annotations[44].append({"annotation_level": "failure",
                                     "message": REPORT["ACTIONS"]["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]})
        confirmed = self.report()
        self.assertIn("hosted-runner-assignment", REPORT["markdown"](confirmed))
        self.assertEqual(confirmed["attention"][0]["queueSeconds"], 901)
        self.assertEqual(confirmed["attention"][0]["executionSeconds"], 0)

    def test_failed_workflow_preserves_successful_native_publication(self):
        self.run.update(status="completed", conclusion="failure")
        interrupted = self.jobs[-1] | {"name": PRIVATE + " / macos-universal2", "conclusion": "cancelled"}
        self.annotations[interrupted["id"]] = [{"annotation_level": "failure",
                                                "message": REPORT["ACTIONS"]["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]}]
        published = self.jobs[0] | {"name": "Publish verified native release assets"}
        for current in (True, False):
            with self.subTest(current=current):
                self.jobs = [interrupted, published] if current else [interrupted]
                self.history = [] if current else [published]
                report = self.report()
                self.assertEqual(report["runState"], "failure")
                summary = REPORT["markdown"](report)
                self.assertIn("macos-universal2", summary)
                self.assertIn("Retry unavailable", summary)
                self.assertNotIn(PRIVATE, summary)
        self.history = []
        self.assertNotIn("Retry unavailable", REPORT["markdown"](self.report()))

    def test_copied_cancellation_reuses_only_unambiguous_assignment_evidence(self):
        original = self.jobs[-1] | {"id": 45, "name": "macos-ARM64 package", "conclusion": "cancelled",
                                    "run_attempt": 2, "head_sha": SHA, "created_at": STAMP,
                                    "completed_at": "2026-12-22T10:42:51Z"}
        self.jobs = [original | {"id": 46, "run_attempt": 3, "created_at": "2026-12-22T11:00:01Z"}]
        self.history = [original]
        self.annotations = {45: [{"annotation_level": "failure",
                                  "message": REPORT["ACTIONS"]["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]}], 46: []}
        report = self.report()
        self.assertEqual(report["attention"][0]["kind"], "hosted-runner-assignment")
        self.assertIsNone(report["attention"][0]["queueSeconds"])
        self.assertEqual(report["attention"][0]["executionSeconds"], 0)
        self.assertIn("reused", REPORT["markdown"](report))
        self.history.append(original | {"id": 47})
        self.assertEqual(self.report()["attention"][0]["kind"], "unknown")

    def test_superseded_green_attempt_and_different_main_are_visible(self):
        self.run.update(status="completed", conclusion="success")
        self.jobs = self.jobs[:1]
        self.head = "b" * 40
        self.run["head_branch"] = PRIVATE
        report = self.report(attempt=2)
        self.assertFalse(report["matchesRequestedMainAttempt"])
        self.assertEqual(report["runState"], "success")
        self.assertEqual(len(report["warnings"]), 3)
        self.assertNotIn(PRIVATE, json.dumps(report))

    def test_changed_run_during_inventory_requires_a_fresh_read(self):
        self.followup = {"run_attempt": 4}
        report = self.report()
        self.assertFalse(report["matchesRequestedMainAttempt"])
        self.assertIn("changed during", report["warnings"][0])

    def test_unknown_scope_version_and_dependency_data_are_preserved(self):
        self.scope = ""
        self.version = "0.1.2"
        self.issue.pop("issue_dependencies_summary")
        self.jobs = []
        report = self.report()
        self.assertEqual(len(report["warnings"]), 4)
        self.assertIsNone(report["issues"][0]["blockerCount"])

    def test_external_dependency_is_reported_without_fabricating_a_local_link(self):
        self.dependencies[0]["repository_url"] = PRIVATE
        report = self.report()
        self.assertEqual(report["issues"][0]["blockedBy"], [])
        self.assertIn("external", report["warnings"][0])
        self.assertNotIn(PRIVATE, json.dumps(report))

    def test_unrelated_runs_and_invalid_job_lists_are_rejected(self):
        for field, value in (("id", 32), ("path", ".github/workflows/ci.yml"), ("head_repository", {"full_name": PRIVATE})):
            with self.subTest(field=field), patch.dict(self.run, {field: value}), self.assertRaises(ValueError):
                self.report()
        self.jobs.append(self.jobs[0])
        with self.assertRaisesRegex(ValueError, "Repeated job"):
            self.report()

    def test_failed_read_omits_remote_error_details(self):
        command = REPORT["main"]
        args = ["readiness", "--source-sha", SHA, "--run", "12", "--attempt", "3", "--milestone", "7"]
        for exc in (RuntimeError(PRIVATE), subprocess.TimeoutExpired(PRIVATE, 1)):
            with patch("sys.argv", args), patch.dict(command.__globals__, {"digest": Mock(side_effect=exc)}), \
                    redirect_stderr(io.StringIO()) as diagnostic, redirect_stdout(io.StringIO()) as output:
                self.assertEqual(command(), 2)
                self.assertIn("Readiness unknown", diagnostic.getvalue())
                self.assertNotIn(PRIVATE, diagnostic.getvalue())
                self.assertEqual(output.getvalue(), "")
