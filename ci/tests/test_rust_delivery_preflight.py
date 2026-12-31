"""Offline coverage for Rust delivery preflight image guidance."""

import json
from pathlib import Path
import runpy
import subprocess
import unittest
from unittest.mock import Mock, patch


SCRIPT = Path(__file__).resolve().parents[2] / "scripts/rust-delivery-preflight.py"
PREFLIGHT = runpy.run_path(str(SCRIPT))["preflight"]
HEAD = "a" * 40
PIN = "b" * 40
WORKFLOW = f"env:\n  EMULEBB_BUILD_REF: {PIN}\njobs:\n  optional:\n    env:\n      EMULEBB_BUILD_REF: {PIN}"


class PreparedImageTests(unittest.TestCase):
    def advisory(self, workflow=WORKFLOW, base=PIN, shallow="false"):
        repo = Path("workstream/emulebb-rust")
        manifest = json.dumps({"go": "1.2.3", "npm": "4.5.6", "inputs": {}})
        with patch.object(Path, "read_text", return_value=manifest), patch.dict(PREFLIGHT.__globals__) as scope:
            scope["output"] = Mock(side_effect=["go version go1.2.3", "4.5.6", HEAD, workflow, shallow, base])
            report, problems = PREFLIGHT(repo, "origin", True)
            self.assertEqual(problems, [])
            if scope["output"].call_count == 6:
                scope["output"].assert_called_with(
                    repo.parent / "emulebb-build", "git", "--no-lazy-fetch", "--git-dir=.git",
                    "merge-base", "--all", PIN, "refs/remotes/origin/main",
                )
            return report["preparedImageAdvisory"]

    def test_proposal_is_actionable_and_nonblocking(self):
        result = self.advisory(base="c" * 40)
        self.assertEqual(result["ancestry"], "outside-origin-main")
        self.assertIn(f"build-local-prepared-linux-image --builder-sha {PIN}", result["guidance"])
        self.assertIn(f"check-rust-release-inputs --rust-sha {HEAD} --local-prepared-image-receipt", result["guidance"])
        self.assertIn("After merge", result["guidance"])

    def test_merged_ancestor_does_not_imply_attestation(self):
        self.assertEqual(self.advisory(), {"ancestry": "on-origin-main", "builderSha": PIN})

    def test_missing_or_ambiguous_pin(self):
        for workflow in (OSError(), "jobs:\n  env:\n    EMULEBB_BUILD_REF: " + PIN,
                         WORKFLOW.replace(PIN, "main", 1),
                         WORKFLOW.replace("env:", f"env:\n  EMULEBB_BUILD_REF: {PIN}", 1)):
            with self.subTest(workflow=workflow):
                self.assertEqual(self.advisory(workflow), {"ancestry": "unknown"})

    def test_unavailable_history(self):
        for result in (self.advisory(base=subprocess.CalledProcessError(128, "git")),
                       self.advisory(base=subprocess.CalledProcessError(1, "git")),
                       self.advisory(base="invalid"), self.advisory(shallow="true")):
            self.assertEqual(result, {"ancestry": "unknown", "builderSha": PIN})
