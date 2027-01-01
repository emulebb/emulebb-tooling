"""Exercise upstream review with synthetic metadata and receipt-backed binaries."""

from datetime import datetime, timedelta, timezone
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
        self.offline = set()
        self.reads = []
        api = patch.object(review, "api", side_effect=self.api)
        api.start()
        self.addCleanup(api.stop)

    def api(self, repo, path, scratch):
        self.assertTrue(scratch.is_relative_to(self.output / "tmp"))
        self.reads.append((repo, path))
        if repo in self.offline:
            raise RuntimeError("private response")
        if path.startswith("/commits?sha="):
            self.assertEqual(path, f"/commits?sha={TIP if repo in review.OFFICIAL.values() else 'trunk'}&per_page=20")
            return [{"sha": sha, "commit": {"message": "Short title\nprivate body"}} for sha in (TIP, OTHER)]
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

    def test_code_references_sample_current_commits_and_proposals_without_native_receipts(self):
        state = json.loads(self.refresh().read_text(encoding="utf-8"))
        self.assertEqual(set(state["sources"]),
                         {"amule", "ed2k-server", "njmule", "ember", "emule-qt", "enode-go", "libtorrent"})
        self.assertEqual(review.CODE_ONLY["enode-go"], "ModderMule/eNode-go")
        self.assertEqual(review.CODE_ONLY["libtorrent"], "arvidn/libtorrent")
        self.assertNotIn("private body", json.dumps(state))
        for name, source in state["sources"].items():
            page = review.triage(state, 10, source=name)
            self.assertEqual([row["revision"] for row in page["recentCommits"]], [TIP, OTHER])
            self.assertEqual(page["staleSources"], {})
            self.assertEqual(source["tip"], TIP)
            if name in review.CODE_ONLY:
                self.assertEqual(page["role"], "code-only")
                self.assertEqual(source["stages"], [])
                self.assertEqual(source["repository"], review.CODE_ONLY[name])
                self.assertTrue(state["candidates"][f"{name}:pulls:1"]["draft"])
                self.assertIn(f"{name}:issues:2", state["pending"])
                self.assertEqual(sum(repo == source["repository"] for repo, _ in self.reads), 6)
                with self.assertRaisesRegex(ValueError, "official references"):
                    review.staged(self.output, name, TIP)

    def test_code_reference_reads_only_the_first_page_and_treats_missing_history_as_stale(self):
        def api(repo, path, scratch):
            if repo == review.CODE_ONLY["ember"] and path.startswith("/commits?"):
                return []
            row = self.api(repo, path, scratch)
            if repo == review.CODE_ONLY["njmule"] and path.startswith("/issues?state=open"):
                self.assertTrue(path.endswith("page=1"))
                return [dict(row[0], number=i) for i in range(1, 101)]
            return row

        with patch.object(review, "api", side_effect=api):
            state = json.loads(self.refresh().read_bytes())
        self.assertIn("njmule:issues:100", state["pending"])
        self.assertEqual(review.triage(state, 10)["staleSources"], {"ember": None})
        del state["sources"]["ember"]
        self.assertIsNone(review.triage(state, 10, source="ember")["observedAt"])

    def test_unavailable_code_source_keeps_previous_evidence_until_recovery(self):
        target = self.refresh()
        old = json.loads(target.read_bytes())
        key = "njmule:pulls:1"
        prior = old["candidates"][key]
        decision = SimpleNamespace(decide=key, observation=prior["observation"], decision="investigate",
                                   reason="Review recovery", proof="Compare timing", issue="")
        review.update(self.output, decision, NOW)
        self.offline = {review.SOURCES["njmule"]}
        self.head = "4" * 40
        with patch.object(review.sys, "stderr") as stderr:
            review.update(self.output, SimpleNamespace(decide=None), NOW + timedelta(days=1))
        self.assertIn("njmule stale", str(stderr.write.call_args_list))
        partial = json.loads(target.read_bytes())
        self.assertNotIn("private response", json.dumps(partial))
        self.assertNotEqual(partial["observedAt"], old["observedAt"])
        self.assertEqual(partial["candidates"]["amule:pulls:1"]["revision"], self.head)
        self.assertEqual(partial["candidates"][key], prior)
        self.assertNotIn(key, partial["pending"])
        page = review.triage(partial, 10, source="njmule")
        self.assertEqual(page["staleSources"], {"njmule": old["observedAt"]})
        self.assertEqual(page["observedAt"], old["observedAt"])
        with self.assertRaisesRegex(ValueError, "Stale reference"):
            review.update(self.output, decision, NOW)
        self.offline.clear()
        review.update(self.output, SimpleNamespace(decide=None), NOW + timedelta(days=2))
        recovered = json.loads(target.read_bytes())
        self.assertIn(key, recovered["pending"])
        self.assertEqual(recovered["decisions"][0]["evidence"], prior)
        self.assertEqual(review.triage(recovered, 10)["staleSources"], {})

    def test_missing_first_sample_is_explicit_and_official_failure_preserves_all_sources(self):
        self.offline = {review.SOURCES["emule-qt"]}
        target = self.refresh()
        old = target.read_bytes()
        page = review.triage(json.loads(old), 10, source="emule-qt")
        self.assertIsNone(page["observedAt"])
        self.assertEqual(page["staleSources"], {"emule-qt": None})
        self.assertEqual(page["items"], [])
        self.offline = {review.SOURCES["ed2k-server"]}
        with self.assertRaises(RuntimeError):
            self.refresh()
        self.assertEqual(target.read_bytes(), old)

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

    def test_reachability_terms_rank_as_protocol_without_promoting_substrings(self):
        state = json.loads(self.refresh().read_bytes())
        for name, term in (("enode-go", "OP_RECHECKFIREWALL"), ("enode-go", "HighID"),
                           ("libtorrent", "UPnP"), ("libtorrent", "port mapping"),
                           ("libtorrent", "PCP"), ("libtorrent", "NAT-PMP"),
                           ("libtorrent", "CGNAT"), ("libtorrent", "hairpinning")):
            with self.subTest(term=term):
                key = f"{name}:issues:1"
                state["candidates"][key]["title"] = term
                items = review.triage(state, 100, source=name)["items"]
                self.assertEqual(next(row["priority"] for row in items if row["candidate"] == key), "protocol")
        self.assertIsNone(review.PROTOCOL.search("international signupnp"))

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
