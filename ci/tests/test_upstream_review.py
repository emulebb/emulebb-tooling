"""Exercise official reference review with synthetic metadata and receipt-backed binaries."""

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("review", ROOT / "scripts/upstream-review.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)
TIP, RELEASE, OTHER = "1" * 40, "2" * 40, "3" * 40
NOW = datetime(2026, 2, 1, tzinfo=timezone.utc)


class UpstreamReviewTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.output = Path(temp.name).resolve()
        self.head = OTHER
        self.reads = []
        api = patch.object(review, "api", side_effect=self.api)
        api.start()
        self.addCleanup(api.stop)

    def api(self, repo, path, scratch):
        self.assertTrue(scratch.is_relative_to(self.output / "tmp"))
        self.reads.append((repo, path))
        if path == "":
            return {"full_name": repo, "private": False, "default_branch": "trunk"}
        if path.startswith("/branches?"):
            return [{"name": "trunk", "commit": {"sha": TIP}}, {"name": "proposal", "commit": {"sha": OTHER}}]
        if path.startswith("/releases?"):
            if repo.endswith("ed2k-server"):
                return []
            return [{"draft": False, "prerelease": False, "tag_name": "v1", "published_at": "2026-01-01"}]
        if path == "/commits/refs%2Ftags%2Fv1":
            return {"sha": RELEASE}
        if path == f"/compare/{RELEASE}...{TIP}?per_page=1":
            return {"status": "ahead", "ahead_by": 3, "behind_by": 0}
        if path.startswith(("/issues?", "/pulls?")):
            state = "open" if "state=open" in path else "closed"
            row = {"title": "Negotiation", "state": state, "updated_at": "2026-01-31T00:00:00Z",
                   "number": 1 if state == "open" else 2}
            if path.startswith("/pulls"):
                row.update(head={"sha": self.head, "label": "fork:change"}, draft=state == "open",
                           merged_at=None if state == "open" else row["updated_at"], merge_commit_sha=TIP)
            return [row]
        self.fail(path)

    def refresh(self):
        return review.update(self.output, SimpleNamespace(decide=None), NOW)

    def test_review_separates_release_work_in_progress_and_verified_stages(self):
        data = json.loads(self.refresh().read_text(encoding="utf-8"))
        client = data["sources"]["amule"]
        self.assertEqual(client["tip"], TIP)
        self.assertEqual(client["comparisons"][RELEASE]["ahead"], 3)
        self.assertIsNone(data["sources"]["ed2k-server"]["release"])
        self.assertEqual(client["stages"][0]["status"], "missing")
        self.assertTrue(data["candidates"]["amule:pulls:1"]["draft"])
        self.assertEqual(data["candidates"]["ed2k-server:pulls:2"]["status"], "merged")
        self.assertIn("amule:issues:1", data["pending"])
        self.assertIn("amule:branch:proposal", data["pending"])

    def test_review_decision_reopens_when_fork_head_changes(self):
        target = self.refresh()
        key = "amule:pulls:1"
        first = json.loads(target.read_text(encoding="utf-8"))["candidates"][key]
        decision = SimpleNamespace(decide=key, observation=first["observation"], decision="adopt",
                                   reason="Shared path", proof="Test stock fallback", issue="")
        with self.assertRaisesRegex(ValueError, "issue URL"):
            review.update(self.output, decision, NOW)
        decision.issue = "https://github.com/emulebb/emulebb-rust/issues/1"
        reads = len(self.reads)
        review.update(self.output, decision, NOW)
        self.assertEqual(len(self.reads), reads)
        self.assertNotIn(key, json.loads(self.refresh().read_text(encoding="utf-8"))["pending"])
        self.head = "4" * 40
        changed = json.loads(self.refresh().read_text(encoding="utf-8"))
        self.assertIn(key, changed["pending"])
        self.assertEqual(changed["decisions"][0]["evidence"]["revision"], OTHER)
        with self.assertRaisesRegex(ValueError, "changed candidate"):
            review.update(self.output, decision, NOW)

    def test_triage_preserves_all_candidates_and_ranks_protocol_before_unrelated_work(self):
        state = json.loads(self.refresh().read_text(encoding="utf-8"))
        state["candidates"]["amule:issues:1"]["title"] = "Window layout"
        first = review.triage(state, 3, source="amule")
        rest = review.triage(state, 100, offset=3, source="amule")
        self.assertEqual(len(first["items"]), 3)
        items = first["items"] + rest["items"]
        self.assertEqual(len(items), first["pending"])
        self.assertEqual({item["candidate"] for item in items},
                         {key for key in state["pending"] if key.startswith("amule:")})
        self.assertEqual(items[2]["priority"], "protocol")
        self.assertEqual(next(item["priority"] for item in items if item["candidate"] == "amule:issues:1"), "other")
        self.assertEqual(review.DECISIONS, ("adopt", "investigate", "defer", "reject"))

    def test_abrupt_writer_exit_releases_guard_and_preserves_report(self):
        target = self.refresh()
        prior = target.read_bytes()
        with review.writer_guard(target):
            with self.assertRaises(OSError):
                self.refresh()
        worker = """
import os, runpy, sys
from pathlib import Path
guard = runpy.run_path(sys.argv[1])["writer_guard"]
with guard(Path(sys.argv[2])):
    os._exit(17)
"""
        result = subprocess.run([sys.executable, "-B", "-c", worker, review.__file__, str(target)], timeout=20)
        self.assertEqual(result.returncode, 17)
        self.assertEqual(target.read_bytes(), prior)
        self.refresh()
        self.assertEqual(list(target.parent.iterdir()), [target])

    def test_failed_refresh_preserves_decisions_and_removes_scratch(self):
        target = self.refresh()
        old = target.read_bytes()
        with patch.object(review, "api", return_value={"full_name": "other/other", "private": False}):
            with self.assertRaisesRegex(ValueError, "public upstream"):
                self.refresh()
        self.assertEqual(target.read_bytes(), old)
        self.assertEqual(list(target.parent.iterdir()), [target])
        self.assertEqual(list((self.output / "tmp").iterdir()), [])
        target.with_suffix(".lock").touch()
        with self.assertRaises(FileExistsError):
            self.refresh()
        self.assertEqual(target.read_bytes(), old)

    def test_client_receipt_requires_both_hashes_and_the_official_origin(self):
        folder = self.output / "tools/amule/bin"
        folder.mkdir(parents=True)
        data = {"schema": "emulebb.amule-build/1", "source_url": "https://github.com/amule-org/amule.git",
                "revision": TIP, "target": "x86_64-pc-windows-gnu", "binaries": {}}
        for name in ("amuled.exe", "amulecmd.exe"):
            (folder / name).write_bytes(name.encode())
            data["binaries"][name] = hashlib.sha256(name.encode()).hexdigest()
        receipt = folder / "amule-build.json"
        receipt.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(review.staged(self.output, "amule", TIP)["status"], "current")
        self.assertEqual(review.staged(self.output, "amule", OTHER)["status"], "stale")
        (folder / "amulecmd.exe").write_bytes(b"changed")
        self.assertEqual(review.staged(self.output, "amule", TIP)["status"], "invalid")
        (folder / "amulecmd.exe").write_bytes(b"amulecmd.exe")
        data["source_url"] = "https://github.com/example/other.git"
        receipt.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(review.staged(self.output, "amule", TIP)["status"], "invalid")

    def test_single_transport_stage_requires_matching_transport(self):
        folder = self.output / "tools/amule-linux/quic-only/bin"
        folder.mkdir(parents=True)
        data = {"source_url": "https://github.com/amule-org/amule.git", "schema": "emulebb.amule-build/1",
                "target": "x86_64-unknown-linux-musl", "revision": TIP, "binaries": {}, "singleTransport": "quic"}
        for name in ("amuled", "amulecmd"):
            (folder / name).write_bytes(name.encode())
            data["binaries"][name] = hashlib.sha256(name.encode()).hexdigest()
        receipt = folder / "amule-build.json"
        receipt.write_text(json.dumps(data))
        self.assertEqual(review.staged(self.output, "amule", TIP, linux=True, only="quic")["status"], "current")
        data["singleTransport"] = "utp"
        receipt.write_text(json.dumps(data))
        self.assertEqual(review.staged(self.output, "amule", TIP, linux=True, only="quic")["status"], "invalid")

    def test_server_receipt_must_match_source_and_upstream(self):
        folder = self.output / "tools/ed2k-server"
        (folder / "bin").mkdir(parents=True)
        (folder / "bin/ed2k-server").write_bytes(b"server")
        url = "https://github.com/andrey23127/ed2k-server.git"
        data = {"schema": "emulebb.ed2k-server-managed-build/1", "sourceRevision": TIP, "upstreamTip": TIP,
                "builderRevision": OTHER, "sourceUrl": url, "upstreamUrl": url, "target": "x86_64-unknown-linux-gnu",
                "binary": "bin/ed2k-server", "sha256": hashlib.sha256(b"server").hexdigest()}
        receipt = folder / "build-receipt.json"
        receipt.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(review.staged(self.output, "ed2k-server", TIP)["status"], "current")
        data["upstreamTip"] = OTHER
        receipt.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(review.staged(self.output, "ed2k-server", TIP)["status"], "invalid")

    def test_publishing_does_not_replace_a_shared_report(self):
        report = self.output / "review.json"
        report.write_text("prior")
        alias = self.output / "shared"
        alias.hardlink_to(report)
        staged = self.output / "staged"
        staged.write_text("new")
        with self.assertRaises(ValueError):
            review.publish(staged, report)
        self.assertEqual(alias.read_text(), "prior")

    def test_pagination_covers_updated_work_and_stops_at_cutoff(self):
        row = {"updated_at": "2026-01-31"}
        read = unittest.mock.Mock(side_effect=[[row] * 100, [row, {"updated_at": "2025-02-01"}]])
        self.assertEqual(len(list(review.pages(read, "/issues?state=closed", "2026-01-01"))), 101)
        self.assertEqual(read.call_args.args[0], "/issues?state=closed&per_page=100&page=2")


class TransportTests(unittest.TestCase):
    def test_only_public_get_and_no_raw_error_echo(self):
        result = subprocess.CompletedProcess([], 1, b"private response", b"private error")
        with patch.object(review.subprocess, "run", return_value=result) as invoke:
            with self.assertRaises(RuntimeError) as caught:
                review.api(review.SOURCES["amule"], "", ROOT)
        self.assertNotIn("private", str(caught.exception))
        self.assertEqual(invoke.call_args.args[0], ["gh", "api", "--hostname", "github.com", "--method",
                                                   "GET", "repos/amule-org/amule"])
