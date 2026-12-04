import json
import runpy
import unittest
from argparse import Namespace
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch


WATCHER = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/gh-actions-status.py"))


class TestAttemptTiming(unittest.TestCase):
    def test_distinguishes_copied_records_from_jobs_that_ran_again(self):
        now = datetime.fromisoformat("2026-11-25T01:30:00Z")
        job = {"name": "APK runtime", "status": "completed", "conclusion": "success",
               "created_at": "2026-11-25T00:57:40Z", "started_at": "2026-11-25T00:57:42Z",
               "completed_at": "2026-11-25T01:27:16Z", "run_attempt": 2}
        prior = {job["name"]}
        observe = WATCHER["job_timing"]
        self.assertEqual(observe(job, prior, now), ("rerun", 2, 1774))
        self.assertEqual(observe(job, set(), now), ("new", 2, 1774))
        copied = {**job, "started_at": "2026-11-25T00:28:39Z", "completed_at": "2026-11-25T00:55:55Z"}
        self.assertEqual(observe(copied, prior, now), ("reused", None, 1636))
        self.assertEqual(observe({**job, "conclusion": "skipped"}, prior, now), ("skipped", None, None))
        queued = {**job, "status": "queued", "conclusion": None, "completed_at": None}
        self.assertEqual(observe(queued, prior, now), ("rerun", 1940, None))


class TestRecovery(unittest.TestCase):
    def test_ambiguous_retry_only_observes_the_run_after_one_request(self):
        retry = WATCHER["retry_job"]
        run = {"run_attempt": 1, "status": "completed", "html_url": "example"}
        request = Mock(side_effect=RuntimeError("HTTP 500"))
        read = Mock(side_effect=[run, {**run, "status": "queued"}])
        job = {"id": 3, "run_attempt": 1, "conclusion": "failure"}
        with patch.dict(retry.__globals__, {"run_gh": request, "read_run": read,
                                           "read_attempt_jobs": Mock(return_value=[job])}):
            retry("emulebb/emulebb-rust", 2, 1, 3)
        self.assertEqual(read.call_count, 2)
        self.assertEqual(request.call_count, 1)

    def test_unresolved_dispatch_is_not_submitted_twice(self):
        dispatch = WATCHER["dispatch_diagnostic"]
        attempts = []

        def gh(args, **kwargs):
            if "POST" in args:
                attempts.append(args)
                raise RuntimeError("HTTP 500")
            return {"workflow_runs": []}

        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {
            "run_gh": gh, "resolve_snapshot": lambda path: Path(directory) / path,
        }):
            inputs = ["run_id=1", "attempt=1", "source_sha=test", "artifact_name=test",
                      "artifact_sha256=test", "harness_sha=test"]
            for detail in ("acceptance is unresolved", "was already attempted"):
                with self.assertRaisesRegex(RuntimeError, detail):
                    dispatch("emulebb/emulebb-rust", "a" * 32, inputs)
        self.assertEqual(len(attempts), 1)

    def test_successful_rerun_preserves_the_failed_stage_from_attempt_one(self):
        run = {"id": 4, "status": "completed", "conclusion": "success", "run_attempt": 2}
        retry = {"id": 12, "name": "APK runtime", "status": "completed", "conclusion": "success"}
        first = {**retry, "id": 11, "conclusion": "failure", "run_attempt": 1,
                 "steps": [{"name": "Validate APK", "conclusion": "failure"}]}
        with TemporaryDirectory() as directory:
            target = Path(directory) / "attempt.json"
            WATCHER["report_attempt"](run, [retry], {}, [first], target)
            receipt = json.loads(target.read_bytes())
        self.assertEqual(receipt["rerunJobs"], ["APK runtime"])
        self.assertEqual(receipt["earlierFailures"][0]["attempt"], 1)
        self.assertEqual(receipt["earlierFailures"][0]["failedSteps"], ["Validate APK"])


class TestValidationDispatch(unittest.TestCase):
    repo = "emulebb/emulebb-rust"
    sha = "a" * 40
    ref = "fix/topic"

    def options(self, **overrides):
        return Namespace(**({"ref": self.ref, "source_sha": self.sha, "dispatch_ci": "linux-rest",
                             "dispatch_rest_replay": None, "dispatch_soak": None, "producer_source_sha": None,
                             "input": []} | overrides))

    def branch(self, sha=None):
        return {"ref": f"refs/heads/{self.ref}", "object": {"sha": sha or self.sha}}

    def run_record(self, **overrides):
        return {"id": 42, "head_sha": self.sha, "head_branch": self.ref, "event": "workflow_dispatch",
                "path": ".github/workflows/ci.yml", "head_repository": {"full_name": self.repo}} | overrides

    def test_ci_records_the_verified_run_returned_by_the_dispatch_endpoint(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        gh = Mock(side_effect=[self.branch(), {"workflow_run_id": 42}, self.run_record()])
        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}):
            receipt = Path(directory) / "dispatch.json"
            dispatch(self.repo, self.options(), receipt)
            evidence = json.loads(receipt.read_bytes())
        preflight, submit, read = [call.args[0] for call in gh.call_args_list]
        self.assertEqual(preflight, ["api", f"repos/{self.repo}/git/ref/heads/{self.ref}"])
        self.assertIn(f"repos/{self.repo}/actions/workflows/ci.yml/dispatches", submit)
        self.assertIn(f"inputs[expected_source_sha]={self.sha}", submit)
        self.assertIn("inputs[lane]=linux-rest", submit)
        self.assertEqual(read, ["api", f"repos/{self.repo}/actions/runs/42"])
        self.assertEqual(evidence["status"], "verified")
        self.assertEqual(evidence["runId"], 42)
        self.assertEqual(evidence["sourceSha"], self.sha)
        self.assertEqual(evidence["observedSourceSha"], self.sha)

    def test_changed_remote_head_prevents_dispatch(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        gh = Mock(return_value=self.branch("b" * 40))
        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}):
            receipt = Path(directory) / "dispatch.json"
            with self.assertRaisesRegex(RuntimeError, "no dispatch was sent"):
                dispatch(self.repo, self.options(), receipt)
            self.assertFalse(receipt.exists())
        gh.assert_called_once()

    def test_branch_race_after_dispatch_retains_unaccepted_run_identity(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        wrong_sha = "b" * 40
        gh = Mock(side_effect=[self.branch(), {"workflow_run_id": 42}, self.run_record(head_sha=wrong_sha)])
        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}):
            receipt = Path(directory) / "dispatch.json"
            with self.assertRaisesRegex(RuntimeError, "identity did not match"):
                dispatch(self.repo, self.options(), receipt)
            evidence = json.loads(receipt.read_bytes())
        self.assertEqual(evidence["status"], "identity-mismatch")
        self.assertEqual(evidence["runId"], 42)
        self.assertEqual(evidence["observedSourceSha"], wrong_sha)

    def test_ambiguous_dispatch_preserves_receipt_and_custom_path_prevents_duplicate(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        gh = Mock(side_effect=[self.branch(), RuntimeError("HTTP 500"), self.branch()])
        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}):
            receipt = Path(directory) / "dispatch.json"
            with self.assertRaisesRegex(RuntimeError, "acceptance is unresolved"):
                dispatch(self.repo, self.options(), receipt)
            with self.assertRaisesRegex(RuntimeError, "receipt already exists"):
                dispatch(self.repo, self.options(), receipt)
            evidence = json.loads(receipt.read_bytes())
        self.assertEqual(evidence["status"], "acceptance-unresolved")
        self.assertEqual(sum("POST" in call.args[0] for call in gh.call_args_list), 1)

    def test_replay_accepts_an_exact_producer_record(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        arguments = ["producer_run_id=10", "producer_attempt=2", "producer_artifact_id=17",
                     f"producer_artifact_sha256={'c' * 64}"]
        for producer_sha in (None, "b" * 40):
            with self.subTest(producer_sha=producer_sha):
                gh = Mock(side_effect=[self.branch(), {"workflow_run_id": 42}, self.run_record()])
                with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}):
                    receipt = Path(directory) / "dispatch.json"
                    dispatch(self.repo, self.options(dispatch_ci=None, dispatch_rest_replay="category-reopen",
                                                     input=arguments, producer_source_sha=producer_sha), receipt)
                    evidence = json.loads(receipt.read_bytes())
                submit = gh.call_args_list[1].args[0]
                self.assertIn(f"repos/{self.repo}/actions/workflows/ci.yml/dispatches", submit)
                self.assertIn("inputs[lane]=rest-replay", submit)
                self.assertIn("inputs[scope]=category-reopen", submit)
                self.assertIn(f"inputs[source_sha]={producer_sha or self.sha}", submit)
                self.assertIn(f"inputs[expected_source_sha]={self.sha}", submit)
                self.assertIn("inputs[producer_artifact_id]=17", submit)
                self.assertEqual(evidence["status"], "verified")
                self.assertEqual(evidence["observedSourceSha"], self.sha)
                self.assertEqual(evidence["inputs"]["source_sha"], producer_sha or self.sha)

    def test_replay_rejects_short_producer_sha_before_network_requests(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        gh = Mock()
        with patch.dict(dispatch.__globals__, {"run_gh": gh}):
            with self.assertRaisesRegex(RuntimeError, "--producer-source-sha requires a full lowercase SHA"):
                dispatch(self.repo, self.options(dispatch_ci=None, dispatch_rest_replay="category-reopen",
                                                 producer_source_sha="b" * 8), None)
        gh.assert_not_called()

    def test_soak_dispatch_passes_only_the_allowlisted_tier_and_source(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        gh = Mock(side_effect=[self.branch(), {"workflow_run_id": 42}, self.run_record()])
        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}):
            dispatch(self.repo, self.options(dispatch_ci=None, dispatch_soak="50000"), Path(directory) / "dispatch.json")
        submit = gh.call_args_list[1].args[0]
        self.assertIn(f"repos/{self.repo}/actions/workflows/ci.yml/dispatches", submit)
        self.assertEqual([arg for arg in submit if arg.startswith("inputs[")],
                         ["inputs[lane]=persistence-qualification", "inputs[library_files]=50000",
                          f"inputs[expected_source_sha]={self.sha}"])


class TestNightlyPhases(unittest.TestCase):
    def test_pr_candidate_requires_current_head_assembly_and_unpublished_artifact(self):
        verify = WATCHER["verify_pr_candidate"]
        repo = "emulebb/emulebb-rust"
        branch = "chore/release"
        sha = "a" * 40
        pr = {"state": "open", "draft": False, "head": {"sha": sha, "ref": branch, "repo": {"full_name": repo}},
              "base": {"sha": "d" * 40, "ref": "main", "repo": {"full_name": repo}}}
        run = {"id": 123, "path": ".github/workflows/nightly.yml", "event": "workflow_dispatch",
               "head_branch": branch, "head_sha": sha, "head_repository": {"full_name": repo},
               "status": "completed", "conclusion": "success", "html_url": "https://example.com"}
        assembly = {"name": "Assemble verified application, native and container candidate",
                    "status": "completed", "conclusion": "success"}
        publish = [{"name": name, "status": "completed", "conclusion": "skipped"}
                   for name in WATCHER["NIGHTLY_PUBLICATION_JOBS"]]
        asset = {"name": "emulebb-rust-release-candidate", "expired": False, "digest": "sha256:" + "b" * 64}
        base_asset = {**asset, "name": "emulebb-rust-base-candidate"}
        seal = {**assembly, "name": WATCHER["NIGHTLY_SEAL_JOB"]}
        cases = [
            (run, [assembly, *publish], [asset], None),
            (run, [assembly, seal, *publish], [base_asset, asset], None),
            (run, [assembly, {**seal, "conclusion": "skipped"}, *publish], [base_asset, asset], "publication skipped"),
            (run, [assembly, *publish], [base_asset, asset], "same-run candidate seal"),
            ({**run, "head_sha": "c" * 40}, [assembly, *publish], [asset], "exact same-repository head"),
            (run, [assembly, *publish[1:]], [asset], "publication skipped"),
            (run, [assembly, *[{**job, "conclusion": "success"} for job in publish]], [asset], "publication skipped"),
            (run, [assembly, *publish], [{**asset, "expired": True}], "retained candidate artifact"),
        ]
        for selected, jobs, assets, error in cases:
            with self.subTest(error=error), patch.dict(verify.__globals__, {
                "run_gh": Mock(side_effect=[pr, {"merge_base_commit": {"sha": pr["base"]["sha"]}},
                                            [{"artifacts": assets}]]),
            }):
                if error:
                    with self.assertRaisesRegex(RuntimeError, error):
                        verify(repo, 17, selected, jobs)
                else:
                    verify(repo, 17, selected, jobs)

    def test_build_only_and_publication_jobs_have_distinct_statuses(self):
        run = {"path": ".github/workflows/nightly.yml"}
        assemble = {"name": "Build and optionally publish nightly / Assemble verified application, native and container candidate",
                    "status": "completed", "conclusion": "success"}
        observe = WATCHER["nightly_phases"]
        self.assertEqual(observe(run, [assemble]), {
            "qualification": "success", "publication": "not-run", "distribution": "not-run",
        })
        publish = [{**assemble, "name": f"Build and optionally publish nightly / {name}"}
                   for name in WATCHER["NIGHTLY_PUBLICATION_JOBS"]]
        distribution = {**assemble, "name": "Build optional distribution candidates / Debian",
                        "steps": [{"name": "Validate package", "conclusion": "failure"}]}
        self.assertEqual(observe(run, [assemble, *publish, distribution]), {
            "qualification": "success", "publication": "jobs-passed", "distribution": "failed",
        })
        seal = {**assemble, "name": WATCHER["NIGHTLY_SEAL_JOB"]}
        self.assertEqual(observe(run, [assemble, seal, *publish]), {
            "qualification": "success", "publication": "jobs-passed", "distribution": "passed",
        })
