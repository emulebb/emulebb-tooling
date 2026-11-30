import json
import runpy
import unittest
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
        cases = [
            (run, [assembly, *publish], [asset], None),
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
