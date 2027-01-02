import json
import runpy
import unittest
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
from io import BytesIO, StringIO
from itertools import product
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, Mock, patch


WATCHER = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/gh-actions-status.py"))


WINSOCK_DIAL_TIMEOUT = (
    'Get "https://api.github.com/repos/example/repo/actions/runs/9": dial tcp 192.0.2.1:443: connectex: '
    "A connection attempt failed because the connected party did not properly respond after a period of time, "
    "or established connection failed because connected host has failed to respond."
)
PR_SERVER_ERROR = "HTTP 500 (https://api.github.com/graphql)"
PR_DIAL_TIMEOUT = WINSOCK_DIAL_TIMEOUT.replace(
    'Get "https://api.github.com/repos/example/repo/actions/runs/9"', 'Post "https://api.github.com/graphql"',
)
GH_CONNECTION_ERROR = "error connecting to api.github.com\ncheck your internet connection or https://githubstatus.com"


class TestNativeCacheReport(unittest.TestCase):
    def lines(self, *messages):
        return (f"2026-01-01T00:00:00Z {line}\n".encode() for line in (
            "##[group]Run Swatinem/rust-cache@" + "a" * 40,
            r"  CARGO_TARGET_DIR: D:\temp\emulebb-rust-out\builds\rust\target", "Cache Paths:", *messages))

    def test_cold_save_and_partial_checkout_hit_are_separate_evidence(self):
        parse = WATCHER["cache_observations"]
        cold = parse(self.lines("    D:/temp/emulebb-rust-out/builds/rust/target", "Cache Key:", "No cache found.",
                                "##[group]Run build", "Cache saved successfully", "Post job cleanup.",
                                "... Saving cache ...", "Cache Size: ~1 MB (1234567 B)", "Cache saved successfully"))
        self.assertEqual(cold, {"restore": "miss", "target": "external", "save": "saved", "saveBytes": 1234567})
        warm = parse(self.lines("    /work/emulebb-rust/emulebb-rust/target", "Cache Key:",
                                "Cache Size: ~1 MB (1234567 B)", 'Restored from cache key "private" full match: false.',
                                "##[group]Run build", "No cache found.", "Post job cleanup.", "Cache up-to-date."))
        self.assertEqual(warm, {"restore": "hit", "fullMatch": False, "target": "checkout",
                                "restoreBytes": 1234567, "save": "up-to-date"})
        self.assertEqual(parse(self.lines("Cache Key:", "Cache hit for: private")), {})
        unpinned = (line.replace(b"@" + b"a" * 40, b"@main") for line in self.lines("Cache Key:", "No cache found."))
        self.assertEqual(parse(unpinned), {})

    def test_completed_upload_is_distinct_from_confirmed_save_or_rounded_progress(self):
        parse = WATCHER["cache_observations"]
        prefix = ("Cache Key:", "No cache found.", "Post job cleanup.", "... Saving cache ...")
        complete = "Sent 765018391 of 765018391 (100.0%), 282.6 MBs/sec"
        self.assertEqual(parse(self.lines(*prefix, complete, "Post job cleanup.")),
                         {"restore": "miss", "save": "uploaded", "saveBytes": 765018391})
        self.assertEqual(parse(self.lines(*prefix, complete, "Cache saved successfully"))["save"], "saved")
        for progress in ("Sent 765018390 of 765018391 (100.0%), 282.6 MBs/sec",
                         "Sent 0 of 0 (100%), 0.0 MBs/sec", "Sent 1 of 2 (50.0%), 1 MBs/sec"):
            self.assertEqual(parse(self.lines(*prefix, progress)), {"restore": "miss"})
        self.assertEqual(parse(self.lines("Cache Key:", "##[group]Run build", complete)), {})

    def test_counts_cargo_work_without_retaining_package_names_or_paths(self):
        evidence = WATCHER["cache_observations"](self.lines(
            "Cache Key:", "Compiling in-configuration v1", "##[group]Run build",
            "\x1b[1m\x1b[92m    Checking\x1b[0m sample-core v0.1.2 (private)",
            "Compiling a_crate v2.0.0", "Compiling a_crate v2.0.0", "Checking formatting",
            "test Compiling fake v1 ... ok", "Post job cleanup.", "Compiling after-build v1"))
        self.assertEqual(evidence, {"cargoMessages": {"Compiling": 2, "Checking": 1}})

    def test_mac_cache_rows_include_only_the_known_workflow_prefix(self):
        native = WATCHER["NATIVE_BUILD_JOB"].fullmatch
        for name in ("build+test (macos-26)", "build+test (macos-15-intel)", "Standalone shutdown (macOS ARM64)"):
            self.assertTrue(native(name))
            self.assertTrue(native("extra-platforms / " + name))
            self.assertFalse(native("other / " + name))
            self.assertFalse(native("extra-platforms / nested / " + name))
        for name in ("Android compile+ELF (arm64-v8a)", "build+test (windows-latest)", "Optional Platform CI"):
            self.assertFalse(native("extra-platforms / " + name))

    def test_only_current_executions_download_logs_and_unavailable_is_unknown(self):
        main = WATCHER["main"]
        run = {"id": 9, "run_attempt": 2, "head_sha": "a" * 40, "path": ".github/workflows/ci.yml",
               "event": "workflow_dispatch", "head_branch": "feature/topic",
               "run_started_at": "2026-01-01T00:00:00Z", "updated_at": "2026-01-01T00:01:15Z",
               "repository": {"full_name": WATCHER["RUST_REPO"]}, "status": "completed", "conclusion": "failure"}
        times = {"started_at": "2026-01-01T00:00:05Z", "completed_at": "2026-01-01T00:01:05Z"}
        step = {"name": "Cache cargo dependencies", "conclusion": "success", **times}
        job = {"id": 31, "run_id": 9, "run_attempt": 2, "name": "build+test (windows-latest)",
               "head_sha": run["head_sha"], "status": "completed", "conclusion": "failure",
               "created_at": "2026-01-01T00:00:00Z", **times,
               "steps": [step, {**step, "name": "Rust build/test gate", "conclusion": "failure"}]}
        original = {**job, "name": "build+test (ubuntu-24.04)", "id": 21, "run_attempt": 1, "conclusion": "success"}
        jobs = [{"name": "Ad-hoc CI (full)", "conclusion": "success"},
                {"name": "extra-platforms", "conclusion": "skipped"},
                job, {**original, "id": 32, "run_attempt": 2, "created_at": "2026-01-01T00:02:00Z"},
                {**job, "id": 33, "conclusion": "skipped"},
                {**job, "id": 34, "name": "extra-platforms / build+test (macos-26)",
                 "conclusion": "cancelled", "steps": []},
                {**job, "id": 35, "steps": [{**step, "conclusion": "skipped"}]}]
        logs = Mock(side_effect=RuntimeError("private"))
        write = Mock()
        with (patch("sys.argv", ["status", "--run", "9", "--native-cache-report", "--snapshot", "report.json"]),
              patch.dict(main.__globals__, {"read_run": Mock(return_value=run), "read_attempt_jobs": Mock(return_value=jobs),
                         "previous_jobs": Mock(return_value=[original]), "job_log_lines": logs, "write_snapshot": write,
                         "resolve_snapshot": Mock(return_value=Path("report.json"))}), redirect_stdout(StringIO()) as out):
            self.assertEqual(main(), 0)
        logs.assert_called_once_with(WATCHER["RUST_REPO"], 31)
        payload = json.loads(out.getvalue())
        self.assertEqual((payload["event"], payload["elapsedSeconds"]), ("workflow_dispatch", 75))
        self.assertEqual(payload["headBranch"], "feature/topic")
        self.assertIn("Ad-hoc CI (full)", payload["executedJobs"])
        self.assertNotIn("extra-platforms", payload["executedJobs"])
        write.assert_called_once_with(Path("report.json"), payload)
        self.assertNotIn("private", out.getvalue())
        failed, copied, skipped, unassigned, disabled = payload["jobs"]
        self.assertEqual(unassigned["name"], "extra-platforms / build+test (macos-26)")
        self.assertEqual(unassigned["disposition"], "unassigned")
        self.assertEqual((failed["queueSeconds"], failed["executionSeconds"]), (5, 60))
        self.assertEqual((failed["startedAt"], failed["completedAt"]), tuple(times.values()))
        self.assertEqual(failed["steps"]["Rust build/test gate"], {"conclusion": "failure", "seconds": 60})
        self.assertEqual(failed["cache"]["restore"], "unknown")
        self.assertEqual((copied["sourceJobId"], copied["sourceAttempt"]), (21, 1))
        for row in (copied, skipped, unassigned):
            self.assertIsNone(row["executionSeconds"])
        self.assertIsNone(disabled["steps"][step["name"]]["seconds"])

    def test_refuses_other_modes_and_incomplete_runs(self):
        for args in (["--dispatch-ci", "full"], ["--run", "9", "--repo", "example/repo"],
                     ["--run", "9", "--retry-job", "31", "--attempt", "2"], ["--run", "9", "--candidate-pr", "1"]):
            with patch("sys.argv", ["status", "--native-cache-report", *args]), self.assertRaisesRegex(
                    RuntimeError, "--native-cache-report"):
                WATCHER["validate_timing"](WATCHER["parse_args"]())
        report = WATCHER["native_cache_report"]
        for status, path in (("queued", "ci.yml"), ("completed", "release.yml")):
            run = {"status": status, "path": f".github/workflows/{path}", "head_sha": "a" * 40,
                   "repository": {"full_name": WATCHER["RUST_REPO"]}}
            with patch.dict(report.__globals__, {"read_run": Mock(return_value=run)}), self.assertRaisesRegex(
                    RuntimeError, "completed Rust CI"):
                report(9, None)


class TestNativeCacheComparison(unittest.TestCase):
    def setUp(self):
        self.name = "build+test (ubuntu-24.04)"
        self.compare = WATCHER["compare_native_cache_reports"]
        self.first, self.second = self.report(9, 100), self.report(10, 85)

    def report(self, run, seconds):
        steps = {name: {"seconds": value, "conclusion": "success"} for name, value in (
            ("Rust build/test gate", seconds), ("Cache cargo dependencies", run),
            ("Post Cache cargo dependencies", 5))}
        cache = ({"restore": "miss", "save": "uploaded", "saveBytes": 1234} if run == 9 else
                 {"restore": "hit", "fullMatch": True, "restoreBytes": 1234, "save": "up-to-date"})
        job = {"id": run * 100, "name": self.name, "attempt": 1, "disposition": "new", "conclusion": "success",
               "startedAt": f"2026-01-01T{run:02}:00:00Z", "completedAt": f"2026-01-01T{run:02}:02:00Z",
               "steps": steps, "cache": {"target": "external", **cache}, "queueSeconds": run, "executionSeconds": 120}
        return {"repository": WATCHER["RUST_REPO"], "workflow": ".github/workflows/ci.yml",
                "sourceSha": "a" * 40, "event": "workflow_dispatch", "headBranch": "feature/topic",
                "runId": run, "attempt": 1, "conclusion": "success", "elapsedSeconds": seconds + 200,
                "executedJobs": [self.name, "Ad-hoc CI (full)"], "jobs": [job]}

    def test_distinguishes_build_transfer_queue_and_job_time(self):
        result = self.compare(self.first, self.second)
        self.assertEqual(result["elapsedSecondsDelta"], -15)
        self.assertEqual(result["executedJobs"], self.first["executedJobs"])
        row, = result["jobs"]
        self.assertEqual(row["name"], self.name)
        self.assertEqual(row["restore"], "full")
        self.assertEqual((row["buildSecondsDelta"], row["cacheSecondsDelta"]), (-15, 1))
        self.assertEqual((row["queueSecondsDelta"], row["executionSecondsDelta"]), (1, 0))
        self.assertEqual((row["saveBytes"], row["restoreBytes"]), (1234, 1234))
        self.assertIsNone(row["laterCargoMessages"])

    def test_partial_miss_and_unknown_do_not_establish_full_reuse(self):
        for changes, outcome in (({"fullMatch": False}, "partial"), ({"restore": "miss"}, "miss"),
                                 ({"fullMatch": None}, "unknown"), ({"target": "checkout"}, "unknown"),
                                 ({"restore": "unknown"}, "unknown")):
            second = self.report(10, 85)
            second["jobs"][0]["cache"].update(changes)
            with self.subTest(changes=changes):
                self.assertEqual(self.compare(self.first, second)["jobs"][0]["restore"], outcome)
        self.first["jobs"][0]["cache"]["save"] = "unknown"
        self.assertEqual(self.compare(self.first, self.second)["jobs"][0]["restore"], "unknown")

    def test_rejects_mixed_scope_attempts_sources_and_incomplete_or_overlapping_jobs(self):
        for changes in ({"executedJobs": [self.name, "Ad-hoc CI (native)"]}, {"sourceSha": "b" * 40},
                        {"headBranch": "main"}, {"conclusion": "cancelled"}, {"attempt": 2},
                        {"runId": 9}, {"event": "push"}, {"event": "pull_request"},
                        {"workflow": ".github/workflows/optional-platforms.yml"},
                        {"jobs": []}, {"jobs": self.second["jobs"] * 2}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.compare(self.first, {**self.second, **changes})
        for changes in ({"attempt": 2}, {"disposition": "reused"}, {"conclusion": "skipped"},
                        {"startedAt": "2026-01-01T09:01:00Z"}, {"completedAt": None}, {"steps": {}}):
            second = self.report(10, 85)
            second["jobs"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.compare(self.first, second)
        self.second["jobs"][0]["steps"]["Rust build/test gate"]["seconds"] = None
        with self.assertRaises(ValueError):
            self.compare(self.first, self.second)

    def test_rejects_missing_job_or_unrecognized_step_in_both_snapshots(self):
        for report in (self.first, self.second):
            report["executedJobs"].append("build+test (windows-latest)")
        with self.assertRaisesRegex(ValueError, "coverage"):
            self.compare(self.first, self.second)
        for report in (self.first, self.second):
            report["executedJobs"].pop()
            report["jobs"][0]["steps"]["Unrelated step"] = {"seconds": 5, "conclusion": "success"}
        with self.assertRaisesRegex(ValueError, "Unexpected native step"):
            self.compare(self.first, self.second)

    def test_requires_both_cache_steps_even_if_both_reports_omit_post(self):
        for report in (self.first, self.second):
            report["jobs"][0]["steps"].pop("Post Cache cargo dependencies")
        with self.assertRaisesRegex(ValueError, "post-cache"):
            self.compare(self.first, self.second)

    def test_offline_command_stays_under_output_root_and_preserves_inputs(self):
        main = WATCHER["main"]
        with TemporaryDirectory() as directory, patch.dict("os.environ", {"EMULEBB_WORKSPACE_OUTPUT_ROOT": directory}):
            root = Path(directory)
            for label, data in (("first", self.first), ("second", self.second)):
                (root / label).write_text(json.dumps(data), encoding="utf-8")
            argv = ["status", "--compare-native-caches", "first", "second"]
            with (patch("sys.argv", [*argv, "--snapshot", "diff"]), redirect_stdout(StringIO()) as out,
                  patch.dict(main.__globals__, {"read_api": Mock(side_effect=AssertionError("offline"))})):
                self.assertEqual(main(), 0)
                self.assertEqual(json.loads(out.getvalue()), json.loads((root / "diff").read_text(encoding="utf-8")))
            for args in ([*argv, "--snapshot", "first"], [*argv, "--once"], [*argv, "--retry-job", "1"],
                         [*argv, "--native-cache-report"], [*argv[:-1], "../outside"], [*argv[:-1], "diff"]):
                with self.subTest(args=args), patch("sys.argv", args), redirect_stderr(StringIO()):
                    self.assertEqual(main(), 2)
            self.assertEqual(json.loads((root / "first").read_text(encoding="utf-8")), self.first)


class TestFailedJobLog(unittest.TestCase):
    def test_job_log_cannot_replace_release_verification(self):
        args = ["status", "--run", "9", "--attempt", "2", "--job-log", "31"]
        for option in ("--candidate-pr", "--openbsd-arm64-runner-id"):
            with self.subTest(option=option), patch("sys.argv", [*args, option, "42"]):
                with self.assertRaisesRegex(RuntimeError, "--job-log"):
                    WATCHER["validate_timing"](WATCHER["parse_args"]())

    def test_terminal_job_uses_rest_log_without_polling_the_workflow(self):
        main = WATCHER["main"]
        metadata = Mock(return_value={"id": 31, "run_id": 9, "run_attempt": 2,
                                     "status": "completed", "conclusion": "failure"})
        process = MagicMock()
        process.stdout = BytesIO(b"thread panicked at tests.rs:42:\n"
                                 b"download JobId(2) fixture failed\n"
                                 b"second context line\n"
                                 + b"cleanup line\n" * 25 + b"\x1b[31merror: build failed\x1b[0m\n"
                                 b"\x1b]8;;https://example.com/signed?key=synthetic\x07link\x1b]8;;\x07\n"
                                 b"Authorization: synthetic-credential\n")
        process.wait.return_value = 0
        launcher = MagicMock()
        launcher.return_value.__enter__.return_value = process
        args = ["gh-actions-status.py", "--repo", "example/repo", "--run", "9", "--attempt", "2", "--job-log", "31"]
        with (patch("sys.argv", args), patch.dict(main.__globals__, {"read_api": metadata}),
              patch("subprocess.Popen", launcher), redirect_stdout(StringIO()) as output):
            self.assertEqual(main(), 0)
        metadata.assert_called_once_with("repos/example/repo/actions/jobs/31")
        self.assertEqual(launcher.call_args.args[0],
                         ["gh", "api", "--allow-escape-sequences", "--method", "GET", "repos/example/repo/actions/jobs/31/logs"])
        lines = output.getvalue().splitlines()
        self.assertEqual(len(lines), WATCHER["JOB_LOG_TAIL_LINES"] + 6)
        self.assertIn("  earlier errors and context", lines)
        self.assertIn("  | thread panicked at tests.rs:42:", lines)
        self.assertIn("  | download JobId(2) fixture failed", lines)
        self.assertIn("  | second context line", lines)
        self.assertIn("  log tail", lines)
        self.assertIn("  | error: build failed", lines)
        self.assertIn("  | link", lines)
        self.assertIn("  | [credential-bearing line redacted]", lines)
        self.assertNotIn("\x1b", output.getvalue())
        self.assertNotIn("synthetic", output.getvalue())

    def test_error_keeps_the_command_diagnostic_before_exit_and_long_checkout_cleanup(self):
        read = WATCHER["download_job_log_evidence"]
        process = MagicMock()
        process.stdout = BytesIO(
            b"unrelated line\n" + b"preflight progress\n" * 3
            + b"REST contract preflight: missing input\n##[error]Process completed with exit code 1.\n"
            + b"error: second diagnostic\n##[error]another exit\n" + b"checkout cleanup\n" * 45
        )
        process.wait.return_value = 0
        with patch("subprocess.Popen") as launch:
            launch.return_value.__enter__.return_value = process
            earlier, tail = read("owner/repo", 31)
        self.assertEqual(earlier.count(b"REST contract preflight: missing input\n"), 1)
        self.assertEqual(earlier.count(b"error: second diagnostic\n"), 1)
        self.assertNotIn(b"unrelated line\n", earlier)
        self.assertEqual(tail, [b"checkout cleanup\n"] * WATCHER["JOB_LOG_TAIL_LINES"])

    def test_unittest_failure_survives_the_shell_exit_and_cleanup(self):
        read = WATCHER["download_job_log_evidence"]
        process = MagicMock()
        process.stdout = BytesIO(
            b"2026-12-23T06:49:54Z FAIL: test_output (test_monitor.TestRecovery)\n"
            b"Traceback (most recent call last):\n" + b"stack frame\n" * 6
            + b"2026-12-23T06:49:54Z AssertionError: expected a single report\n"
            + b"shell output\n" * 6 + b"##[error]Process completed with exit code 1.\n"
            + b"cleanup\n" * 32
        )
        process.wait.return_value = 0
        with patch("subprocess.Popen") as launcher:
            launcher.return_value.__enter__.return_value = process
            errors, tail = read("example/repo", 31)
        self.assertIn(b"FAIL: test_output", b"".join(errors))
        self.assertIn(b"AssertionError: expected a single report", b"".join(errors))
        self.assertLessEqual(len(errors), WATCHER["JOB_LOG_ERROR_LINES"])
        self.assertEqual(tail, [b"cleanup\n"] * WATCHER["JOB_LOG_TAIL_LINES"])

    def test_rust_panics_survive_later_targets_and_checkout_cleanup(self):
        read = WATCHER["download_job_log_evidence"]
        panics = [
            (f"thread 'kad_{case}' panicked at src/tests.rs:27:49:\n".encode(),
             b"Os { code: 49, kind: AddrNotAvailable }\n")
            for case in range(6)
        ]
        lines = [line for panic in panics for line in (*panic, *([b"backtrace\n"] * 20))]
        lines += [b"error: test failed, to rerun pass -p emulebb-core\n"] * 36
        lines += [b"##[error]Process completed with exit code 1.\n"] + [b"cleanup\n"] * 45
        with patch.dict(read.__globals__, {"job_log_lines": lambda *_: iter(lines)}):
            earlier, tail = read("owner/repo", 31)
        for header, reason in panics[:4]:
            self.assertIn(header + reason, b"".join(earlier))
        self.assertIn(b"##[error]Process completed with exit code 1.\n", earlier)
        self.assertLessEqual(len(earlier), WATCHER["JOB_LOG_ERROR_LINES"])
        self.assertEqual(tail, [b"cleanup\n"] * WATCHER["JOB_LOG_TAIL_LINES"])

    def test_rust_assertion_values_survive_later_targets_within_the_sanitized_excerpt(self):
        report = WATCHER["report_failed_job_log"]
        metadata = {"id": 31, "run_id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure"}
        stamp = "2026-12-23T06:49:54.0123456Z "
        panic = "thread 'inventory' panicked at src/tests.rs:27:49:"
        reason = "assertion `left == right` failed"
        comparison = [panic, reason, '  left: ["lower.bin", "one.bin", "two.bin", "upper.bin"]',
                      ' right: ["lower.bin", "upper.bin"]']
        messages = comparison + [
            panic, "assertion `left != right` failed: duplicate", "  left: token=synthetic", " right: token=synthetic",
            panic, reason, "  left: 3", " right: 4",
            panic, reason, "  left: 5", " right: 6",
        ]
        messages += ["test another_target ... ok"] * 2000 + ["error: test failed"] * 36
        annotations = ["##[error]Process completed with exit code 1.", "##[error]Upload failed"]
        messages += annotations + ["cleanup"] * 45
        logs = (f"{stamp}{message}\n".encode() for message in messages)
        with (patch.dict(report.__globals__, {"read_api": Mock(return_value=metadata),
                                             "job_log_lines": lambda *_: logs}),
              redirect_stdout(StringIO()) as output):
            report("example/repo", 9, 2, 31)
        lines = output.getvalue().splitlines()
        earlier = lines[lines.index("  earlier errors and context") + 1:lines.index("  log tail")]
        self.assertEqual(earlier[:4], ["  | " + stamp + message for message in comparison])
        self.assertEqual(earlier.count("  | [credential-bearing line redacted]"), 2)
        self.assertNotIn("synthetic", output.getvalue())
        self.assertNotIn("  left: 3", output.getvalue())
        self.assertEqual(earlier[-2:], ["  | " + stamp + message for message in annotations])
        self.assertLessEqual(len(earlier), WATCHER["JOB_LOG_ERROR_LINES"])

    def test_only_adjacent_rust_comparison_pairs_get_reserved_context(self):
        read = WATCHER["download_job_log_evidence"]
        panic = b"thread 'sample' panicked at src/tests.rs:27:49:\n"
        reason = b"assertion `left == right` failed\n"
        left, right = b"  left: unrelated\n", b" right: unrelated\n"
        lines = [reason, left, right, panic, b"other failure\n", left, right,
                 panic, reason, left, b"interruption\n", right, panic, reason, right, left]
        lines += [b"error: test failed\n"] * 36 + [b"cleanup\n"] * 45
        with patch.dict(read.__globals__, {"job_log_lines": lambda *_: iter(lines)}):
            earlier, _ = read("owner/repo", 31)
        self.assertNotIn(left, earlier)
        self.assertNotIn(right, earlier)

    def test_cleanup_noise_cannot_displace_the_first_failure_and_last_annotation(self):
        read = WATCHER["download_job_log_evidence"]
        process = MagicMock()
        diagnostic = b"could not fetch pinned Alpine manifest\n"
        first = b"##[error]Process completed with exit code 1.\n"
        last = b"##[error]Failed to CreateArtifact: ETIMEDOUT\n"
        noise = b"daemon connection error: session unavailable\n" * 50
        process.stdout = BytesIO(noise + diagnostic + first + noise + last + noise + b"cleanup\n" * 40)
        process.wait.return_value = 0
        with patch("subprocess.Popen") as launcher:
            launcher.return_value.__enter__.return_value = process
            earlier, tail = read("example/repo", 31)
        self.assertLessEqual(len(earlier), WATCHER["JOB_LOG_ERROR_LINES"])
        self.assertEqual([line for line in earlier if line in (diagnostic, first, last)], [diagnostic, first, last])
        self.assertEqual(tail, [b"cleanup\n"] * WATCHER["JOB_LOG_TAIL_LINES"])

    def test_job_log_can_print_through_a_legacy_windows_encoding(self):
        report = WATCHER["report_failed_job_log"]
        metadata = {"id": 31, "run_id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure"}

        class LegacyOutput(StringIO):
            encoding = "cp1252"

        evidence = ([b"error: \xe6\xbc\xa2"], [])
        with (patch.dict(report.__globals__, {"read_api": Mock(return_value=metadata),
                                             "download_job_log_evidence": Mock(return_value=evidence)}),
              redirect_stdout(LegacyOutput()) as output):
            report("example/repo", 9, 2, 31)
        self.assertIn(r"error: \u6f22", output.getvalue())

    def test_running_job_or_other_attempt_never_downloads_logs(self):
        report = WATCHER["report_failed_job_log"]
        metadata = {"id": 31, "run_id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure"}
        for patch_values in ({"status": "in_progress"}, {"run_attempt": 1}, {"conclusion": "success"}):
            with (self.subTest(patch_values=patch_values),
                  patch.dict(report.__globals__, {"read_api": Mock(return_value={**metadata, **patch_values})}),
                  patch("subprocess.Popen") as launcher):
                with self.assertRaises(RuntimeError):
                    report("example/repo", 9, 2, 31)
                launcher.assert_not_called()

    def test_canceled_job_without_steps_reads_sanitized_annotations_only(self):
        report = WATCHER["report_failed_job_log"]
        metadata = {"id": 31, "run_id": 9, "run_attempt": 2, "status": "completed",
                    "conclusion": "cancelled", "steps": [],
                    "check_run_url": "https://api.github.com/repos/example/repo/check-runs/41"}
        read = Mock(return_value=[
            {"annotation_level": "failure", "message": "\x1b[31mRunner unavailable\x1b[0m",
             "raw_details": "private body"},
            {"annotation_level": "notice", "message": "Hosted capacity limited"},
            {"annotation_level": "warning", "message": "Authorization: private value"},
        ])
        log = Mock()
        with (patch.dict(report.__globals__, {"read_api": Mock(return_value=metadata), "run_gh": read,
                                             "download_job_log_evidence": log}),
              redirect_stdout(StringIO()) as output):
            report("example/repo", 9, 2, 31)
        log.assert_not_called()
        read.assert_called_once_with(["api", "--method", "GET", "repos/example/repo/check-runs/41/annotations?per_page=10"],
                                     timeout=20)
        lines = output.getvalue().splitlines()
        self.assertIn("no executed steps", lines[0])
        self.assertEqual(lines[1:], ["  | failure: Runner unavailable",
                                    "  | notice: Hosted capacity limited",
                                    "  | warning: [credential-bearing line redacted]"])
        self.assertNotIn("private", output.getvalue())
        self.assertNotIn("\x1b", output.getvalue())

    def test_unavailable_log_reads_linked_annotations_once(self):
        report = WATCHER["report_failed_job_log"]
        metadata = {"id": 31, "run_id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure",
                    "steps": [{"conclusion": "failure", "started_at": "2026-11-25T01:00:00Z"}],
                    "check_run_url": "https://api.github.com/repos/example/repo/check-runs/41"}
        unavailable = WATCHER["JobLogUnavailable"]
        read = Mock(return_value=[{"annotation_level": "failure", "message": "Build failed"}])
        log = Mock(side_effect=unavailable("not ready"))
        with (patch.dict(report.__globals__, {"read_api": Mock(return_value=metadata), "run_gh": read,
                                             "download_job_log_evidence": log}),
              redirect_stdout(StringIO()) as output):
            report("example/repo", 9, 2, 31)
        log.assert_called_once_with("example/repo", 31)
        read.assert_called_once()
        self.assertIn("log unavailable; sanitized check annotations", output.getvalue())

    def test_check_annotations_refuse_wrong_repository_and_foreign_host(self):
        annotations = WATCHER["job_check_annotations"]
        for url in ("https://api.github.com/repos/unrelated/repo/check-runs/41",
                    "https://example.com/repos/example/repo/check-runs/41"):
            with self.subTest(url=url), patch.dict(annotations.__globals__, {"run_gh": Mock()}) as scope:
                self.assertEqual(annotations("example/repo", {"check_run_url": url}), [])
                scope["run_gh"].assert_not_called()

    def test_job_log_refuses_oversized_rest_response(self):
        read_log = WATCHER["download_job_log_evidence"]
        process = MagicMock()
        process.stdout = BytesIO(b"x" * 100)
        launcher = MagicMock()
        launcher.return_value.__enter__.return_value = process
        with (patch.dict(read_log.__globals__, {"JOB_LOG_READ_LIMIT": 64}), patch("subprocess.Popen", launcher),
              self.assertRaisesRegex(RuntimeError, "exceeds the read limit")):
            read_log("example/repo", 31)
        process.kill.assert_called_once()


class TestSnapshotReplacement(unittest.TestCase):
    @staticmethod
    def windows_error(code):
        error = PermissionError("snapshot held by a reader")
        error.winerror = code
        return error

    def test_reader_releases_last_complete_snapshot_during_retry(self):
        write = WATCHER["write_snapshot"]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "latest.json"
            write(path, {"round": 1})
            original = Path.replace
            attempts = []

            def replace(staged, target):
                self.assertEqual(path, target)
                self.assertEqual({"round": 1}, json.loads(path.read_bytes()))
                self.assertEqual({"round": 2}, json.loads(staged.read_bytes()))
                attempts.append(staged)
                if len(attempts) <= 3:
                    raise self.windows_error((5, 32, 33)[len(attempts) - 1])
                return original(staged, target)

            with patch.object(Path, "replace", replace), patch("time.sleep") as delay:
                write(path, {"round": 2})
            self.assertEqual(3, delay.call_count)
            self.assertEqual(1, len(set(attempts)))
            self.assertEqual({"round": 2}, json.loads(path.read_bytes()))
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_persistent_windows_error_keeps_last_snapshot_and_surfaces_failure(self):
        write = WATCHER["write_snapshot"]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "latest.json"
            write(path, {"round": 1})
            denied = self.windows_error(5)
            with patch.object(Path, "replace", side_effect=denied) as replace, patch("time.sleep") as delay:
                with self.assertRaises(PermissionError) as failure:
                    write(path, {"round": 2})
            self.assertIs(denied, failure.exception)
            self.assertGreater(delay.call_count, 0)
            self.assertEqual(delay.call_count + 1, replace.call_count)
            self.assertLess(sum(item.args[0] for item in delay.call_args_list), 1)
            self.assertEqual({"round": 1}, json.loads(path.read_bytes()))
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_unrelated_permission_and_path_errors_do_not_retry(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            for failure in (PermissionError("permission"), self.windows_error(3), FileNotFoundError()):
                with self.subTest(error=failure), patch.object(Path, "replace", side_effect=failure), \
                        patch("time.sleep") as delay:
                    with self.assertRaises(type(failure)):
                        WATCHER["write_snapshot"](path, {})
                    delay.assert_not_called()
                    self.assertEqual([], list(path.parent.iterdir()))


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
        for status, attempts in ((503, 3), (504, 3), (401, 1), (403, 1), (404, 1), (429, 1), (500, 1)):
            with self.subTest(status=status):
                response = CompletedProcess([], 1, stdout='{"message":"Error"}', stderr=f"gh: Error (HTTP {status})")
                with (patch("subprocess.run", return_value=response) as gh, patch("time.sleep") as sleep,
                      redirect_stderr(StringIO()), self.assertRaises(WATCHER["GhApiError"]) as failure):
                    WATCHER["read_api"]("repos/example/repo/actions/runs/9")
                self.assertEqual(failure.exception.http_status, status)
                self.assertEqual(gh.call_count, attempts)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5][:attempts - 1])

    def test_slurped_connection_failure_discards_all_pages_before_retry(self):
        fresh = [{"jobs": [{"id": 19}]}]
        for pages in ([], [{"jobs": [{"id": 8}]}], [{"artifacts": []}], [[{"message": "annotation"}]]):
            with self.subTest(pages=pages):
                responses = [CompletedProcess([], 1, json.dumps(pages), GH_CONNECTION_ERROR),
                             CompletedProcess([], 0, json.dumps(fresh), "")]
                with (patch("subprocess.run", side_effect=responses) as gh, patch("time.sleep") as sleep,
                      redirect_stderr(StringIO())):
                    result = WATCHER["read_api"]("repos/example/repo/actions/runs/9/jobs", paginate=True)
                self.assertEqual(result, fresh)
                self.assertEqual(gh.call_args_list[0], gh.call_args_list[1])
                sleep.assert_called_once_with(2)

    def test_interrupted_slurp_discards_every_page_and_restarts_from_the_first(self):
        endpoint = "repos/example/repo/actions/runs/9/attempts/1/jobs?per_page=30"
        fresh = [{"jobs": [{"id": 19}]}]
        for stdout in ("", "[]", '[{"jobs":[{"id":8}]}]', '[{"jobs":', '[{"jobs":[{"name":"still'):
            with self.subTest(stdout=stdout):
                responses = [CompletedProcess([], 1, stdout, "unexpected end of JSON input\n"),
                             CompletedProcess([], 0, json.dumps(fresh), "")]
                with (patch("subprocess.run", side_effect=responses) as gh, patch("time.sleep") as sleep,
                      redirect_stderr(StringIO())):
                    self.assertEqual(WATCHER["read_api"](endpoint, paginate=True), fresh)
                self.assertEqual([c.args[0] for c in gh.call_args_list],
                                 [["gh", "api", "--method", "GET", "--paginate", "--slurp", endpoint]] * 2)
                sleep.assert_called_once_with(2)

    def test_paginated_errors_do_not_hide_invalid_pages_or_http_responses(self):
        for body, reason in (('[{"message":"denied"}]', GH_CONNECTION_ERROR), ('[{"jobs":', GH_CONNECTION_ERROR),
                             ('[{"message":"denied"}]', "unexpected end of JSON input"),
                             ('[malformed]', "unexpected end of JSON input"),
                             ('[]', "unexpected end of JSON input (HTTP 403)"),
                             ('[[42]]', GH_CONNECTION_ERROR), ('[{"jobs":[false]}]', GH_CONNECTION_ERROR),
                             ('[]', "gh: Forbidden (HTTP 403)"), ('[]', "certificate verification failed")):
            with self.subTest(body=body, reason=reason):
                response = CompletedProcess([], 1, body, reason)
                with (patch("subprocess.run", return_value=response) as gh, patch("time.sleep") as sleep,
                      self.assertRaises(WATCHER["GhApiError"]) as failure):
                    WATCHER["read_api"]("repos/example/repo/actions/runs/9/jobs", paginate=True)
                self.assertFalse(failure.exception.transient_transport)
                gh.assert_called_once()
                sleep.assert_not_called()

    def test_windows_connection_timeout_and_gateway_share_ordered_get_retries(self):
        endpoint = "repos/example/repo/actions/runs/9"
        responses = [
            CompletedProcess([], 1, stdout="", stderr=WINSOCK_DIAL_TIMEOUT),
            CompletedProcess([], 1, stdout='{"message":"Bad Gateway"}', stderr="gh: Bad Gateway (HTTP 502)"),
            CompletedProcess([], 0, stdout='{"id": 9}', stderr=""),
        ]
        with (patch("subprocess.run", side_effect=responses) as gh, patch("time.sleep") as sleep,
              redirect_stderr(StringIO()) as diagnostics):
            self.assertEqual(WATCHER["read_api"](endpoint, timeout=8), {"id": 9})
        self.assertEqual([call.args[0] for call in gh.call_args_list],
                         [["gh", "api", "--method", "GET", endpoint]] * 3)
        self.assertEqual([call.kwargs["timeout"] for call in gh.call_args_list], [8] * 3)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5])
        self.assertIn("transient connection error. Retrying in 2s", diagnostics.getvalue())
        self.assertIn("returned HTTP 502. Retrying in 5s", diagnostics.getvalue())

    def test_transient_transport_retry_is_bounded(self):
        response = CompletedProcess([], 1, stdout="", stderr=WINSOCK_DIAL_TIMEOUT)
        with (patch("subprocess.run", return_value=response) as gh, patch("time.sleep") as sleep,
              redirect_stderr(StringIO()), self.assertRaises(WATCHER["GhApiError"])):
            WATCHER["read_api"]("repos/example/repo/actions/runs/9")
        self.assertEqual(gh.call_count, 3)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5])

    def test_nontransport_stderr_and_invalid_json_are_not_retried(self):
        cases = [
            (1, "", 'Get "https://api.github.com/": x509: certificate signed by unknown authority'),
            (1, "", "gh: Log in with gh auth login"),
            (1, "", "unexpected end of JSON input"),
            (1, WINSOCK_DIAL_TIMEOUT, ""),  # A response body is not a transport error.
            (1, "", WINSOCK_DIAL_TIMEOUT + " (HTTP 403)"),
            (1, "", GH_CONNECTION_ERROR + "\ncertificate validation failed"),
            (1, "", GH_CONNECTION_ERROR.replace("api.github.com", "another.example")),
            (1, '{"message":"access denied"}', GH_CONNECTION_ERROR),
            (1, "[]", GH_CONNECTION_ERROR),
            (0, "{not-json", ""),
        ]
        for code, stdout, stderr in cases:
            with self.subTest(code=code, stderr=stderr):
                response = CompletedProcess([], code, stdout=stdout, stderr=stderr)
                with (patch("subprocess.run", return_value=response) as gh, patch("time.sleep") as sleep,
                      self.assertRaises(RuntimeError)):
                    WATCHER["read_api"]("repos/example/repo/actions/runs/9")
                gh.assert_called_once()
                sleep.assert_not_called()

    def test_transport_failure_during_api_post_is_never_retried(self):
        for endpoint in ("repos/example/repo/actions/jobs/9/rerun",
                         "repos/example/repo/actions/workflows/ci.yml/dispatches"):
            with self.subTest(endpoint=endpoint):
                response = CompletedProcess([], 1, stdout="", stderr=WINSOCK_DIAL_TIMEOUT.replace("Get", "Post", 1))
                arguments = ["api", "--method", "POST", endpoint]
                with (patch("subprocess.run", return_value=response) as gh, patch("time.sleep") as sleep,
                      self.assertRaises(WATCHER["GhApiError"]) as failure):
                    WATCHER["run_gh"](arguments)
                self.assertFalse(failure.exception.transient_transport)
                self.assertEqual([call.args[0] for call in gh.call_args_list], [["gh", *arguments]])
                sleep.assert_not_called()

    def test_monitor_rereads_the_exact_run_after_a_connection_loss_mid_snapshot(self):
        run = {"id": 9, "run_attempt": 1, "name": "Release", "status": "completed", "conclusion": "success"}
        outage = CompletedProcess([], 1, "[]", GH_CONNECTION_ERROR.replace("\n", "\r\n"))
        cut_page = CompletedProcess([], 1, '[{"jobs":[{"id":8}]}]', "unexpected end of JSON input")
        reads = [CompletedProcess([], 0, json.dumps(run), ""), outage, outage, cut_page,
                 CompletedProcess([], 0, json.dumps({**run, "conclusion": "failure"}), ""),
                 CompletedProcess([], 0, '[{"jobs":[]}]', "")]
        args = ["status", "--repo", "example/repo", "--run", "9", "--until-terminal", "--settle-seconds", "0"]
        with (patch("sys.argv", args), patch("subprocess.run", side_effect=reads) as gh,
              patch("time.sleep") as sleep, redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err):
            self.assertEqual(WATCHER["main"](), 1)
        self.assertIn("failed run: Release", out.getvalue() + err.getvalue())
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5, 20])
        base = "repos/example/repo/actions/runs/9"
        jobs = f"{base}/attempts/1/jobs?per_page=30"
        self.assertEqual([c.args[0][-1] for c in gh.call_args_list], [base, jobs, jobs, jobs, base, jobs])
        self.assertTrue(all(c.args[0][1:4] == ["api", "--method", "GET"] for c in gh.call_args_list))

    def test_monitor_refreshes_a_new_rerun_when_its_job_inventory_is_not_visible_yet(self):
        run = {"id": 9, "run_attempt": 2, "name": "CI", "status": "queued", "conclusion": None}
        finished = {**run, "status": "completed", "conclusion": "success"}
        reads = [CompletedProcess([], 0, json.dumps(run), ""),
                 CompletedProcess([], 1, "[]", "gh: Not Found (HTTP 404)"),
                 CompletedProcess([], 0, json.dumps(finished), ""),
                 CompletedProcess([], 0, '[{"jobs":[]}]', ""),
                 CompletedProcess([], 0, '[{"jobs":[]}]', "")]
        args = ["status", "--repo", "example/repo", "--run", "9", "--settle-seconds", "0"]
        with (patch("sys.argv", args), patch("subprocess.run", side_effect=reads) as gh,
              patch("time.sleep") as sleep, redirect_stdout(StringIO()), redirect_stderr(StringIO()) as err):
            self.assertEqual(WATCHER["main"](), 0)
        self.assertIn("attempt 2 jobs", err.getvalue())
        sleep.assert_called_once_with(20)
        base = "repos/example/repo/actions/runs/9"
        jobs = f"{base}/attempts/2/jobs?per_page=30"
        self.assertEqual([c.args[0][-1] for c in gh.call_args_list],
                         [base, jobs, base, jobs, f"{base}/jobs?filter=all&per_page=30"])
        self.assertTrue(all(c.args[0][1:4] == ["api", "--method", "GET"] for c in gh.call_args_list))

    def test_inventory_visibility_grace_is_limited_to_one_new_active_rerun_read(self):
        main = WATCHER["main"]
        for attempt, state, flags, status, expected_reads in (
                (2, "queued", [], 404, 2), (1, "queued", [], 404, 1), (2, "completed", [], 404, 1),
                (2, "queued", ["--once"], 404, 1), (2, "queued", ["--timeout-seconds", "60"], 404, 1),
                (2, "queued", [], 403, 1)):
            run = {"id": 9, "run_attempt": attempt, "name": "CI", "status": state}
            args = ["status", "--repo", "example/repo", "--run", "9", *flags]
            reads = Mock(side_effect=[run] * expected_reads)
            jobs = Mock(side_effect=WATCHER["GhApiError"]("unavailable", status))
            with (self.subTest(args=args, state=state, attempt=attempt, status=status),
                  patch("sys.argv", args), patch("time.sleep") as sleep, redirect_stderr(StringIO()),
                  patch.dict(main.__globals__, {"read_run": reads, "read_attempt_jobs": jobs})):
                self.assertEqual(main(), 2)
            self.assertEqual(reads.call_count, expected_reads)
            self.assertEqual(jobs.call_count, expected_reads)
            self.assertEqual(sleep.call_count, expected_reads - 1)

    def test_monitor_outage_keeps_the_resolved_commit_and_restarts_settling(self):
        main = WATCHER["main"]
        resolve = Mock(return_value="a" * 40)
        ok = [{"id": 8, "status": "completed", "conclusion": "success"}]
        reads = Mock(side_effect=[ok, TimeoutExpired("gh", 60), WATCHER["GhApiError"]("busy", 503), ok, ok])
        now = 0

        def sleep(seconds):
            nonlocal now
            now += seconds

        args = ["status", "--repo", "example/repo", "--commit", "main", "--settle-seconds", "20"]
        with (patch("sys.argv", args), patch("time.sleep", side_effect=sleep),
              patch("time.monotonic", side_effect=lambda: now), redirect_stdout(StringIO()),
              redirect_stderr(StringIO()), patch.dict(main.__globals__, {
                  "resolve_commit": resolve, "read_head_runs": reads,
              })):
            self.assertEqual(main(), 0)
        resolve.assert_called_once_with("example/repo", "main")
        self.assertEqual([call.args[1] for call in reads.call_args_list], ["a" * 40] * 5)
        self.assertEqual(now, 80)

    def test_pr_recovery_discards_the_partial_head_and_rechecks_after_a_disconnect(self):
        def response(data):
            return CompletedProcess([], 0, json.dumps(data), "")

        lost = CompletedProcess([], 1, "", GH_CONNECTION_ERROR)
        reads = [lost, response({"headRefOid": "a" * 40}), lost, response({"headRefOid": "b" * 40}),
                 response([{"state": "SUCCESS", "name": "CI"}]), response({"workflow_runs": []})]
        args = ["status", "--repo", "example/repo", "--pr", "7", "--settle-seconds", "0"]
        with (patch("sys.argv", args), patch("subprocess.run", side_effect=reads) as gh,
              patch("time.sleep") as sleep, redirect_stdout(StringIO()) as output, redirect_stderr(StringIO())):
            self.assertEqual(WATCHER["main"](), 0)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [20, 20])
        self.assertIn("head_sha=" + "b" * 40, gh.call_args_list[-1].args[0][-1])
        self.assertIn("head=bbbbbbbb", output.getvalue())
        self.assertNotIn("head=aaaaaaaa", output.getvalue())

    def test_new_pr_head_without_checks_waits_even_if_a_push_run_is_green(self):
        args = ["status", "--repo", "example/repo", "--pr", "7", "--settle-seconds", "0"]
        pending = CompletedProcess([], 1, "", "no checks reported on the 'feature/client' branch\n")
        empty = CompletedProcess([], 0, "[]", "")
        head = {"headRefOid": "a" * 40, "headRefName": "feature/client", "state": "OPEN"}
        meta = CompletedProcess([], 0, json.dumps(head), "")
        fresh = CompletedProcess([], 0, json.dumps({**head, "headRefOid": "b" * 40}), "")
        checks = CompletedProcess([], 0, '[{"state":"SUCCESS","name":"CI"}]', "")
        runs = CompletedProcess([], 0, '{"workflow_runs":[{"id":9,"status":"completed","conclusion":"success"}]}', "")
        for first in (pending, empty):
            for once in (True, False):
                reads = [meta, first, runs, fresh, checks, runs]
                with (self.subTest(first=first, once=once),
                      patch("sys.argv", [*args, "--once" if once else "--until-terminal"]),
                      patch("subprocess.run", side_effect=reads) as gh, patch("time.sleep") as wait,
                      redirect_stdout(StringIO()) as output, redirect_stderr(StringIO())):
                    self.assertEqual(WATCHER["main"](), 8 if once else 0)
                    self.assertEqual(wait.call_count, 0 if once else 1)
                    self.assertNotIn("complete: PR #7 head=aaaaaaaa", output.getvalue())
                    if not once:
                        self.assertIn("head_sha=" + "b" * 40, gh.call_args_list[-1].args[0][-1])
                        self.assertIn("complete: PR #7 head=bbbbbbbb", output.getvalue())

    def test_empty_pr_check_message_does_not_hide_other_errors(self):
        message = "no checks reported on the 'feature/client' branch"
        for command, detail in ((["pr", "view"], message), (["api", "--method", "POST"], message),
                                (["pr", "checks"], message + " (HTTP 403)")):
            with (self.subTest(command=command), self.assertRaises(RuntimeError),
                  patch("subprocess.run", return_value=CompletedProcess([], 1, "", detail))):
                WATCHER["run_gh"](command)

    def test_interrupted_pr_graphql_read_refreshes_the_entire_snapshot(self):
        failures = (PR_DIAL_TIMEOUT, *(PR_SERVER_ERROR.replace("500", str(code)) for code in (500, 502, 503, 504)))
        for command, detail in product(("view", "checks"), failures):
            lost = CompletedProcess([], 1, "", detail)
            old = CompletedProcess([], 0, json.dumps({"headRefOid": "a" * 40}), "")
            fresh = CompletedProcess([], 0, json.dumps({"headRefOid": "b" * 40}), "")
            checks = CompletedProcess([], 0, '[{"state": "SUCCESS", "name": "CI"}]', "")
            runs = CompletedProcess([], 0, '{"workflow_runs": []}', "")
            reads = ([old] if command == "checks" else []) + [lost, fresh, checks, runs]
            args = ["status", "--repo", "example/repo", "--pr", "7", "--until-terminal", "--settle-seconds", "0"]
            with (self.subTest(command=command, detail=detail), patch("sys.argv", args),
                  patch("subprocess.run", side_effect=reads) as gh, patch("time.sleep") as sleep,
                  redirect_stdout(StringIO()) as output, redirect_stderr(StringIO())):
                self.assertEqual(WATCHER["main"](), 0)
                sleep.assert_called_once_with(20)
                self.assertIn("head_sha=" + "b" * 40, gh.call_args_list[-1].args[0][-1])
                self.assertIn("head=bbbbbbbb", output.getvalue())
                self.assertNotIn("head=aaaaaaaa", output.getvalue())

    def test_pr_graphql_retry_excludes_writes_wrong_endpoints_and_permanent_errors(self):
        read = ["pr", "view", "7", "--json", "headRefOid"]
        for command, error in (
            (["api", "--method", "POST", "graphql"], PR_DIAL_TIMEOUT),
            (["pr", "merge", "7"], PR_DIAL_TIMEOUT),
            (["pr", "merge", "7"], PR_SERVER_ERROR),
            (["api", "--method", "POST", "graphql"], PR_SERVER_ERROR),
            (read, PR_SERVER_ERROR.replace("api.github.com", "another.example")),
            (read, PR_SERVER_ERROR.replace("500", "403")),
            (read, PR_SERVER_ERROR.replace("500", "429")),
            (read, PR_SERVER_ERROR + " (HTTP 403)"),
            (read, PR_DIAL_TIMEOUT.replace("api.github.com", "another.example")),
            (read, PR_DIAL_TIMEOUT.replace("/graphql", "/repos/example/repo")),
            (read, PR_DIAL_TIMEOUT + " (HTTP 403)"),
            (read, 'Post "https://api.github.com/graphql": x509: certificate expired'),
        ):
            with (self.subTest(command=command, error=error),
                  patch("subprocess.run", return_value=CompletedProcess([], 1, "", error)) as gh,
                  self.assertRaises(RuntimeError) as exc):
                WATCHER["run_gh"](command)
            self.assertFalse(getattr(exc.exception, "transient_transport", False))
            gh.assert_called_once()

    def test_graphql_server_error_rejects_partial_pr_and_never_retries_once(self):
        command = ["pr", "view", "7", "--json", "headRefOid"]
        partial = CompletedProcess([], 1, '{"headRefOid":"partial"}', PR_SERVER_ERROR)
        with (patch("subprocess.run", return_value=partial), self.assertRaises(RuntimeError) as exc):
            WATCHER["run_gh"](command)
        self.assertFalse(getattr(exc.exception, "transient_transport", False))

        args = ["status", "--repo", "example/repo", "--pr", "7", "--once"]
        with (patch("sys.argv", args), patch("time.sleep") as wait,
              patch("subprocess.run", return_value=CompletedProcess([], 1, "", PR_SERVER_ERROR)) as gh,
              redirect_stdout(StringIO()), redirect_stderr(StringIO())):
            self.assertNotEqual(WATCHER["main"](), 0)
        gh.assert_called_once()
        wait.assert_not_called()

    def test_continuous_monitor_reports_permanent_failures_immediately(self):
        for stderr in ("gh: Forbidden (HTTP 403)", "Get \"https://api.github.com/\": x509: certificate expired"):
            args = ["status", "--repo", "example/repo", "--run", "9", "--until-terminal"]
            with (self.subTest(stderr=stderr), patch("sys.argv", args),
                  patch("subprocess.run", side_effect=[CompletedProcess([], 1, "", stderr)]) as gh,
                  patch("time.sleep") as sleep, redirect_stderr(StringIO())):
                self.assertEqual(WATCHER["main"](), 2)
                gh.assert_called_once()
                sleep.assert_not_called()

    def test_cli_connection_loss_never_replays_a_mutation_or_extends_a_bounded_read(self):
        failure = CompletedProcess([], 1, "", GH_CONNECTION_ERROR)
        with (patch("subprocess.run", return_value=failure) as gh, self.assertRaises(WATCHER["GhApiError"]) as err):
            WATCHER["run_gh"](["api", "--method", "POST", "repos/example/repo/actions/jobs/9/rerun"])
        self.assertFalse(err.exception.transient_transport)
        gh.assert_called_once()
        for flags in (["--once"], ["--timeout-seconds", "60"]):
            args = ["status", "--repo", "example/repo", "--run", "9", *flags]
            with (self.subTest(flags=flags), patch("sys.argv", args),
                  patch("subprocess.run", side_effect=[failure] * 3) as gh,
                  patch("time.sleep") as sleep, redirect_stderr(StringIO())):
                self.assertEqual(WATCHER["main"](), 2)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5])
                self.assertEqual(gh.call_count, 3)

    def test_contract_preflight_reports_the_source_step(self):
        for name in ("Check pinned REST contract before native tool setup", "Verify the selected source revision",
                     "Check cross-repository CI and release policy before compiling",
                     "Select the release validator from the checked source",
                     "Verify the release inventory and BSD artifact routes"):
            with self.subTest(name=name):
                self.assertEqual(WATCHER["failure_kind"]({
                    "conclusion": "failure", "steps": [{"name": name, "conclusion": "failure"}],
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

    def test_cancelled_pr_check_reports_confirmed_cause_once_without_changing_failure(self):
        main = WATCHER["main"]
        link = "https://github.com/Example/Repo/actions/runs/9/job/31?check_suite_focus=true"
        check = {"name": "Portability", "state": "CANCELLED", "link": link}
        pr = {"headRefOid": "a" * 40}
        snapshots = Mock(side_effect=[(pr, [check, {"state": "QUEUED"}], []), (pr, [check], [])])
        message = WATCHER["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]
        job = {"id": 31, "run_id": 9, "head_sha": pr["headRefOid"], "status": "completed",
               "conclusion": "cancelled", "runner_id": 0, "steps": []}
        api = Mock(side_effect=[job, [[{"annotation_level": "failure", "message": message}]]])
        with (patch("sys.argv", ["status", "--repo", "example/repo", "--pr", "112"]),
              patch("time.sleep"), patch.dict(main.__globals__, {"snapshot_pr": snapshots, "read_api": api,
                                                                  "run_gh": Mock(side_effect=AssertionError)}),
              redirect_stdout(StringIO()) as output):
            self.assertEqual(main(), 1)
        self.assertEqual([call.args[0] for call in api.call_args_list], [
            "repos/example/repo/actions/jobs/31", "repos/example/repo/check-runs/31/annotations?per_page=100",
        ])
        self.assertEqual(output.getvalue().count(f"failed check: Portability {link}"), 1)
        self.assertEqual(output.getvalue().count("Portability job=31 cause=hosted-runner-assignment"), 1)

    def test_cancelled_check_requires_exact_unassigned_job_before_reading_annotations(self):
        report = WATCHER["report_check_cancellations"]
        check = {"state": "CANCELLED", "link": "https://github.com/example/repo/actions/runs/9/job/31"}
        job = {"id": 31, "run_id": 9, "head_sha": "a" * 40, "status": "completed", "conclusion": "cancelled"}
        for changes in ({"id": 32}, {"run_id": 10}, {"head_sha": "b" * 40}, {"status": "in_progress"},
                        {"conclusion": "failure"}, {"runner_id": 22}, {"runner_id": False}, {"steps": [{}]},
                        {"steps": None}, {"runner_id": None}):
            api = Mock(return_value={**job, "runner_id": 0, "steps": [], **changes})
            with self.subTest(changes=changes), patch.dict(report.__globals__, {"read_api": api}):
                report("example/repo", job["head_sha"], [check], set())
                api.assert_called_once_with("repos/example/repo/actions/jobs/31")

    def test_cancelled_check_lookups_are_local_bounded_and_best_effort(self):
        report = WATCHER["report_check_cancellations"]
        link = "https://github.com/example/repo/actions/runs/9/job/"
        checks = [{"state": "FAILURE", "link": link + "1"}]
        checks.extend({"state": "CANCELLED", "link": url} for url in (
            link.replace("example", "other") + "2", link.replace("github.com", "github.com.invalid") + "3",
            link + "4/extra", link + "5?redirect=other", link + "9" * 5000,
        ))
        limit = WATCHER["CHECK_CANCELLATION_LIMIT"]
        checks.extend({"state": "CANCELLED", "link": link + str(i)} for i in range(10, 12 + limit))
        api = Mock(side_effect=[RuntimeError("HTTP 403"), *([None] * (limit - 1))])
        seen = set()
        with patch.dict(report.__globals__, {"read_api": api}), redirect_stdout(StringIO()) as output:
            report("example/repo", "a" * 40, checks, seen)
            report("example/repo", "a" * 40, checks, seen)
        self.assertEqual(seen, set(range(10, 10 + limit)))
        self.assertEqual(api.call_count, limit)
        self.assertEqual(output.getvalue(), "")

    def test_mixed_results_report_early_and_keep_observing_visible_siblings(self):
        main = WATCHER["main"]
        source = "a" * 40
        mac = {"name": "macos-15", "state": "CANCELLED", "link": "https://example.com/jobs/8"}
        failed = {"id": 8, "name": "Mac", "status": "completed", "conclusion": "failure",
                  "html_url": "https://example.com/runs/8"}
        active = {"id": 9, "name": "Linux", "status": "in_progress"}
        complete = {**active, "status": "completed", "conclusion": "success"}
        for mode, target in (("--pr", "112"), ("--commit", source)):
            for flags in ([], ["--until-terminal"], ["--once"], ["--fail-fast"]):
                with self.subTest(mode=mode, flags=flags):
                    snapshots = Mock(side_effect=[
                        ({"headRefOid": source}, [mac], [active]),
                        ({"headRefOid": source}, [mac, {"state": "SUCCESS"}], [active]),
                        ({"headRefOid": source}, [mac], [complete]),
                    ])
                    runs = Mock(side_effect=[[failed, active], [failed, complete]])
                    output = StringIO()
                    message = ("failed check: macos-15 " + mac["link"] if mode == "--pr"
                               else "failed run: Mac " + failed["html_url"])

                    def observe_wait(_):
                        self.assertIn(message, output.getvalue())

                    argv = ["status", "--repo", "example/repo", mode, target, *flags]
                    with (patch("sys.argv", argv), patch("time.sleep", side_effect=observe_wait) as wait,
                          patch.dict(main.__globals__, {"snapshot_pr": snapshots, "resolve_commit": Mock(return_value=source),
                                                       "read_head_runs": runs, "run_gh": Mock(side_effect=AssertionError)}),
                          redirect_stdout(output)):
                        self.assertEqual(main(), 1)
                    self.assertEqual(output.getvalue().count(message), 1)
                    early = "--once" in flags or "--fail-fast" in flags
                    self.assertEqual(wait.call_count, 0 if early else (2 if mode == "--pr" else 1))

    def test_pr_observer_replaces_a_superseded_failure_with_the_new_head(self):
        main = WATCHER["main"]
        failed = {"name": "Mac", "state": "CANCELLED"}
        snapshots = Mock(side_effect=[
            ({"headRefOid": "a" * 40}, [{**failed, "link": "jobs/1"}, {"state": "QUEUED"}], []),
            ({"headRefOid": "a" * 40}, [{**failed, "link": "jobs/2"}, {"state": "QUEUED"}], []),
            ({"headRefOid": "b" * 40}, [{"name": "Mac", "state": "SUCCESS"}], []),
        ])
        with (patch("sys.argv", ["status", "--repo", "example/repo", "--pr", "112", "--settle-seconds", "0"]),
              patch("time.sleep"), patch.dict(main.__globals__, {"snapshot_pr": snapshots}),
              redirect_stdout(StringIO()) as output):
            self.assertEqual(main(), 0)
        self.assertIn("failed check: Mac jobs/1", output.getvalue())
        self.assertIn("failed check: Mac jobs/2", output.getvalue())
        self.assertIn("complete: PR #112 head=bbbbbbbb", output.getvalue())

    def test_pr_snapshot_tracks_mergeability_without_restarting_settle(self):
        main = WATCHER["main"]
        blocked = {"headRefOid": "a" * 40, "mergeStateStatus": "BLOCKED", "mergeable": "MERGEABLE"}
        clean = {**blocked, "mergeStateStatus": "CLEAN"}
        checks = [{"name": "Mac", "state": "SUCCESS"}]
        runs = [{"id": 9, "status": "completed", "conclusion": "success"}]
        snapshots = Mock(side_effect=[(pr, checks, runs) for pr in (blocked, blocked.copy(), clean)])
        write = Mock()
        argv = ["status", "--repo", "example/repo", "--pr", "112", "--until-terminal",
                "--snapshot", "status.json", "--interval-seconds", "20", "--settle-seconds", "40"]
        with (patch("sys.argv", argv), patch("time.sleep"), patch("time.monotonic", side_effect=[0, 0, 20, 40]),
              patch.dict(main.__globals__, {"snapshot_pr": snapshots, "resolve_snapshot": lambda path: path,
                                           "write_snapshot": write}), redirect_stdout(StringIO()) as output):
            self.assertEqual(main(), 0)
        self.assertEqual([call.args[1]["pullRequest"] for call in write.call_args_list], [blocked, clean])
        self.assertEqual(output.getvalue().count("checks[passed=1]"), 1)
        self.assertIn("merge=CLEAN/MERGEABLE", output.getvalue())

    def test_watches_wait_for_terminal_status_unless_a_snapshot_or_observation_window_is_requested(self):
        main = WATCHER["main"]
        source = "a" * 40
        cases = (
            ("--pr", "112", [], "success", 0, 1300),
            ("--commit", source, [], "success", 0, 1300),
            ("--run", "9", [], "failure", 1, 1260),
            ("--pr", "112", ["--once"], "success", 8, 0),
            ("--pr", "112", ["--timeout-seconds", "60"], "success", 3, 60),
            ("--pr", "112", ["--until-terminal"], "success", 0, 1300),
            ("--pr", "112", ["--until-terminal"], "failure", 1, 1260),
            ("--commit", source, ["--until-terminal"], "success", 0, 1300),
            ("--run", "9", ["--until-terminal"], "failure", 1, 1260),
        )
        for mode, target, flags, result, expected, final_time in cases:
            with self.subTest(mode=mode, flags=flags, result=result):
                now = 0.0

                def sleep(interval):
                    nonlocal now
                    self.assertEqual(interval, 20.0)
                    now += interval

                def read_run(*_):
                    return {"id": 9, "run_attempt": 1, "head_sha": source, "name": "TLS Archive CI",
                            "status": "in_progress" if now < 1260 else "completed",
                            "conclusion": None if now < 1260 else result}

                def read_pr(*_):
                    state = "IN_PROGRESS" if now < 1260 else result.upper()
                    return {"headRefOid": source}, [{"name": "Native archive tests", "state": state}], [read_run()]

                mutation = Mock()
                argv = ["gh-actions-status.py", mode, target, "--repo", "example/repo", *flags]
                with (patch("sys.argv", argv), patch("time.monotonic", side_effect=lambda: now),
                      patch("time.sleep", side_effect=sleep), patch.dict(main.__globals__, {
                          "snapshot_pr": read_pr, "read_run": read_run,
                          "resolve_commit": Mock(return_value=source), "read_head_runs": lambda *_: [read_run()],
                          "read_attempt_jobs": Mock(return_value=[]), "previous_jobs": Mock(return_value=[]),
                          "retry_job": mutation, "dispatch_diagnostic": mutation, "dispatch_rust_validation": mutation,
                      }), redirect_stdout(StringIO()), redirect_stderr(StringIO())):
                    self.assertEqual(main(), expected)
                self.assertEqual(now, final_time)
                mutation.assert_not_called()

    def test_until_terminal_rejects_conflicting_observation_and_mutation_options(self):
        main = WATCHER["main"]
        cases = (
            ["--pr", "112", "--once"],
            ["--run", "9", "--retry-job", "10", "--attempt", "1"],
            ["--dispatch-arm64", "example"],
            ["--dispatch-ci", "linux-rest"],
            ["--dispatch-platforms", "macos"],
        )
        for selection in cases:
            with self.subTest(selection=selection), redirect_stderr(StringIO()) as stderr:
                with patch("sys.argv", ["gh-actions-status.py", "--until-terminal", *selection]):
                    self.assertEqual(main(), 2)
                self.assertIn("--until-terminal requires PR, commit or run monitoring", stderr.getvalue())
            if "--once" not in selection:
                with (patch("sys.argv", ["gh-actions-status.py", "--fail-fast", *selection]),
                      redirect_stderr(StringIO()) as error):
                    self.assertEqual(main(), 2)
                    self.assertIn("--fail-fast requires PR, commit or run monitoring", error.getvalue())
        with (patch("sys.argv", ["gh-actions-status.py", "--commit", "main", "--until-terminal", "--timeout-seconds", "10"]),
              redirect_stderr(StringIO()), self.assertRaises(SystemExit) as failure):
            main()
        self.assertEqual(failure.exception.code, 2)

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


class TestPushWorkflowScope(unittest.TestCase):
    source = "a" * 40
    repo = "example/repo"
    files = ["ci.yml", "codeql.yml", "optional-platforms.yml"]

    def test_a_known_failure_does_not_wait_forever_for_an_absent_push_workflow(self):
        main = WATCHER["main"]
        failed = self.run_row("ci.yml", status="completed", conclusion="failure")
        argv = ["status", "--repo", self.repo, "--commit", self.source, "--push-branch", "main",
                "--push-workflow", "ci.yml", "--push-workflow", "codeql.yml"]
        with (patch("sys.argv", argv), patch("time.sleep", side_effect=AssertionError),
              patch.dict(main.__globals__, {"resolve_commit": Mock(return_value=self.source),
                                            "read_push_workflows": Mock(return_value=([failed], ["codeql.yml"]))}),
              redirect_stdout(StringIO()) as output):
            self.assertEqual(main(), 1)
        self.assertIn("awaiting push workflows: codeql.yml", output.getvalue())
        self.assertIn("failed run: ci.yml", output.getvalue())

    def run_row(self, file, **overrides):
        return {
            "id": self.files.index(file) + 10, "run_number": 5, "run_attempt": 1,
            "head_sha": self.source, "head_branch": "main", "event": "push",
            "path": f".github/workflows/{file}", "name": file, "status": "completed", "conclusion": "success",
        } | overrides

    def test_scoped_inventory_requires_every_latest_success_and_ignores_unrelated_runs(self):
        main = WATCHER["main"]
        dynamic = {"id": 99, "path": "dynamic/dependabot/dependabot-updates",
                   "event": "dynamic", "status": "completed", "conclusion": "failure"}
        for scenario, expected in (("success", 0), ("missing", 8), ("queued", 8),
                                   ("failure", 1), ("skipped", 1), ("default", 1)):
            with self.subTest(scenario=scenario), TemporaryDirectory() as directory:
                snapshot = Path(directory) / "source.json"
                base = ["gh-actions-status.py", "--commit", self.source, "--repo", self.repo,
                        "--once", "--snapshot", str(snapshot)]
                scoped = ["--push-branch", "main", *[option for name in self.files
                          for option in ("--push-workflow", name)]]
                latest = self.run_row(self.files[0], id=1, run_number=6, run_attempt=2)
                if scenario == "queued":
                    latest.update(status="queued", conclusion=None)
                elif scenario in ("failure", "skipped"):
                    latest.update(conclusion=scenario)
                inventory = {
                    self.files[0]: [self.run_row(self.files[0], run_attempt=17), latest, dict(latest),
                                    {**latest, "run_attempt": 1, "status": "completed", "conclusion": "success"}],
                    self.files[1]: [self.run_row(self.files[1])],
                    self.files[2]: [] if scenario == "missing" else [self.run_row(self.files[2])],
                }

                def api(endpoint):
                    if scenario == "default":
                        self.assertTrue(endpoint.startswith(f"repos/{self.repo}/actions/runs?"))
                        return {"workflow_runs": [dynamic]}
                    prefix = f"repos/{self.repo}/actions/workflows/"
                    self.assertTrue(endpoint.startswith(prefix))
                    workflow, search = endpoint.removeprefix(prefix).split("/runs?")
                    self.assertEqual(search, f"head_sha={self.source}&branch=main&event=push&per_page=100")
                    rows = inventory[workflow]
                    return {"total_count": len(rows), "workflow_runs": rows}

                api_mock = Mock(side_effect=api)
                with (patch("sys.argv", base + ([] if scenario == "default" else scoped)),
                      patch.dict(main.__globals__, {"read_api": api_mock,
                          "resolve_commit": Mock(return_value=self.source), "resolve_snapshot": lambda path: path}),
                      redirect_stdout(StringIO()) as display, redirect_stderr(StringIO())):
                    self.assertEqual(main(), expected)
                data = json.loads(snapshot.read_bytes())
                if scenario == "default":
                    self.assertEqual(data["runs"], [dynamic])
                    self.assertNotIn("pushScope", data)
                    continue
                self.assertEqual(api_mock.call_count, len(self.files))
                self.assertEqual(data["runs"][0]["run_attempt"], 2)
                self.assertEqual(data["pushScope"], {"branch": "main", "workflows": self.files,
                                 "missing": [self.files[2]] if scenario == "missing" else []})
                if scenario == "missing":
                    self.assertIn("awaiting push workflows: optional-platforms.yml", display.getvalue())
                if scenario in ("failure", "skipped"):
                    self.assertIn("failed run: ci.yml", display.getvalue())

    def test_rejects_incomplete_foreign_and_conflicting_push_inventories(self):
        read = WATCHER["read_push_workflows"]
        row = self.run_row(self.files[0])
        cases = [
            (2, [row], "Incomplete"),
            (1, [{**row, "head_sha": "b" * 40}], "identity"),
            (1, [{**row, "head_branch": "other"}], "identity"),
            (1, [{**row, "event": "dynamic"}], "identity"),
            (1, [{**row, "path": "dynamic/dependabot/dependabot-updates"}], "identity"),
            (1, [{**row, "conclusion": None}], "state"),
            (2, [row, {**row, "conclusion": "failure"}], "Inconsistent"),
            (2, [row, {**row, "id": 99, "run_attempt": 2}], "Inconsistent"),
        ]
        for count, rows, error in cases:
            with (self.subTest(rows=rows), patch.dict(read.__globals__, {"read_api": Mock(
                    return_value={"total_count": count, "workflow_runs": rows})}),
                    self.assertRaisesRegex(RuntimeError, error)):
                read(self.repo, self.source, "main", self.files[:1])

    def test_push_scope_requires_distinct_files_an_exact_branch_and_commit_mode(self):
        main = WATCHER["main"]
        for args in (["--pr", "9", "--push-branch", "main", "--push-workflow", "ci.yml"],
                     ["--commit", self.source, "--push-branch", "main"],
                     ["--commit", self.source, "--push-workflow", "ci.yml"],
                     ["--commit", self.source, "--push-branch", "main", "--push-workflow", "ci.yml",
                      "--push-workflow", "ci.yml"],
                     ["--commit", self.source, "--push-branch", "main", "--push-workflow", "../ci.yml"]):
            api = Mock()
            with (self.subTest(args=args), patch("sys.argv", ["gh-actions-status.py", *args]),
                  patch.dict(main.__globals__, {"read_api": api}), redirect_stderr(StringIO())):
                self.assertEqual(main(), 2)
            api.assert_not_called()


class TestRetrySource(unittest.TestCase):
    repo = "emulebb/emulebb-rust"
    ref = "dependabot/npm_and_yarn/webui/update"
    sha = "a" * 40

    def setUp(self):
        owner = {"full_name": self.repo}
        head = {"ref": self.ref, "sha": self.sha, "repo": owner}
        base = {"ref": "main", "sha": "b" * 40, "repo": owner}
        self.pr = {"number": 596, "head": head, "base": base, "state": "open"}
        self.run = {"id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure",
                    "event": "pull_request", "repository": owner, "head_repository": owner,
                    "head_branch": self.ref, "head_sha": self.sha, "html_url": "example",
                    "pull_requests": [{"number": 596, "head": head, "base": base}]}
        self.job = {"id": 31, "run_attempt": 2, "run_id": 9, "head_sha": self.sha,
                    "status": "completed", "conclusion": "failure", "name": "macos-15"}
        self.argv = ["watch", "--repo", self.repo, "--run", "9", "--attempt", "2", "--retry-job", "31"]

    def check_retry(self, run, current, *, accepted=False, job=None):
        main = WATCHER["main"]
        request, read = Mock(), Mock(return_value=current)
        with (patch("sys.argv", [*self.argv, "--ref", self.ref, "--source-sha", self.sha]),
              patch.dict(main.__globals__, {"read_run": Mock(return_value=run), "read_api": read,
                                           "read_attempt_jobs": Mock(return_value=[job or self.job]),
                                           "run_gh": request}),
              redirect_stdout(StringIO()), redirect_stderr(StringIO()) as error):
            self.assertEqual(main(), 0 if accepted else 2, error.getvalue())
        if accepted:
            request.assert_called_once_with(
                ["api", "--method", "POST", f"repos/{self.repo}/actions/jobs/31/rerun"], json_output=False)
        else:
            request.assert_not_called()
        return read

    def test_push_verifies_the_exact_branch_and_commit(self):
        run = self.run | {"event": "push", "pull_requests": []}
        branch = {"ref": f"refs/heads/{self.ref}", "object": {"sha": self.sha}}
        self.check_retry(run, branch, accepted=True).assert_called_once_with(
            f"repos/{self.repo}/git/ref/heads/{self.ref}")
        for changed in ({"ref": "refs/heads/other"}, {"object": {"sha": "c" * 40}}, {"object": None}):
            self.check_retry(run, branch | changed)

    def test_manual_rust_ci_retry_rechecks_the_live_branch_without_touching_release(self):
        branch = {"ref": f"refs/heads/{self.ref}", "object": {"sha": self.sha}}
        dispatch = self.run | {"event": "workflow_dispatch", "pull_requests": []}
        for name in ("ci.yml", "optional-platforms.yml"):
            run = dispatch | {"path": f".github/workflows/{name}"}
            self.check_retry(run, branch, accepted=True).assert_called_once_with(
                f"repos/{self.repo}/git/ref/heads/{self.ref}")
            self.check_retry(run, branch | {"object": {"sha": "c" * 40}})
            self.check_retry(run | {"pull_requests": self.run["pull_requests"]}, branch).assert_not_called()
            self.check_retry(run | {"head_branch": "other"}, branch).assert_not_called()
            self.check_retry(run | {"head_repository": {"full_name": "other/repo"}}, branch).assert_not_called()
        history = Mock(return_value=[])
        with patch.dict(WATCHER["retry_job"].__globals__, {"previous_jobs": history}):
            for path in ("release.yml", "nightly.yml", "other/ci.yml", "branch-check.yml"):
                self.check_retry(dispatch | {"path": f".github/workflows/{path}"}, branch).assert_not_called()
        history.assert_called_once_with(self.repo, dispatch | {"path": ".github/workflows/release.yml"})

    def test_pr_retry_requires_an_open_pr_at_the_same_head_and_base(self):
        self.check_retry(self.run, self.pr, accepted=True).assert_called_once_with(f"repos/{self.repo}/pulls/596")
        for changed in ({"number": 597}, {"state": "closed"}, {"base": None}, {"head": None}):
            self.check_retry(self.run, self.pr | changed)
        for side in ("head", "base"):
            for moved in ({"ref": "another"}, {"sha": "c" * 40}, {"repo": {"full_name": "another/fork"}}):
                with self.subTest(side=side, moved=moved):
                    self.check_retry(self.run, self.pr | {side: self.pr[side] | moved})

    def test_mismatched_or_ambiguous_sources_never_reach_the_retry_endpoint(self):
        for change in ({"event": "workflow_dispatch"}, {"head_branch": "other"}, {"head_sha": "c" * 40},
                       {"head_repository": None}, {"repository": {"full_name": "other/repo"}},
                       {"pull_requests": []}, {"pull_requests": self.run["pull_requests"] * 2},
                       {"pull_requests": [{"number": 0}]}):
            with self.subTest(change=change):
                self.check_retry(self.run | change, self.pr).assert_not_called()
        self.check_retry(self.run, self.pr, job=self.job | {"head_sha": "c" * 40}).assert_not_called()
        self.check_retry(self.run | {"pull_requests": [{"number": 596}]}, self.pr)
        moved = self.pr | {"head": self.pr["head"] | {"sha": "c" * 40}}
        self.check_retry(self.run | {"pull_requests": [moved]}, moved)

    def test_guard_options_are_a_pair_and_the_run_id_must_match(self):
        for args in (["--ref", self.ref], ["--source-sha", self.sha], ["--ref", self.ref, "--source-sha", "a"]):
            with (patch("sys.argv", self.argv + args), self.assertRaisesRegex(RuntimeError, "--source-sha")):
                WATCHER["validate_timing"](WATCHER["parse_args"]())
        with (patch("sys.argv", ["watch", "--run", "0", "--attempt", "2", "--retry-job", "31"]),
              self.assertRaisesRegex(RuntimeError, "--retry-job")):
            WATCHER["validate_timing"](WATCHER["parse_args"]())
        read = WATCHER["read_run"]
        with (patch.dict(read.__globals__, {"read_api": Mock(return_value=self.run | {"id": 10})}),
              self.assertRaisesRegex(ValueError, "workflow run 9")):
            read(self.repo, 9)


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

    def lost_upload(self, **overrides):
        return self.cancelled_job(
            conclusion="failure", runner_id=11,
            check_run_url=f"https://api.github.com/repos/{self.repo}/check-runs/31",
            steps=[{"name": "Qualify identical APK bytes", "status": "completed", "conclusion": "success"},
                   {"name": "Retain proof", "status": "in_progress", "conclusion": None}],
        ) | overrides

    def test_hosted_loss_keeps_the_job_failed_and_waits_for_siblings(self):
        run = {"id": 9, "run_attempt": 2, "status": "in_progress", "conclusion": None, "head_sha": "a" * 40}
        main = WATCHER["main"]
        message = ("The hosted runner lost communication with the server. "
                   "Anything in your workflow that terminates the runner process, starves it for "
                   "CPU/Memory, or blocks its network access can cause this error.")
        read = Mock(return_value=[[{"annotation_level": "failure", "message": message}]])
        jobs = [self.lost_upload(), self.cancelled_job(id=32, name="Compile", status="in_progress", conclusion=None)]
        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display, redirect_stderr(StringIO()):
            target = Path(directory) / "status.json"
            argv = ["watch", "--run", "9", "--repo", self.repo, "--snapshot", str(target)]
            with (patch("sys.argv", argv), patch.dict(main.__globals__, {
                    "resolve_snapshot": Mock(return_value=target), "read_run": Mock(return_value=run),
                    "read_attempt_jobs": Mock(side_effect=[jobs, jobs, RuntimeError("end of recording")]),
                    "previous_jobs": Mock(return_value=[]), "read_api": read,
            }), patch("time.sleep")):
                self.assertEqual(main(), 2)
            receipt = json.loads(target.read_bytes())
        self.assertEqual(receipt["firstFailure"]["failureKind"], "hosted-runner-communication-loss")
        self.assertEqual(receipt["firstFailure"]["activeStep"], "Retain proof")
        self.assertEqual(receipt["directFailureJobIds"], [31])
        self.assertEqual(receipt["replayRequirements"], [{"scope": "direct", "failedJobIds": [31]}])
        self.assertEqual(receipt["retryableJobIds"], [])
        self.assertIn("kind=hosted-runner-communication-loss", display.getvalue())
        self.assertNotIn(message, display.getvalue())
        read.assert_called_once_with(f"repos/{self.repo}/check-runs/31/annotations?per_page=100", paginate=True)

    def test_hosted_loss_needs_unambiguous_failure_evidence(self):
        observe = WATCHER["observe_job_failure"]
        exact = {"annotation_level": "failure", "message": WATCHER["HOSTED_RUNNER_COMMUNICATION_LOSS"]}
        for rows in ([], [[exact | {"annotation_level": "notice"}]],
                     [[exact | {"message": exact["message"] + " extra"}]],
                     [[exact], [exact | {"message": "Assertion failed"}]], [[exact], None],
                     [[exact, {"annotation_level": "failure"}]], RuntimeError("HTTP 403")):
            read = Mock(side_effect=[rows])
            with self.subTest(rows=rows), patch.dict(observe.__globals__, {"read_api": read}):
                job = observe(self.repo, self.lost_upload(), {})
                self.assertEqual(WATCHER["failure_kind"](job), "unknown")
                read.assert_called_once()

    def test_hosted_loss_never_masks_a_failed_step_or_uses_another_run(self):
        observe = WATCHER["observe_job_failure"]
        test = {"name": "Run tests", "status": "completed", "conclusion": "failure"}
        for change, expected in (
            ({"steps": [test, *self.lost_upload()["steps"]]}, "product-or-test"),
            ({"runner_id": 0}, "unknown"), ({"runner_id": True}, "unknown"), ({"steps": []}, "unknown"),
            ({"check_run_url": f"https://api.github.com/repos/{self.repo}/check-runs/32"}, "unknown"),
            ({"check_run_url": "https://api.github.com/repos/other/repo/check-runs/31"}, "unknown"),
            ({"created_at": "2027-01-01T13:00:00Z", "completed_at": "2027-01-01T12:54:46Z"}, "unknown"),
            ({"status": "in_progress", "conclusion": None}, None),
        ):
            read = Mock()
            with self.subTest(change=change), patch.dict(observe.__globals__, {"read_api": read}):
                row = self.lost_upload(**change)
                for cache in ({}, {31: "hosted_runner_communication_loss"}):
                    self.assertEqual(WATCHER["failure_kind"](observe(self.repo, row, cache)), expected)
                read.assert_not_called()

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

    def test_confirmed_assignment_uses_reservation_time_and_zero_execution(self):
        job = self.cancelled_job(
            id=153285283603, name="Build and optionally publish nightly / macos-arm64 packaged lifecycle",
            run_attempt=1, created_at="2026-12-16T08:53:52Z", started_at="2026-12-16T08:53:52Z",
            completed_at="2026-12-16T09:25:00Z",
        )
        run = {"id": 49753103070, "run_attempt": 1, "status": "completed", "conclusion": "failure"}
        observe = WATCHER["observe_cancellation"]
        annotation = {"annotation_level": "failure", "message": WATCHER["HOSTED_RUNNER_ASSIGNMENT_FAILURE"]}
        with patch.dict(observe.__globals__, {"read_api": Mock(return_value=[[annotation]])}):
            unassigned = observe(self.repo, job, {})
        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as output:
            target = Path(directory) / "attempt.json"
            self.assertTrue(WATCHER["report_attempt"](run, [unassigned], {}, [], target))
            snapshot = json.loads(target.read_bytes())
        self.assertEqual(snapshot["jobs"][0]["queueSeconds"], 1868)
        self.assertEqual(snapshot["jobs"][0]["elapsedSeconds"], 0)
        self.assertEqual(snapshot["maxQueueSeconds"], 1868)
        self.assertEqual(snapshot["maxExecutionSeconds"], 0)
        self.assertEqual(snapshot["retryableJobIds"], [job["id"]])
        self.assertIn("queue=1868s execution=0s", output.getvalue())
        now = datetime.fromisoformat("2026-12-16T09:26:00Z")
        self.assertEqual(WATCHER["job_timing"](job, set(), now), ("new", 0, 1868))
        self.assertEqual(WATCHER["job_timing"]({**unassigned, "created_at": None}, set(), now), ("new", None, 0))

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
        self.assertIsNone(snapshot["jobs"][0]["queueSeconds"])
        self.assertEqual(snapshot["jobs"][0]["elapsedSeconds"], 0)
        self.assertIsNone(snapshot["maxExecutionSeconds"])
        self.assertEqual(snapshot["retryableJobIds"], [copied["id"]])
        self.assertEqual(snapshot["replayRequirements"], [{"scope": "direct", "failedJobIds": [copied["id"]]}])
        self.assertIn("queue=?s execution=0s", output.getvalue())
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
                self.assertEqual(receipt["replayRequirements"], [] if conclusion == "success" else [
                    {"scope": "direct", "failedJobIds": [31]}, {"scope": "direct", "failedJobIds": [33]},
                ])
                self.assertEqual(receipt["jobs"][3]["attempt"], 1)
                self.assertEqual(receipt["jobs"][4]["disposition"], "reused")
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
                self.assertEqual(receipt["directFailureJobIds"], [31] if has_failure else [])
                self.assertEqual(receipt["requiredVerdictFailureJobIds"], [32] if has_failure else [])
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

    def test_hosted_assignment_failure_is_separate_from_both_ci_verdicts(self):
        start = "2026-12-31T01:00:00Z"
        run = {"id": 52985525806, "run_attempt": 1, "status": "completed", "conclusion": "failure",
               "run_started_at": start, "updated_at": "2026-12-31T01:15:21Z"}
        mac = self.cancelled_job(id=164057183457, name="extra-platforms / build+test (macos-26)",
                                 run_attempt=1, labels=["macos-26"],
                                 created_at=start, started_at=start, completed_at="2026-12-31T01:15:01Z",
                                 hosted_runner_assignment_failure=True)
        optional = {"id": 164088515736, "name": "extra-platforms / Optional Platform CI", "run_attempt": 1,
                    "status": "completed", "conclusion": "failure", "completed_at": "2026-12-31T01:15:11Z",
                    "steps": [{"name": "Report independent platform outcomes", "conclusion": "failure"}]}
        required = {**optional, "id": 164088582525, "name": "Required CI", "completed_at": run["updated_at"],
                    "steps": [{"name": "Require every CI job", "conclusion": "failure"}]}

        with TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display:
            target = Path(directory) / "attempt.json"
            self.assertTrue(WATCHER["report_attempt"](run, [required, optional, mac], {}, [], target))
            receipt = json.loads(target.read_bytes())

        self.assertIn("cancelled=1 failure=2 directFailures=1 requiredVerdictFailures=2",
                      display.getvalue().splitlines()[0])
        self.assertEqual(receipt["directFailureJobIds"], [mac["id"]])
        self.assertEqual(receipt["requiredVerdictFailureJobIds"], [optional["id"], required["id"]])
        self.assertEqual(receipt["retryableJobIds"], [mac["id"]])
        self.assertEqual(receipt["firstFailure"]["id"], mac["id"])
        self.assertEqual(receipt["firstFailure"]["failureKind"], "hosted-runner-assignment")
        self.assertEqual(receipt["firstFailure"]["queueSeconds"], 901)
        self.assertEqual(receipt["firstFailure"]["elapsedSeconds"], 0)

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
        self.assertEqual(receipt["directFailureJobIds"], [])
        self.assertEqual(receipt["requiredVerdictFailureJobIds"], [32])
        self.assertIn("directFailures=0 requiredVerdictFailures=1", display.getvalue())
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

    def test_active_release_groups_replay_requirements_without_repeating_or_requesting_retries(self):
        run = {"id": 9, "run_attempt": 2, "status": "in_progress", "conclusion": None,
               "path": ".github/workflows/release.yml", "repository": {"full_name": self.repo}}
        lane = "Build and independently qualify the IBM Z archive / "
        failed = self.cancelled_job(run_id=9, conclusion="failure", id=41,
                                    name=lane + "Replay the same IBM Z package in full-system QEMU")
        producer = {**failed, "id": 40, "name": lane + "package / Build the exact portable GNU archive",
                    "run_attempt": 1, "conclusion": "success"}
        jobs = [producer, failed,
                {**failed, "id": 42, "name": lane + "Verify IBM Z package and guest independently"},
                {**failed, "id": 43, "name": "Independent check"},
                {**failed, "id": 44, "name": "Verify the exact release ZIP in native Windows 10 x86"},
                {**failed, "id": 45, "name": WATCHER["OPENBSD_ARM64_JOB"], "status": "in_progress",
                 "conclusion": None}]
        expected = [
            {"scope": "producer-and-dependents", "producerJobId": 40, "producerAttempt": 1,
             "failedJobIds": [41, 42]},
            {"scope": "direct", "failedJobIds": [43]},
            {"scope": "unresolved", "failedJobIds": [44]},
        ]
        report = WATCHER["report_attempt"]
        with (TemporaryDirectory() as directory, redirect_stdout(StringIO()) as display,
              patch.dict(report.__globals__, {"run_gh": Mock(side_effect=AssertionError)})):
            target = Path(directory) / "attempt.json"
            self.assertTrue(report(run, jobs, {}, [], target))
            receipt = json.loads(target.read_bytes())
            self.assertEqual(receipt["replayRequirements"], expected)
            self.assertEqual(receipt["retryableJobIds"], [])
            previous = {job["id"]: WATCHER["job_transition"](job) for job in jobs}
            jobs[-1]["steps"] = [{"name": "Build", "status": "in_progress"}]
            report(run, jobs, previous, [], target)
            self.assertEqual(display.getvalue().count("replay=pending"), 4)
            self.assertIn("job=41 replay=pending scope=producer-and-dependents producer=40 producerAttempt=1",
                          display.getvalue())
            self.assertNotIn("--retry-job", display.getvalue())
            jobs[-1].update(status="completed", conclusion="success")
            report({**run, "status": "completed", "conclusion": "failure"}, jobs, previous, [], target)
            receipt = json.loads(target.read_bytes())
            self.assertEqual(receipt["replayRequirements"], expected)
            self.assertEqual(receipt["retryableJobIds"], [43])
            self.assertEqual(display.getvalue().count("--with-port-package"), 1)
            self.assertIn("--attempt 2 --retry-job 41 --with-port-package", display.getvalue())
            report({**run, "run_attempt": 3}, jobs, {}, [], target)
            self.assertEqual(json.loads(target.read_bytes())["replayRequirements"], [])

    def test_published_stable_preserves_failure_without_direct_or_upstream_retry(self):
        run = {"id": 9, "run_attempt": 2, "status": "completed", "conclusion": "failure",
               "path": ".github/workflows/release.yml", "repository": {"full_name": self.repo}}
        mac = self.cancelled_job(run_id=9, hosted_runner_assignment_failure=True)
        lane = "Build and independently qualify the LoongArch64 archive"
        guest = self.cancelled_job(id=32, run_id=9, name=f"{lane} / Install and replay the LoongArch guest",
                                   conclusion="failure")
        producer = {**guest, "id": 33, "name": f"{lane} / package / Build the exact portable GNU archive",
                    "conclusion": "success"}
        native = {**producer, "id": 34, "name": "Publish verified native release assets"}
        reused = {**native, "run_attempt": 1, "name": "Release / " + native["name"]}
        container = {**producer, "id": 35, "name": "Publish both verified container variants"}
        retry = WATCHER["retry_job"]
        for current, history in (([native, container], []), ([reused], []), ([], [reused])):
            jobs = [mac, guest, producer, *current]
            request = Mock()
            with (self.subTest(current=current), TemporaryDirectory() as directory,
                  redirect_stdout(StringIO()) as display, patch.dict(retry.__globals__, {
                      "run_gh": request, "read_run": Mock(return_value=run),
                      "read_attempt_jobs": Mock(return_value=jobs), "previous_jobs": Mock(return_value=history),
                  })):
                target = Path(directory) / "attempt.json"
                self.assertTrue(WATCHER["report_attempt"](run, jobs, {}, history, target))
                receipt = json.loads(target.read_bytes())
                self.assertEqual(receipt["firstFailure"]["failureKind"], "hosted-runner-assignment")
                self.assertEqual(receipt["directFailureJobIds"], [mac["id"], guest["id"]])
                self.assertEqual(receipt["requiredVerdictFailureJobIds"], [])
                self.assertIn("directFailures=2 requiredVerdictFailures=0", display.getvalue())
                self.assertEqual(receipt["retryableJobIds"], [])
                self.assertEqual(receipt["replayRequirements"], [])
                self.assertIn("immutable", receipt["retryBlockedReason"])
                self.assertIn(receipt["retryBlockedReason"], display.getvalue())
                self.assertNotIn("--retry-job", display.getvalue())
                for job, upstream in ((mac, False), (guest, True)):
                    with self.assertRaisesRegex(RuntimeError, "immutable"):
                        retry(self.repo, 9, 2, job["id"], with_port_package=upstream)
                request.assert_not_called()

    def test_unpublished_stable_and_nightly_allow_targeted_retry(self):
        failed = self.cancelled_job(run_id=9, run_attempt=1, conclusion="failure")
        for workflow, conclusion in (("release", "skipped"), ("release", "failure"), ("nightly", "success")):
            run = {"id": 9, "run_attempt": 1, "status": "completed", "conclusion": "failure",
                   "path": f".github/workflows/{workflow}.yml", "repository": {"full_name": self.repo},
                   "html_url": "https://example.com/run"}
            jobs = [failed, {**failed, "id": 32, "name": "Publish verified native release assets",
                             "conclusion": conclusion}]
            retry = WATCHER["retry_job"]
            request = Mock()
            with (self.subTest(workflow=workflow, conclusion=conclusion), redirect_stdout(StringIO()) as display,
                  patch.dict(retry.__globals__, {"run_gh": request, "read_run": Mock(return_value=run),
                                                "read_attempt_jobs": Mock(return_value=jobs)})):
                WATCHER["report_attempt"](run, jobs, {}, [], None)
                self.assertIn("--retry-job 31", display.getvalue())
                retry(self.repo, 9, 1, 31)
                request.assert_called_once_with(
                    ["api", "--method", "POST", f"repos/{self.repo}/actions/jobs/31/rerun"], json_output=False)

    @patch.dict(WATCHER["retry_job"].__globals__, {"previous_jobs": Mock(return_value=[])})
    def test_port_retry_requires_the_same_run_package_producer(self):
        gnu_package = "package / Build the exact portable GNU archive"
        windows_guest = "Verify the exact release ZIP in native Windows 10 x86"
        windows_package = "windows-x86 packaged release candidate"
        ports = ("ARMv7", "RISC-V64", "PPC64LE", "i686")
        lanes = tuple(f"Build and independently qualify the GNU/Linux {cpu} archive" for cpu in ports)
        cases = (
            *((".github/workflows/release.yml", lane, name, gnu_package, 9, 31, 50 + index)
              for index, lane in enumerate(lanes) for name in (
                  "Replay the same-attempt GNU archive in an isolated guest",
                  "Read back the GNU package and guest evidence independently",
              )),
            (".github/workflows/release.yml", "Build and independently qualify the LoongArch64 archive",
             "Install and replay the LoongArch guest", gnu_package, 49406277071, 152076172578, 152069942271),
            (".github/workflows/nightly.yml",
             "Build and optionally publish nightly / Build and independently qualify the IBM Z archive",
             "Verify IBM Z package and guest independently", gnu_package, 49406277072, 152076172580, 152069942272),
            (".github/workflows/release.yml", "", windows_guest, windows_package,
             51025257246, 157544208255, 157536190523),
            (".github/workflows/nightly.yml", "Build and optionally publish nightly", windows_guest, windows_package,
             51025257247, 157544208256, 157536190524),
        )
        for path, parent, leaf, package, run_id, failed_id, producer_id in cases:
            with self.subTest(path=path, parent=parent, guest=leaf):
                prefix = f"{parent} / " if parent else ""
                run = {"id": run_id, "run_attempt": 2, "status": "completed", "conclusion": "failure",
                       "path": path, "repository": {"full_name": self.repo}, "html_url": "https://example.com/run"}
                job = {"id": failed_id, "name": prefix + leaf, "run_id": run_id,
                       "run_attempt": 2, "status": "completed", "conclusion": "failure"}
                producer = {**job, "id": producer_id, "name": prefix + package,
                            "run_attempt": 1, "conclusion": "success"}
                jobs = [job, producer]
                if parent in lanes:
                    jobs.extend({**producer, "id": 50 + index, "name": f"{lane} / {package}"}
                                for index, lane in enumerate(lanes) if lane != parent)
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
                                  [job, {**producer, "name": "Other / " + producer["name"]}],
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
                             "dispatch_platforms": None,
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

    def test_contract_dispatch_requests_only_the_exact_pushed_source(self):
        dispatch = WATCHER["dispatch_rust_validation"]
        gh = Mock(side_effect=[self.branch(), {"workflow_run_id": 42}, self.run_record()])
        argv = ["watch", "--dispatch-ci", "ci-contracts", "--ref", self.ref, "--source-sha", self.sha]
        with TemporaryDirectory() as directory, patch.dict(dispatch.__globals__, {"run_gh": gh}), patch("sys.argv", argv):
            receipt = Path(directory) / "dispatch.json"
            dispatch(self.repo, WATCHER["parse_args"](), receipt)
            self.assertEqual(json.loads(receipt.read_bytes())["status"], "verified")
        submit = gh.call_args_list[1].args[0]
        self.assertEqual([part for part in submit if part.startswith("inputs[")],
                         ["inputs[lane]=ci-contracts", f"inputs[expected_source_sha]={self.sha}"])

    def test_native_and_platform_dispatch_verify_the_selected_workflow(self):
        main = WATCHER["main"]
        cases = [
            ("--dispatch-ci", "native", "ci.yml"),
            *(("--dispatch-platforms", lane, "optional-platforms.yml")
              for lane in ("full", "macos", "android", "macos-shutdown")),
        ]
        for flag, lane, workflow in cases:
            for observed in ("ci.yml", "optional-platforms.yml"):
                path = f".github/workflows/{observed}"
                gh = Mock(side_effect=[self.branch(), {"workflow_run_id": 42}, self.run_record(path=path)])
                argv = ["watch", flag, lane, "--ref", self.ref, "--source-sha", self.sha]
                with (self.subTest(flag=flag, lane=lane, observed=observed), TemporaryDirectory() as directory,
                      patch("sys.argv", argv), redirect_stdout(StringIO()), redirect_stderr(StringIO())):
                    receipt = Path(directory) / "dispatch.json"
                    with patch.dict(main.__globals__, {"run_gh": gh, "resolve_snapshot": lambda _: receipt}):
                        self.assertEqual(main(), 0 if observed == workflow else 2)
                    preflight, submit, read = [call.args[0] for call in gh.call_args_list]
                    self.assertEqual(preflight[-1], f"repos/{self.repo}/git/ref/heads/{self.ref}")
                    self.assertEqual(submit[:4], ["api", "--method", "POST",
                                                  f"repos/{self.repo}/actions/workflows/{workflow}/dispatches"])
                    self.assertIn(f"ref={self.ref}", submit)
                    self.assertEqual([part for part in submit if part.startswith("inputs[")],
                                     [f"inputs[lane]={lane}", f"inputs[expected_source_sha]={self.sha}"])
                    self.assertEqual(read, ["api", "--method", "GET", f"repos/{self.repo}/actions/runs/42"])
                    evidence = json.loads(receipt.read_bytes())
                    self.assertEqual(evidence["workflow"], workflow)
                    self.assertEqual(evidence["observedWorkflowPath"], path)
                    self.assertEqual(evidence["status"], "verified" if observed == workflow else "identity-mismatch")

    def test_dispatch_rejects_cross_workflow_lanes_and_combined_targets(self):
        for args in (["--dispatch-ci", "macos"], ["--dispatch-platforms", "native"],
                     ["--dispatch-platforms", "full", "--dispatch-ci", "native"],
                     ["--dispatch-platforms", "android", "--run", "42"]):
            with (self.subTest(args=args), patch("sys.argv", ["watch", *args]), redirect_stderr(StringIO()),
                  self.assertRaises(SystemExit) as error):
                WATCHER["parse_args"]()
            self.assertEqual(error.exception.code, 2)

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


class TestOpenBSDPreflight(unittest.TestCase):
    sha = "a" * 40
    workflow = "emulebb/emulebb-build/.github/workflows/rust-openbsd-install.yml@" + sha

    def check(self, *, role="release", group=None, repositories=None, comparison=None, runner=None,
              capacity=None, extra=()):
        name = f"rust-{role}-openbsd-arm64"
        policy = {"name": name, "id": 5, "visibility": "selected", "allows_public_repositories": True,
                  "default": False, "inherited": False, "restricted_to_workflows": True,
                  "selected_workflows": [self.workflow]} | (group or {})
        if repositories is None:
            repositories = [{"id": 9, "full_name": "emulebb/emulebb-rust"}]
        worker = {"id": 42, "status": "online", "busy": False, "name": "private-host",
                  "labels": [{"name": label} for label in ("self-hosted", "Linux", "X64")]} | (runner or {})
        gh = Mock(side_effect=[
            [{"total_count": 2, "runner_groups": [{"id": 1, "name": "Default"}]},
             {"total_count": 2, "runner_groups": [policy]}],
            [{"total_count": len(repositories), "repositories": repositories}],
            {"status": "ahead", "merge_base_commit": {"sha": self.sha}} | (comparison or {}),
            [{"total_count": 1, "runners": [worker]}] if capacity is None else capacity,
        ])
        main = WATCHER["main"]
        argv = ["status", "--preflight-openbsd-arm64", role, "--builder-sha", self.sha, *extra]
        with patch("sys.argv", argv), patch.dict(main.__globals__, {"run_gh": gh}), \
                redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            result = main()
        for call in gh.call_args_list:
            self.assertEqual(call.args[0][:3], ["api", "--method", "GET"])
        self.assertNotIn("private-host", out.getvalue() + err.getvalue())
        return result, out.getvalue() + err.getvalue(), [call.args[0][-1] for call in gh.call_args_list]

    def test_read_only_capacity_for_both_roles(self):
        root = "orgs/emulebb/actions/runner-groups"
        for role in ("release", "rehearsal"):
            code, message, endpoints = self.check(role=role)
            self.assertEqual(code, 0, message)
            self.assertIn(f"rust-{role}-openbsd-arm64", message)
            self.assertIn("runner IDs=42", message)
            self.assertEqual(endpoints, [
                f"{root}?per_page=100", f"{root}/5/repositories?per_page=100",
                f"repos/emulebb/emulebb-build/compare/{self.sha}...main?per_page=1",
                f"{root}/5/runners?per_page=100"])

    def test_refuse_stale_unrestricted_or_unavailable_group(self):
        for change in (
            {"group": {"name": "rust-rehearsal-openbsd-arm64"}}, {"group": {"visibility": "all"}},
            {"group": {"restricted_to_workflows": False}}, {"group": {"allows_public_repositories": False}},
            {"group": {"selected_workflows": [self.workflow, "other"]}},
            {"group": {"selected_workflows": [self.workflow[:-1] + "b"]}},
            {"repositories": [{"id": 9, "full_name": "emulebb/other"}]},
            {"comparison": {"status": "diverged"}},
            {"comparison": {"merge_base_commit": {}}}, {"runner": {"busy": True}},
            {"runner": {"busy": None}}, {"runner": {"status": "offline"}},
            {"runner": {"labels": [{"name": "Linux"}]}}, {"runner": {"id": 0}},
        ):
            with self.subTest(change=change):
                code, message, _ = self.check(**change)
                self.assertEqual(code, 2, message)

    def test_repository_selection_after_workflow_pin_change(self):
        # WHY: Reapplying selected visibility can leave a correct workflow pin with no repository.
        rust = {"id": 9, "full_name": "emulebb/emulebb-rust"}
        other = {"id": 10, "full_name": "emulebb/other"}
        for role in ("release", "rehearsal"):
            for repos, reason in (([], "no selected repository"), ([rust, other], "must allow only")):
                with self.subTest(role=role, repositories=repos):
                    code, message, endpoints = self.check(role=role, repositories=repos)
                    self.assertEqual(code, 2, message)
                    self.assertIn(reason, message)
                    self.assertIn(rust["full_name"], message)
                    self.assertIn(f"rust-{role}-openbsd-arm64", message)
                    self.assertEqual(len(endpoints), 2)
                    self.assertTrue(endpoints[-1].endswith("/repositories?per_page=100"))

    def test_missing_capacity_or_runner_access(self):
        for capacity, reason in (([{"total_count": 0, "runners": []}], "0 registered"),
                                 (RuntimeError("HTTP 403"), "HTTP 403")):
            code, message, _ = self.check(role="rehearsal", capacity=capacity)
            self.assertEqual(code, 2)
            self.assertIn(reason, message)

    def test_incomplete_or_duplicated_records(self):
        listing = WATCHER["runner_group_items"]
        for records in ([], [{"id": 9}], [{"id": 9}, {"id": 9}]):
            api = Mock(return_value=[{"total_count": 2, "runners": records}])
            with patch.dict(listing.__globals__, {"read_api": api}), self.assertRaises(RuntimeError):
                listing("group/runners", "runners")

    def test_invalid_arguments_fail_before_remote_reads(self):
        for extra in (["--repo", "other/repo"], ["--builder-sha", "abc"], ["--once"],
                      ["--snapshot", "status.json"], ["--retry-job", "42"], ["--openbsd-arm64-runner-id", "42"]):
            with self.subTest(extra=extra):
                code, message, endpoints = self.check(extra=extra)
                self.assertEqual(code, 2, message)
                self.assertEqual(endpoints, [])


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


class TestStagedMain(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 40
        repo = {"full_name": WATCHER["RUST_REPO"]}
        self.run_row = {"id": 9, "run_attempt": 1, "repository": repo, "head_repository": repo,
                        "head_sha": self.sha, "head_branch": "main", "event": "workflow_dispatch",
                        "path": ".github/workflows/release.yml", "status": "in_progress", "conclusion": None}
        self.argv = ["status", "--repo", repo["full_name"], "--run", "9", "--staged-main", self.sha]
        self.branch = {"ref": "refs/heads/main", "object": {"sha": self.sha}}
        self.wait = {"name": "Wait for the bound Stable tag", "status": "in_progress", "conclusion": None}
        self.hold = {"id": 90, "run_id": 9, "run_attempt": 1, "head_sha": self.sha,
                     "name": "Hold the sealed Stable candidate for an approved tag",
                     "status": "in_progress", "conclusion": None, "steps": [self.wait]}
        self.proofs = [self.hold | {"id": index, "name": name, "status": "completed", "conclusion": "success",
                                    "steps": []} for index, name in enumerate(sorted(WATCHER["STAGED_MAIN_JOBS"]), 1)]
        self.jobs = [*self.proofs, self.hold]
        self.assets = [{"id": index, "name": name, "expired": False, "digest": "sha256:" + "b" * 64,
                        "size_in_bytes": 512, "workflow_run": {"id": 9, "head_sha": self.sha}}
                       for index, name in enumerate(sorted(WATCHER["STABLE_REHEARSAL_ARTIFACTS"]
                                                          | {"emulebb-rust-windows-x86-guest-proof"}), 1)]

    def observe(self, *inventories, flags=("--once",), history=()):
        main = WATCHER["main"]
        reads = Mock(side_effect=[[{"artifacts": self.assets}], self.branch])
        with (patch("sys.argv", [*self.argv, *flags]), patch("time.sleep"), patch.dict(main.__globals__, {
                "read_run": Mock(return_value=self.run_row), "read_attempt_jobs": Mock(side_effect=inventories),
                "previous_jobs": Mock(return_value=list(history)), "read_api": reads,
                "run_gh": Mock(side_effect=AssertionError("unexpected gh command")),
        }), redirect_stdout(StringIO()), redirect_stderr(StringIO())):
            return main()

    def test_only_live_wait_finishes_monitoring(self):
        setup = [*self.proofs, self.hold | {"steps": [self.wait | {"name": "Set up job"}]}]
        self.assertEqual(self.observe(setup), 8)
        self.assertEqual(self.observe([], setup, self.jobs, flags=("--until-terminal",)), 0)
        self.assertEqual(self.observe(self.jobs, flags=("--once", "--openbsd-arm64-runner-id", "42")), 2)
        runner = self.proofs[0] | {"id": 91, "name": WATCHER["OPENBSD_ARM64_JOB"], "runner_id": 42,
                                   "runner_group_name": WATCHER["OPENBSD_RELEASE_GROUP"],
                                   "started_at": "2026-11-25T00:02:00Z", "completed_at": "2026-11-25T01:02:00Z"}
        self.assertEqual(self.observe([*self.jobs, runner], flags=("--once", "--openbsd-arm64-runner-id", "42")), 0)
        self.run_row.update(status="completed", conclusion="success")
        self.assertEqual(self.observe(self.jobs), 2)

    def test_rejects_failed_ambiguous_or_started_publication(self):
        for change in ({"status": "completed", "conclusion": "success"}, {"name": "other / " + self.hold["name"]},
                       {"steps": [self.wait, self.wait]}, {"run_attempt": 2}, {"head_sha": "b" * 40}):
            with self.subTest(change=change):
                self.assertEqual(self.observe([*self.proofs, self.hold | change]), 2)
        for name in WATCHER["STAGED_MAIN_JOBS"]:
            with self.subTest(missing=name):
                self.assertEqual(self.observe([job for job in self.jobs if job["name"] != name]), 2)
        for name in WATCHER["STAGED_PUBLICATION_JOBS"] | {self.proofs[0]["name"]}:
            with self.subTest(name=name):
                self.assertEqual(self.observe([*self.jobs, self.hold | {"id": 91, "name": "extra / " + name}]), 2)
        for conclusion in ("failure", "cancelled", "unknown"):
            extra = self.proofs[0] | {"id": 91, "name": "other", "conclusion": conclusion}
            self.assertEqual(self.observe([*self.jobs, extra]), 2)

    def test_reused_proof_needs_one_original_and_no_earlier_publication(self):
        self.run_row["run_attempt"] = self.hold["run_attempt"] = 2
        original = self.proofs[0] | {"id": 71, "started_at": "2026-11-25T00:02:00Z",
                                     "completed_at": "2026-11-25T01:02:00Z"}
        self.proofs[0].update(run_attempt=2, created_at="2026-11-25T02:00:00Z", completed_at=original["completed_at"])
        self.assertEqual(self.observe(self.jobs), 2)
        self.assertEqual(self.observe(self.jobs, history=[original]), 0)
        published = original | {"id": 72, "name": WATCHER["NATIVE_PUBLICATION_JOB"]}
        self.assertEqual(self.observe(self.jobs, history=[original, published]), 2)

    def test_staged_source_and_retained_guest_proof(self):
        for change in ({"head_branch": "topic"}, {"head_repository": {}}, {"repository": {}}, {"event": "push"},
                       {"path": ".github/workflows/nightly.yml"}, {"head_sha": "b" * 40}):
            with self.subTest(change=change), patch.dict(self.run_row, change):
                self.assertEqual(self.observe(self.jobs), 2)
        with patch.dict(self.branch, object={"sha": "b" * 40}):
            self.assertEqual(self.observe(self.jobs), 2)
        next(asset for asset in self.assets if asset["name"] == "emulebb-rust-windows-x86-guest-proof")["expired"] = True
        self.assertEqual(self.observe(self.jobs), 2)

    def test_mode_conflicts_precede_remote_reads(self):
        for flags in (["--candidate-pr", "1"], ["--publication-tag", "nightly"], ["--retry-job", "1", "--attempt", "1"],
                      ["--native-cache-report"], ["--job-log", "1", "--attempt", "1"], ["--repo", "other/repo"],
                      ["--staged-main", "abc"], ["--run", "0"]):
            with self.subTest(flags=flags), patch("sys.argv", self.argv + flags), self.assertRaises(RuntimeError):
                WATCHER["validate_timing"](WATCHER["parse_args"]())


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
               "status": "completed", "conclusion": "success", "html_url": "https://example.com", "run_attempt": 2}
        job = {"status": "completed", "run_id": run["id"], "head_sha": sha, "run_attempt": 2}
        required = [job | {"name": name, "conclusion": "success"}
                    for name in sorted(WATCHER["STABLE_REHEARSAL_JOBS"])]
        publish = [job | {"name": name, "conclusion": "skipped"}
                   for name in WATCHER["NIGHTLY_PUBLICATION_JOBS"]]
        dedicated_x86 = job | {"name": "Verify the exact release ZIP in native Windows 10 x86",
                               "conclusion": "skipped"}
        assets = [{"id": index, "name": name, "expired": False, "digest": "sha256:" + "b" * 64,
                   "size_in_bytes": 512, "workflow_run": {"id": run["id"], "head_sha": sha}}
                  for index, name in enumerate(sorted(WATCHER["STABLE_REHEARSAL_ARTIFACTS"]), 1)]
        missing_seal = [job for job in required if job["name"] != WATCHER["NIGHTLY_SEAL_JOB"]]
        complete = [*required, *publish, dedicated_x86]
        carried = [row | {"name": "GNU port / " + row["name"], "run_attempt": 1}
                   if row["name"].startswith("Verify the LoongArch") else row for row in complete]
        cases = [
            (run, [*required, *publish], assets, "leave the dedicated Windows 10 x86 runner to main"),
            (run, complete, assets, None),
            (run, [*carried, {"name": "NetBSD / native"}, {"name": "DragonFly / native"}], assets, None),
            (run, [*missing_seal, *publish, dedicated_x86], assets, "successful jobs: Seal"),
            ({**run, "head_sha": "c" * 40}, [*required, *publish], assets, "exact same-repository head"),
            ({**run, "path": ".github/workflows/nightly.yml"}, [*required, *publish], assets, "Release dispatch"),
            (run, [*required, *publish[1:]], assets, "publication explicitly skipped"),
            (run, [*required, *[{**job, "conclusion": "success"} for job in publish]],
             assets, "publication explicitly skipped"),
            (run, [job | {"name": "extra / " + required[0]["name"], "conclusion": "failure"}, *complete],
             assets, "successful jobs"),
            (run, [*complete, required[0]], assets, "successful jobs"),
            (run, [publish[0] | {"conclusion": "success"}, *complete], assets, "publication explicitly skipped"),
            (run, complete, [*assets, assets[0]], "retained digested artifact"),
        ]
        for name in ("windows-x64-partial-upgrade", "stable-windows-x64-profile-upgrade",
                     "linux-amd64-partial-upgrade", "emulebb-rust-android-profile-upgrade"):
            cases.append((run, complete, [asset for asset in assets if asset["name"] != name], name))
        for change in ({"head_sha": "c" * 40}, {"run_attempt": 0}, {"run_attempt": 3}, {"run_id": 124},
                       {"status": "in_progress"}):
            cases.append((run, [complete[0] | change, *complete[1:]], assets, "successful jobs"))
        for change in ({"expired": True}, {"workflow_run": None},
                       {"workflow_run": {"id": run["id"] + 1, "head_sha": sha}},
                       {"workflow_run": {"id": run["id"], "head_sha": "c" * 40}},
                       {"id": 0}, {"size_in_bytes": 0}, {"size_in_bytes": True}, {"digest": "sha256:bad"}):
            cases.append((run, complete, [assets[0] | change, *assets[1:]], "retained digested artifact"))
        for index, (selected, jobs, retained, error) in enumerate(cases):
            with self.subTest(case=index, error=error), patch.dict(verify.__globals__, {
                "run_gh": Mock(side_effect=[pr, {"merge_base_commit": {"sha": pr["base"]["sha"]}},
                                            [{"artifacts": retained[:1]}, {"artifacts": retained[1:]}]]),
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
