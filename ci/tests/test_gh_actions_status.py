import json
import runpy
import unittest
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
from io import StringIO
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch


WATCHER = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/gh-actions-status.py"))


class TestAttemptTiming(unittest.TestCase):
    def test_unchanged_active_polls_refresh_snapshot_without_repeating_transitions(self):
        start = "2026-11-25T01:00:00Z"
        run = {"id": 9, "run_attempt": 1, "status": "in_progress", "run_started_at": start}
        active = {
            "id": 31, "name": "Package OpenBSD ARM64", "run_attempt": 1,
            "status": "in_progress", "created_at": start, "started_at": start,
            "steps": [{"name": "Compile native package", "status": "in_progress"}],
        }
        cancelled = {
            "id": 32, "name": "Package macOS ARM64", "run_attempt": 1,
            "status": "completed", "conclusion": "cancelled", "created_at": start,
        }
        observations = []
        main = WATCHER["main"]
        read_run = Mock(return_value=run)
        jobs = [active, cancelled]
        read_jobs = Mock(side_effect=[jobs, jobs, RuntimeError("invalid job inventory")])
        read_previous = Mock(return_value=[])
        read_annotations = Mock(return_value=[[{
            "annotation_level": "failure", "message": WATCHER["HOSTED_RUNNER_ASSIGNMENT_FAILURE"],
        }]])

        class PollClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime.fromisoformat(start) + timedelta(minutes=1 + len(observations))

        with TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            argv = ["gh-actions-status.py", "--run", "9", "--repo", "example/repo", "--snapshot", str(target)]
            with (patch("sys.argv", argv), patch.dict(main.__globals__, {
                "datetime": PollClock,
                "resolve_snapshot": Mock(return_value=target),
                "read_run": read_run,
                "read_attempt_jobs": read_jobs,
                "previous_jobs": read_previous,
                "read_api": read_annotations,
            }), patch("time.sleep", side_effect=lambda _: observations.append(target.read_bytes())),
                  redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr):
                self.assertEqual(main(), 2)
            self.assertEqual(target.read_bytes(), observations[1])

        for index, raw in enumerate(observations, start=1):
            snapshot = json.loads(raw)
            self.assertEqual(snapshot["observedAt"], f"2026-11-25T01:0{index}:00+00:00")
            self.assertEqual(snapshot["elapsedSeconds"], index * 60)
            self.assertEqual(snapshot["maxExecutionSeconds"], index * 60)
            self.assertEqual(snapshot["jobs"][0]["elapsedSeconds"], index * 60)
            self.assertEqual(snapshot["jobs"][1]["failureKind"], "hosted-runner-assignment")
        self.assertEqual(len(stdout.getvalue().splitlines()), 3)
        self.assertIn("active=Compile native package", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "error: invalid job inventory\n")
        self.assertEqual(read_run.call_count, 3)
        self.assertEqual(read_jobs.call_count, 3)
        read_previous.assert_called_once()
        read_annotations.assert_called_once_with("repos/example/repo/check-runs/32/annotations?per_page=100",
                                                paginate=True)

    def test_paginated_job_read_recovers_from_a_transient_gateway_failure(self):
        run = {"id": 49496692130, "run_attempt": 2}
        job = {"id": 319, "run_id": run["id"], "run_attempt": 2, "name": "Required CI", "conclusion": "failure"}
        earlier = {**job, "id": 320, "run_attempt": 1, "name": "Reused package", "conclusion": "success"}
        response = [
            CompletedProcess([], 1, stdout='{"message":"Bad Gateway"}', stderr="gh: Bad Gateway (HTTP 502)"),
            CompletedProcess([], 0, stdout=json.dumps([{"jobs": [job]}, {"jobs": [earlier]}]), stderr=""),
        ]
        with (patch("subprocess.run", side_effect=response) as gh, patch("time.sleep") as sleep,
              redirect_stderr(StringIO()) as diagnostics):
            self.assertEqual(WATCHER["read_attempt_jobs"]("emulebb/emulebb-rust", run), [job, earlier])
        endpoint = f"repos/emulebb/emulebb-rust/actions/runs/{run['id']}/attempts/2/jobs?per_page=30"
        self.assertEqual([call.args[0] for call in gh.call_args_list],
                         [["gh", "api", "--method", "GET", "--paginate", "--slurp", endpoint]] * 2)
        sleep.assert_called_once_with(2)
        self.assertIn(f"read {endpoint} returned HTTP 502", diagnostics.getvalue())

    def test_rest_query_retries_are_bounded_and_require_gateway_status(self):
        for status, attempts in ((503, 3), (504, 3), (403, 1), (404, 1), (429, 1), (500, 1)):
            with self.subTest(status=status):
                response = CompletedProcess([], 1, stdout='{"message":"Error"}', stderr=f"gh: Error (HTTP {status})")
                with (patch("subprocess.run", return_value=response) as gh, patch("time.sleep") as sleep,
                      redirect_stderr(StringIO()), self.assertRaises(WATCHER["GhApiError"]) as failure):
                    WATCHER["read_api"]("repos/example/repo/actions/runs/9")
                self.assertEqual(failure.exception.http_status, status)
                self.assertEqual(gh.call_count, attempts)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5][:attempts - 1])

    def test_rest_contract_preflight_is_a_source_check(self):
        self.assertEqual(WATCHER["failure_kind"]({
            "conclusion": "failure",
            "steps": [{"name": "Check pinned REST contract before native tool setup", "conclusion": "failure"}],
        }), "source-check")

    def test_fail_fast_exits_before_parallel_jobs_finish(self):
        start = "2026-11-25T01:00:00Z"
        run = {"id": 9, "run_attempt": 2, "status": "in_progress", "run_started_at": start}
        failed = {
            "id": 31, "name": "Verify archive inputs", "run_attempt": 2,
            "status": "completed", "conclusion": "failure", "created_at": start,
            "started_at": start, "completed_at": "2026-11-25T01:01:30Z",
        }
        active = {
            "id": 32, "name": "Qualify parallel target", "run_attempt": 2,
            "status": "in_progress", "conclusion": None, "created_at": start,
        }
        copied = {**failed, "started_at": "2026-11-25T00:40:00Z",
                  "completed_at": "2026-11-25T00:42:00Z"}
        main = WATCHER["main"]
        for job, fail_fast, expected in ((failed, True, 1), (failed, False, 8), (copied, True, 8)):
            with self.subTest(job=job, fail_fast=fail_fast):
                argv = ["gh-actions-status.py", "--run", "9", "--repo", "example/repo", "--once"]
                if fail_fast:
                    argv.append("--fail-fast")
                with patch("sys.argv", argv), patch.dict(main.__globals__, {
                    "read_run": Mock(return_value=run),
                    "read_attempt_jobs": Mock(return_value=[job, active]),
                    "previous_jobs": Mock(return_value=[]),
                }), redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr:
                    self.assertEqual(main(), expected)
                if expected == 1:
                    self.assertIn("Verify archive inputs", stdout.getvalue())
                    self.assertIn("An actionable job failed", stderr.getvalue())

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

    def test_report_distinguishes_port_jobs_and_times_the_first_actionable_failure(self):
        start = "2026-11-25T01:00:00Z"
        run = {"id": 9, "run_attempt": 2, "status": "in_progress", "run_started_at": start}
        leaf = "package / Build the exact portable GNU archive"
        ibm = {"id": 31, "name": f"Nightly / Qualify IBM Z / {leaf}", "run_attempt": 2,
               "status": "completed", "conclusion": "failure", "created_at": start,
               "started_at": "2026-11-25T01:00:02Z", "completed_at": "2026-11-25T01:02:00Z",
               "steps": [{"name": "Resolve locked dependencies", "conclusion": "failure"}],
               "html_url": "https://example.com/job/31"}
        loongarch = {**ibm, "id": 32, "name": f"Nightly / Qualify LoongArch64 / {leaf}",
                     "completed_at": "2026-11-25T01:02:05Z", "html_url": "https://example.com/job/32",
                     "steps": [{"name": "Verify pinned media", "conclusion": "failure",
                                "completed_at": "2026-11-25T01:01:30Z"}]}
        cancelled = {**ibm, "id": 33, "name": "Cancelled", "conclusion": "cancelled",
                     "completed_at": "2026-11-25T01:00:05Z", "steps": []}
        copied = {**ibm, "id": 34, "name": "Copied", "started_at": "2026-11-25T00:40:00Z",
                  "completed_at": "2026-11-25T00:42:00Z", "steps": []}
        older = {**ibm, "id": 35, "name": "Earlier attempt", "run_attempt": 1,
                 "completed_at": "2026-11-25T01:00:10Z", "steps": []}

        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display:
            target = Path(directory) / "attempt.json"
            WATCHER["report_attempt"](run, [ibm, loongarch, cancelled, copied, older], {}, [], target)
            receipt = json.loads(target.read_bytes())

        lines = display.getvalue().splitlines()
        ibm_line = next(line for line in lines if ibm["name"] in line)
        self.assertIn("failedAt=120s", ibm_line)
        self.assertIn(ibm["html_url"], ibm_line)
        loongarch_line = next(line for line in lines if loongarch["name"] in line)
        self.assertIn("step=Verify pinned media firstFailureAt=90s", loongarch_line)
        self.assertIn(loongarch["html_url"], loongarch_line)
        self.assertEqual(sum("firstFailureAt=" in line for line in lines), 1)
        self.assertEqual(receipt["firstFailure"]["id"], loongarch["id"])
        self.assertEqual(receipt["firstFailure"]["failureElapsedSeconds"], 90)
        self.assertEqual(receipt["firstFailure"]["firstFailedStep"], "Verify pinned media")
        self.assertTrue(all(job["failureElapsedSeconds"] is None for job in receipt["jobs"][2:]))


class TestRecovery(unittest.TestCase):
    repo = "emulebb/emulebb-rust"

    def cancelled_job(self, **overrides):
        return {"id": 31, "name": "Package smoke macOS ARM64", "run_attempt": 2,
                "status": "completed", "conclusion": "cancelled", "runner_id": 0, "steps": []} | overrides

    def test_failed_step_does_not_assume_setup_when_it_also_runs_work(self):
        mixed = "Install from the verified ISO and run the native compiler in an isolated overlay"
        cases = (
            (mixed, "failure", "unknown"),
            (mixed, "timed_out", "job-execution-deadline"),
            ("Install pinned Python and workflow verification dependencies", "failure", "dependency-setup"),
        )
        for step, conclusion, expected in cases:
            with self.subTest(step=step, conclusion=conclusion):
                job = self.cancelled_job(conclusion=conclusion, runner_id=11,
                                         steps=[{"name": step, "conclusion": conclusion}])
                self.assertEqual(WATCHER["failure_kind"](job), expected)

    def test_hosted_assignment_classification_requires_github_failure_annotation(self):
        observe = WATCHER["observe_cancellation"]
        message = WATCHER["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]
        for annotations, expected in (
            ([[{"annotation_level": "failure", "message": message}]], "hosted-runner-assignment"),
            ([[{"annotation_level": "notice", "message": message}]], "unknown"),
            ([[{"annotation_level": "failure", "message": "The operation was canceled."}]], "unknown"),
            (None, "unknown"),
        ):
            with self.subTest(annotations=annotations):
                gh = Mock(return_value=annotations)
                seen = {}
                with patch.dict(observe.__globals__, {"run_gh": gh}):
                    for _ in range(2):
                        job = observe(self.repo, self.cancelled_job(), seen)
                        self.assertEqual(WATCHER["failure_kind"](job), expected)
                gh.assert_called_once_with(["api", "--method", "GET", "--paginate", "--slurp",
                                            f"repos/{self.repo}/check-runs/31/annotations?per_page=100"], timeout=60)

    def test_unavailable_annotation_and_started_tests_keep_normal_classification(self):
        observe = WATCHER["observe_cancellation"]
        test = self.cancelled_job(conclusion="failure", runner_id=11,
                                  steps=[{"name": "Run conformance tests", "conclusion": "failure"}])
        gh = Mock(side_effect=RuntimeError("HTTP 403"))
        with patch.dict(observe.__globals__, {"run_gh": gh}):
            self.assertEqual(WATCHER["failure_kind"](observe(self.repo, test, {})), "product-or-test")
            gh.assert_not_called()
            self.assertEqual(WATCHER["failure_kind"](observe(self.repo, self.cancelled_job(), {})), "unknown")
            gh.assert_called_once()

    def test_copied_unassigned_cancellation_preserves_its_original_evidence(self):
        source = "cdd3745431da991442de3237081fc28e24a9bfad"
        run = {"id": 49496692130, "run_attempt": 2, "status": "completed", "conclusion": "failure",
               "head_sha": source, "html_url": "https://example.com/run"}
        original = self.cancelled_job(
            id=152388632395, name="macos-arm64 packaged lifecycle", run_attempt=1, run_id=run["id"], head_sha=source,
            created_at="2026-12-15T08:43:55Z", started_at="2026-12-15T08:43:55Z",
            completed_at="2026-12-15T09:19:15Z",
        )
        copied = {**original, "id": 152611450381, "run_attempt": 2, "runner_id": None,
                  "created_at": "2026-12-15T14:32:25Z", "started_at": "2026-12-15T14:32:25Z"}
        receipt = {**original, "hosted_runner_assignment_failure": True}
        inherit = WATCHER["inherit_runner_assignment"]
        inherited = inherit(copied, [receipt])
        self.assertEqual(inherited["assignment_source_job"], original["id"])
        self.assertEqual(WATCHER["failure_kind"](inherited), "hosted-runner-assignment")
        for history in ([original], [{**receipt, "head_sha": "a" * 40}],
                        [{**receipt, "run_id": 9}], [{**receipt, "runner_id": 99}],
                        [receipt, {**receipt, "id": 99}]):
            with self.subTest(history=history):
                self.assertEqual(inherit(copied, history), copied)
        later = {**copied, "completed_at": "2026-12-15T14:33:00Z"}
        self.assertEqual(inherit(later, [receipt]), later)

        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as output:
            target = Path(directory) / "attempt.json"
            self.assertFalse(WATCHER["report_attempt"](run, [inherited], {}, [receipt], target))
            snapshot = json.loads(target.read_bytes())
        self.assertEqual(snapshot["jobs"][0]["disposition"], "reused")
        self.assertEqual(snapshot["jobs"][0]["assignmentSourceJobId"], original["id"])
        self.assertEqual(snapshot["retryableJobIds"], [copied["id"]])
        self.assertIn(f"--retry-job {copied['id']}", output.getvalue())

        retry = WATCHER["retry_job"]
        message = WATCHER["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]
        for annotation_level in ("failure", "notice"):
            with self.subTest(annotation_level=annotation_level), redirect_stdout(StringIO()):
                gh = Mock()
                reads = Mock(side_effect=[[], [[{"annotation_level": annotation_level, "message": message}]]])
                with patch.dict(retry.__globals__, {"run_gh": gh, "read_api": reads,
                                                   "read_run": Mock(return_value=run),
                                                   "previous_jobs": Mock(return_value=[original]),
                                                   "read_attempt_jobs": Mock(return_value=[copied])}):
                    if annotation_level == "failure":
                        retry(self.repo, run["id"], 2, copied["id"])
                    else:
                        with self.assertRaisesRegex(RuntimeError, "failed job from that exact attempt"):
                            retry(self.repo, run["id"], 2, copied["id"])
                if annotation_level == "failure":
                    gh.assert_called_once_with(
                        ["api", "--method", "POST", f"repos/{self.repo}/actions/jobs/{copied['id']}/rerun"],
                        json_output=False,
                    )
                else:
                    gh.assert_not_called()

    def test_report_identifies_only_current_retry_jobs_after_completion(self):
        run = {"id": 9, "run_attempt": 2, "status": "completed"}
        assignment = self.cancelled_job(hosted_runner_assignment_failure=True)
        manual_cancel = self.cancelled_job(id=32, name="Manual cancellation")
        failed_test = self.cancelled_job(id=33, name="Test", conclusion="failure", runner_id=11)
        older = self.cancelled_job(id=34, name="Old test", conclusion="failure", run_attempt=1)
        copied = self.cancelled_job(id=35, name="Copied test", conclusion="failure",
                                    created_at="2026-11-25T00:57:40Z", started_at="2026-11-25T00:28:39Z")
        jobs = [assignment, manual_cancel, failed_test, older, copied]
        cases = (("in_progress", None, []), ("completed", "failure", [31, 33]), ("completed", "success", []))
        for status, conclusion, ids in cases:
            with (self.subTest(status=status, conclusion=conclusion), TemporaryDirectory() as directory,
                  redirect_stdout(StringIO()) as display):
                target = Path(directory) / "attempt.json"
                WATCHER["report_attempt"]({**run, "status": status, "conclusion": conclusion}, jobs, {}, [], target)
                receipt = json.loads(target.read_bytes())
                self.assertEqual(receipt["retryableJobIds"], ids)
                self.assertIn("kind=hosted-runner-assignment", display.getvalue())
                self.assertEqual(display.getvalue().count("explicit retry:"), len(ids))
                for job_id in ids:
                    self.assertIn(f"--run 9 --attempt 2 --retry-job {job_id}", display.getvalue())

    def test_report_distinguishes_deadline_from_supersession_and_ignores_verdict_retry(self):
        observe = WATCHER["observe_cancellation"]
        run = {"id": 9, "run_attempt": 2, "status": "completed", "conclusion": "cancelled"}
        cancelled = self.cancelled_job(runner_id=1, steps=[
            {"name": "Compile and run workspace tests", "conclusion": "cancelled"},
        ])
        verdict = self.cancelled_job(id=32, name="Optional Platform CI", conclusion="failure", steps=[
            {"name": "Report independent platform outcomes", "conclusion": "failure"},
        ])
        for annotation, kind, has_failure in (
            ("The job has exceeded the maximum execution time of 2h0m0s", "job-execution-deadline", True),
            ("Canceling since a higher priority waiting request for ci-refs/pull/523/merge-qualified exists", "superseded-run", False),
        ):
            with (self.subTest(kind=kind), TemporaryDirectory() as directory, redirect_stdout(StringIO()),
                  patch.dict(observe.__globals__, {"run_gh": Mock(return_value=[
                      [{"message": annotation, "annotation_level": "failure"}],
                  ])})):
                target = Path(directory) / "attempt.json"
                job = observe(self.repo, cancelled, {})
                self.assertEqual(WATCHER["report_attempt"](run, [job, verdict], {}, [], target), has_failure)
                receipt = json.loads(target.read_bytes())
                self.assertEqual(receipt["jobs"][0]["failureKind"], kind)
                self.assertEqual(receipt["retryableJobIds"], [])
                self.assertEqual(receipt["firstFailure"]["id"] if receipt["firstFailure"] else None,
                                 31 if has_failure else None)

    def test_progress_distinguishes_steps_in_a_running_job(self):
        changed = self.cancelled_job(status="in_progress", conclusion=None, steps=[
            {"name": "Compile and run workspace tests", "status": "in_progress"},
        ])
        prior = WATCHER["job_transition"]({**changed, "steps": [
            {"name": "Build the debug and release workspace", "status": "in_progress"},
        ]})
        run = {"id": 9, "run_attempt": 2, "status": "in_progress"}
        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display:
            target = Path(directory) / "attempt.json"
            WATCHER["report_attempt"](run, [changed], {31: prior}, [], target)
            self.assertIn("active=Compile and run workspace tests", display.getvalue())
            self.assertEqual(json.loads(target.read_bytes())["jobs"][0]["activeStep"], "Compile and run workspace tests")

    def test_source_check_takes_priority_over_the_follow_up_required_verdict(self):
        started = "2026-12-11T17:00:00Z"
        run = {"id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure",
               "run_started_at": started, "updated_at": "2026-12-11T17:02:15Z"}
        source = {"id": 31, "name": "Clippy + WebUI typecheck preflight", "run_attempt": 2,
                  "status": "completed", "conclusion": "failure", "started_at": started,
                  "completed_at": "2026-12-11T17:02:14Z",
                  "steps": [{"name": "Check workspace Clippy before platform fanout", "conclusion": "failure"}],
                  "html_url": "https://example.com/jobs/31"}
        verdict = {**source, "id": 32, "name": "Ad-hoc CI (preflight)",
                   "completed_at": "2026-12-11T17:02:13Z", "html_url": "https://example.com/jobs/32",
                   "steps": [{"name": "Require every CI job", "conclusion": "failure"}]}

        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display:
            target = Path(directory) / "attempt.json"
            self.assertTrue(WATCHER["report_attempt"](run, [verdict, source], {}, [], target))
            receipt = json.loads(target.read_bytes())

        self.assertEqual(receipt["conclusion"], "failure")
        self.assertEqual(receipt["firstFailure"]["id"], 31)
        self.assertEqual(receipt["firstFailure"]["failureKind"], "source-check")
        self.assertEqual(receipt["jobs"][0]["failureKind"], "required-verdict")
        self.assertEqual(receipt["jobs"][0]["failureElapsedSeconds"], 133)
        self.assertEqual(receipt["retryableJobIds"], [31])
        self.assertIn("kind=required-verdict https://example.com/jobs/32", display.getvalue())
        self.assertIn("firstFailureAt=134s kind=source-check", display.getvalue())
        self.assertNotIn("--retry-job 32", display.getvalue())

    def test_standalone_required_verdict_remains_actionable_and_retryable(self):
        started = "2026-12-11T17:00:00Z"
        run = {"id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure",
               "run_started_at": started, "updated_at": "2026-12-11T17:01:10Z"}
        verdict = {"id": 32, "name": "Required CI", "run_attempt": 2, "status": "completed",
                   "conclusion": "failure", "created_at": started, "started_at": started,
                   "completed_at": "2026-12-11T17:01:09Z",
                   "steps": [{"name": "Require every CI job", "conclusion": "failure"}]}
        copied = {**verdict, "id": 33, "name": "Clippy + WebUI typecheck preflight",
                  "started_at": "2026-12-11T16:58:00Z", "completed_at": "2026-12-11T16:59:00Z",
                  "steps": [{"name": "Check workspace Clippy before platform fanout", "conclusion": "failure"}]}

        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display:
            target = Path(directory) / "attempt.json"
            self.assertTrue(WATCHER["report_attempt"](run, [copied, verdict], {}, [], target))
            receipt = json.loads(target.read_bytes())

        self.assertEqual(receipt["firstFailure"]["id"], 32)
        self.assertEqual(receipt["firstFailure"]["failureKind"], "required-verdict")
        self.assertEqual(receipt["jobs"][0]["disposition"], "reused")
        self.assertEqual(receipt["retryableJobIds"], [32])
        self.assertIn("firstFailureAt=69s kind=required-verdict", display.getvalue())
        self.assertIn("explicit retry: --run 9 --attempt 2 --retry-job 32", display.getvalue())

    def test_explicit_retry_refuses_job_from_superseded_attempt(self):
        retry = WATCHER["retry_job"]
        gh = Mock()
        with patch.dict(retry.__globals__, {"run_gh": gh,
                                           "read_run": Mock(return_value={"run_attempt": 2, "status": "completed"}),
                                           "read_attempt_jobs": Mock(return_value=[self.cancelled_job(run_attempt=1)])}):
            with self.assertRaisesRegex(RuntimeError, "failed job from that exact attempt"):
                retry(self.repo, 9, 2, 31)
        gh.assert_not_called()

    def test_port_retry_requires_the_same_run_package_producer(self):
        cases = (
            (".github/workflows/release.yml", "Build and independently qualify the LoongArch64 archive",
             "Install and replay the LoongArch guest", 49406277071, 152076172578, 152069942271),
            (".github/workflows/nightly.yml",
             "Build and optionally publish nightly / Build and independently qualify the IBM Z archive",
             "Verify IBM Z package and guest independently", 49406277072, 152076172580, 152069942272),
        )
        for path, parent, leaf, run_id, failed_id, producer_id in cases:
            with self.subTest(path=path):
                run = {"id": run_id, "run_attempt": 2, "status": "completed", "conclusion": "failure",
                       "path": path, "repository": {"full_name": self.repo}, "html_url": "https://example.com/run"}
                job = {"id": failed_id, "name": f"{parent} / {leaf}", "run_id": run_id,
                       "run_attempt": 2, "status": "completed", "conclusion": "failure"}
                producer = {**job, "id": producer_id, "name": f"{parent} / package / Build the exact portable GNU archive",
                            "run_attempt": 1, "conclusion": "success"}
                jobs = [job, producer]
                with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display:
                    target = Path(directory) / "attempt.json"
                    self.assertTrue(WATCHER["report_attempt"](run, jobs, {}, [], target))
                    self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["retryableJobIds"], [])
                self.assertNotIn("explicit retry:", display.getvalue())
                self.assertIn(f"Rerun upstream package job {producer_id}", display.getvalue())
                self.assertIn(f"--retry-job {failed_id} --with-port-package", display.getvalue())

                retry = WATCHER["retry_job"]
                request = Mock()
                with patch.dict(retry.__globals__, {"run_gh": request, "read_run": Mock(return_value=run),
                                                   "read_attempt_jobs": Mock(return_value=jobs)}):
                    with self.assertRaisesRegex(RuntimeError, f"Rerun upstream package job {producer_id}"):
                        retry(self.repo, run_id, 2, failed_id)
                request.assert_not_called()

                with (patch.dict(retry.__globals__, {"run_gh": request, "read_run": Mock(return_value=run),
                                                    "read_attempt_jobs": Mock(return_value=jobs)}),
                      redirect_stdout(StringIO())):
                    retry(self.repo, run_id, 2, failed_id, with_port_package=True)
                request.assert_called_once_with(
                    ["api", "--method", "POST", f"repos/{self.repo}/actions/jobs/{producer_id}/rerun"],
                    json_output=False,
                )

                outside_run = {**producer, "run_id": run_id + 1}
                no_producer = WATCHER["port_retry_scope"](run, job, [job, outside_run])
                self.assertNotIn(str(producer_id), no_producer)
                self.assertIsNone(WATCHER["port_retry_scope"]({**run, "path": ".github/workflows/ci.yml"}, job, jobs))

                for inventory in ([job, outside_run],
                                  [job, producer, {**producer, "id": producer_id + 1}],
                                  [job, {**producer, "run_attempt": 3}]):
                    request.reset_mock()
                    with (patch.dict(retry.__globals__, {"run_gh": request, "read_run": Mock(return_value=run),
                                                        "read_attempt_jobs": Mock(return_value=inventory)}),
                          self.assertRaisesRegex(RuntimeError, "one successful same-run package producer")):
                        retry(self.repo, run_id, 2, failed_id, with_port_package=True)
                    request.assert_not_called()

    def test_ambiguous_retry_only_observes_the_run_after_one_request(self):
        retry = WATCHER["retry_job"]
        run = {"run_attempt": 1, "status": "completed", "html_url": "example"}
        failure = CompletedProcess([], 1, stdout="{}", stderr="gh: Bad Gateway (HTTP 502)")
        read = Mock(side_effect=[run, {**run, "status": "queued"}])
        job = {"id": 3, "run_attempt": 1, "conclusion": "failure"}
        with (patch("subprocess.run", return_value=failure) as request, patch("time.sleep") as sleep,
              patch.dict(retry.__globals__, {"read_run": read, "read_attempt_jobs": Mock(return_value=[job])})):
            retry("emulebb/emulebb-rust", 2, 1, 3)
        self.assertEqual(read.call_count, 2)
        self.assertEqual(request.call_count, 1)
        self.assertIn("POST", request.call_args.args[0])
        sleep.assert_not_called()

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
        self.assertEqual(preflight, ["api", "--method", "GET", f"repos/{self.repo}/git/ref/heads/{self.ref}"])
        self.assertIn(f"repos/{self.repo}/actions/workflows/ci.yml/dispatches", submit)
        self.assertIn(f"inputs[expected_source_sha]={self.sha}", submit)
        self.assertIn("inputs[lane]=linux-rest", submit)
        self.assertEqual(read, ["api", "--method", "GET", f"repos/{self.repo}/actions/runs/42"])
        self.assertEqual(evidence["status"], "verified")
        self.assertEqual(evidence["runId"], 42)
        self.assertEqual(evidence["sourceSha"], self.sha)
        self.assertEqual(evidence["observedSourceSha"], self.sha)

    def test_dispatch_retries_only_exact_run_reads_when_github_has_not_exposed_the_run(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        not_found = CompletedProcess(
            [], 1, stdout='{"message":"Not Found","status":"404"}', stderr="gh: Not Found (HTTP 404)",
        )
        forbidden = CompletedProcess(
            [], 1, stdout='{"message":"Forbidden","status":"403"}', stderr="gh: Forbidden (HTTP 403)",
        )
        visible = CompletedProcess([], 0, stdout=json.dumps(self.run_record()), stderr="")
        for reads, delays, expected_status, http_error in (
            ([not_found, visible], [1], "verified", None),
            ([not_found, not_found, not_found], [1, 2], "submitted", "HTTP 404"),
            ([forbidden], [], "submitted", "HTTP 403"),
        ):
            with self.subTest(expected_status=expected_status, http_error=http_error):
                gh = Mock(side_effect=[
                    CompletedProcess([], 0, stdout=json.dumps(self.branch()), stderr=""),
                    CompletedProcess([], 0, stdout='{"workflow_run_id":42}', stderr=""),
                    *reads,
                ])
                sleep = Mock()
                with TemporaryDirectory() as directory, patch("subprocess.run", gh), patch("time.sleep", sleep):
                    receipt = Path(directory) / "dispatch.json"
                    if http_error is None:
                        dispatch(self.repo, self.options(), receipt)
                    else:
                        with self.assertRaisesRegex(RuntimeError, http_error):
                            dispatch(self.repo, self.options(), receipt)
                    evidence = json.loads(receipt.read_bytes())
                self.assertEqual(evidence["status"], expected_status)
                self.assertEqual(evidence["runId"], 42)
                self.assertEqual(evidence["url"], f"https://github.com/{self.repo}/actions/runs/42")
                self.assertEqual(sum("POST" in call.args[0] for call in gh.call_args_list), 1)
                self.assertEqual([call.args[0] for call in gh.call_args_list[2:]], [
                    ["gh", "api", "--method", "GET", f"repos/{self.repo}/actions/runs/42"],
                ] * len(reads))
                self.assertTrue(all(call.kwargs["timeout"] == 5 for call in gh.call_args_list[2:]))
                self.assertEqual([call.args[0] for call in sleep.call_args_list], delays)

    def test_pull_request_check_json_survives_unsuccessful_exit(self):
        checks = [{"name": "Required CI", "state": "FAILURE"}]
        result = CompletedProcess([], 1, stdout=json.dumps(checks), stderr="")
        with patch("subprocess.run", return_value=result):
            self.assertEqual(WATCHER["read_checks"](self.repo, 1), checks)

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
        branch = CompletedProcess([], 0, stdout=json.dumps(self.branch()), stderr="")
        failure = CompletedProcess([], 1, stdout="{}", stderr="gh: Bad Gateway (HTTP 502)")
        with (TemporaryDirectory() as directory, patch("subprocess.run", side_effect=[branch, failure, branch]) as gh,
              patch("time.sleep") as sleep):
            receipt = Path(directory) / "dispatch.json"
            with self.assertRaisesRegex(RuntimeError, "acceptance is unresolved"):
                dispatch(self.repo, self.options(), receipt)
            with self.assertRaisesRegex(RuntimeError, "receipt already exists"):
                dispatch(self.repo, self.options(), receipt)
            evidence = json.loads(receipt.read_bytes())
        self.assertEqual(evidence["status"], "acceptance-unresolved")
        self.assertEqual(sum("POST" in call.args[0] for call in gh.call_args_list), 1)
        sleep.assert_not_called()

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


class TestOpenBSDRunner(unittest.TestCase):
    def setUp(self):
        self.repo = "emulebb/emulebb-rust"
        self.run = {"id": 9, "run_attempt": 1, "repository": {"full_name": self.repo},
                    "head_repository": {"full_name": self.repo}, "head_sha": "a" * 40, "head_branch": "main",
                    "event": "workflow_dispatch", "path": ".github/workflows/release.yml",
                    "status": "completed", "conclusion": "success"}
        self.job = {"id": 31, "run_id": 9, "run_attempt": 1, "head_sha": "a" * 40,
                    "name": "Qualify required native BSD packages / openbsd-arm64 / "
                            "Install OpenBSD 8.0 and boot its arm64 disk",
                    "status": "completed", "conclusion": "success", "runner_id": 42,
                    "runner_group_name": "rust-release-openbsd-arm64", "runner_group_id": 8,
                    "runner_name": "private-host", "created_at": "2026-11-25T00:01:00Z",
                    "started_at": "2026-11-25T00:02:00Z", "completed_at": "2026-11-25T01:02:00Z"}

    def test_runner_check_requires_monitoring_and_positive_identity(self):
        for args in (["--pr", "1"], ["--run", "9", "--publication-tag", "nightly"],
                     ["--run", "9", "--attempt", "1", "--retry-job", "31"], ["--run", "0"],
                     ["--run", "9", "--openbsd-arm64-runner-id", "0"]):
            with self.subTest(args=args), patch("sys.argv", ["status", "--openbsd-arm64-runner-id", "42", *args]):
                with self.assertRaisesRegex(RuntimeError, "--openbsd-arm64-runner-id"):
                    WATCHER["validate_timing"](WATCHER["parse_args"]())

    def test_runner_check_preserves_current_pr_verification_and_separates_groups(self):
        main = WATCHER["main"]
        check = Mock()
        argv = ["gh-actions-status.py", "--repo", self.repo, "--run", "9", "--openbsd-arm64-runner-id", "42"]
        with patch.dict(main.__globals__, {"read_run": Mock(return_value=self.run),
                                           "read_attempt_jobs": Mock(return_value=[self.job]),
                                           "verify_pr_candidate": check}), patch("sys.argv", argv), \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(main(), 0)
            check.assert_not_called()
            argv.extend(["--candidate-pr", "561"])
            self.assertEqual(main(), 2)
            self.run["head_branch"] = "chore/release"
            self.assertEqual(main(), 2)
            self.job["runner_group_name"] = "rust-rehearsal-openbsd-arm64"
            self.run["head_branch"] = "chore/release/extra"
            self.assertEqual(main(), 2)
            self.run["head_branch"] = "chore/release"
            self.assertEqual(main(), 0)
            check.assert_called_once_with(self.repo, 561, self.run, [self.job])

    def test_requires_exact_release_run_and_unique_executed_job(self):
        for change in ({"id": 8}, {"repository": {}}, {"head_repository": {}}, {"head_branch": "fix/a"},
                       {"path": ".github/workflows/nightly.yml"}, {"event": "push"}, {"conclusion": "failure"}):
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                WATCHER["verify_openbsd_runner"](self.repo, 9, self.run | change, [self.job], [], 42, rehearsal=False)
        for jobs in ([], [self.job, self.job], *([self.job | change] for change in (
                {"name": "openbsd-arm64"}, {"runner_id": 19}, {"runner_group_name": "Default"},
                {"head_sha": "b" * 40}, {"run_id": 8}, {"started_at": None}, {"conclusion": "skipped"}))):
            with self.subTest(jobs=jobs), self.assertRaises(RuntimeError):
                WATCHER["verify_openbsd_runner"](self.repo, 9, self.run, jobs, [], 42, rehearsal=False)

    def test_copied_success_requires_unique_original_and_snapshot_omits_host_name(self):
        run = self.run | {"run_attempt": 2}
        copied = self.job | {"run_attempt": 2, "id": 41, "runner_id": None, "runner_group_id": None,
                             "runner_group_name": None, "created_at": "2026-11-25T02:00:00Z"}
        verify = WATCHER["verify_openbsd_runner"]
        for history in ([], [self.job, self.job | {"id": 32}], [self.job | {"run_id": 10}],
                        [self.job | {"head_sha": "b" * 40}], [self.job | {"completed_at": "2026-11-25T01:01:00Z"}],
                        [self.job | {"started_at": "2026-11-25T00:03:00Z"}]):
            with self.subTest(history=history), self.assertRaises(RuntimeError):
                verify(self.repo, 9, run, [copied], history, 42, rehearsal=False)
        with self.assertRaises(RuntimeError):
            verify(self.repo, 9, run, [copied | {"runner_id": 99}], [self.job], 42, rehearsal=False)
        verify(self.repo, 9, run, [copied], [self.job], 42, rehearsal=False)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "status.json"
            WATCHER["report_attempt"](run, [copied], {}, [self.job], path, announce=False)
            raw = path.read_text(encoding="utf-8")
        self.assertNotIn("private-host", raw)
        row, = json.loads(raw)["jobs"]
        self.assertEqual((row["runnerId"], row["runnerGroupId"], row["runnerGroupName"], row["assignmentSourceJobId"]),
                         (42, 8, "rust-release-openbsd-arm64", 31))


class TestNightlyPhases(unittest.TestCase):
    def test_pr_candidate_requires_current_head_assembly_and_unpublished_artifact(self):
        verify = WATCHER["verify_pr_candidate"]
        repo = "emulebb/emulebb-rust"
        branch = "chore/release"
        sha = "a" * 40
        pr = {"state": "open", "draft": False, "head": {"sha": sha, "ref": branch, "repo": {"full_name": repo}},
              "base": {"sha": "d" * 40, "ref": "main", "repo": {"full_name": repo}}}
        run = {"id": 123, "path": ".github/workflows/release.yml", "event": "workflow_dispatch",
               "head_branch": branch, "head_sha": sha, "head_repository": {"full_name": repo},
               "status": "completed", "conclusion": "success", "html_url": "https://example.com"}
        required = [{"name": name, "status": "completed", "conclusion": "success"}
                    for name in sorted(WATCHER["STABLE_REHEARSAL_JOBS"])]
        publish = [{"name": name, "status": "completed", "conclusion": "skipped"}
                   for name in WATCHER["NIGHTLY_PUBLICATION_JOBS"]]
        dedicated_x86 = {"name": "Verify the exact release ZIP in native Windows 10 x86",
                         "status": "completed", "conclusion": "skipped"}
        assets = [{"name": name, "expired": False, "digest": "sha256:" + "b" * 64}
                  for name in sorted(WATCHER["STABLE_REHEARSAL_ARTIFACTS"])]
        missing_seal = [job for job in required if job["name"] != WATCHER["NIGHTLY_SEAL_JOB"]]
        missing_android = [asset for asset in assets if asset["name"] != "emulebb-rust-android-profile-upgrade"]
        cases = [
            (run, [*required, *publish], assets, "leave the dedicated Windows 10 x86 runner to main"),
            (run, [*required, *publish, dedicated_x86], assets, None),
            (run, [*missing_seal, *publish, dedicated_x86], assets, "successful jobs: Seal"),
            ({**run, "head_sha": "c" * 40}, [*required, *publish], assets, "exact same-repository head"),
            ({**run, "path": ".github/workflows/nightly.yml"}, [*required, *publish], assets, "Release dispatch"),
            (run, [*required, *publish[1:]], assets, "publication explicitly skipped"),
            (run, [*required, *[{**job, "conclusion": "success"} for job in publish]],
             assets, "publication explicitly skipped"),
            (run, [*required, *publish, dedicated_x86], missing_android, "emulebb-rust-android-profile-upgrade"),
            (run, [*required, *publish, dedicated_x86], [*assets[1:], {**assets[0], "expired": True}],
             "retained digested artifact"),
            (run, [*required, *publish, dedicated_x86], [*assets, assets[0]], "retained digested artifact"),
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
