#!/usr/bin/env python3
"""Dispatch approved validation or monitor exact GitHub Actions runs."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter, deque
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from threading import Timer
from typing import Any
from unicodedata import category
from urllib.parse import quote, urlsplit
from uuid import uuid4


CHECK_FAILURE_STATES = {
    "ACTION_REQUIRED",
    "CANCELLED",
    "ERROR",
    "FAILURE",
    "STALE",
    "STARTUP_FAILURE",
    "TIMED_OUT",
}
RUN_FAILURE_CONCLUSIONS = {
    "action_required",
    "cancelled",
    "failure",
    "stale",
    "startup_failure",
    "timed_out",
}
HOSTED_RUNNER_ASSIGNMENT_FAILURE = "The job was not acquired by Runner of type hosted even after multiple attempts"
HOSTED_RUNNER_COMMUNICATION_LOSS = (
    "The hosted runner lost communication with the server. Anything in your workflow that terminates "
    "the runner process, starves it for CPU/Memory, or blocks its network access can cause this error."
)
JOB_EXECUTION_DEADLINE = re.compile(r"The job has exceeded the maximum execution time of (?:[0-9]+h)?[0-9]+m[0-9]+s")
SETUP_WITH_EXECUTION = re.compile(r"\b(?:and|then)\s+(?:assemble|build|compile|exercise|package|qualify|replay|run|test)\b")
SUPERSEDED_RUN = "Canceling since a higher priority waiting request for "
GATEWAY_ERRORS = {502, 503, 504}
GH_CONNECTION_ERROR = "error connecting to api.github.com\ncheck your internet connection or https://githubstatus.com"
TRANSIENT_TRANSPORT_DETAIL = (
    r'(?:'
    r'dial tcp [^\r\n]+: (?:i/o timeout|connect: (?:connection timed out|connection refused)|'
    r'connectex: A connection attempt failed because the connected party did not properly respond after a period '
    r'of time, or established connection failed because connected host has failed to respond\.?)|'
    r'read tcp [^\r\n]+: read: (?:connection reset by peer|i/o timeout)|'
    r'net/http: TLS handshake timeout)'
)
TRANSIENT_GET_TRANSPORT = re.compile(
    r'(?:gh: )?Get "https://[^"\r\n]+": ' + TRANSIENT_TRANSPORT_DETAIL, re.IGNORECASE,
)
PR_GRAPHQL_SERVER_ERROR = re.compile(r"HTTP (500|502|503|504) \(https://api\.github\.com/graphql\)")
TRANSIENT_PR_TRANSPORT = re.compile(
    r'(?:gh: )?Post "https://api\.github\.com/graphql": ' + TRANSIENT_TRANSPORT_DETAIL, re.IGNORECASE,
)
RUST_REPO = "emulebb/emulebb-rust"
OPENBSD_ARM64_JOB = ("Qualify required native BSD packages / openbsd-arm64 / "
                     "Install OpenBSD 8.0 and boot its arm64 disk")
OPENBSD_RELEASE_GROUP = "rust-release-openbsd-arm64"
OPENBSD_REHEARSAL_GROUP = "rust-rehearsal-openbsd-arm64"
RUST_CI_WORKFLOW = "ci.yml"
RUST_PLATFORMS_WORKFLOW = "optional-platforms.yml"
RUST_VALIDATION_PATHS = frozenset(f".github/workflows/{name}" for name in (RUST_CI_WORKFLOW, RUST_PLATFORMS_WORKFLOW))
# Job pages include step details. The 100-job request returned HTTP 502
# repeatedly for a large Stable rerun whose smaller pages were readable.
JOB_PAGE_SIZE = 30
RUST_CI_LANES = ("full", "ci-contracts", "preflight", "native", "linux-rest", "windows", "musl")
RUST_PLATFORM_LANES = ("full", "macos", "android", "macos-shutdown")
REST_REPLAY_SCOPES = ("full", "category-reopen")
PERSISTENCE_SOAK_SIZES = ("50000", "100000")
REST_REPLAY_INPUTS = {
    "producer_run_id", "producer_attempt", "producer_artifact_id", "producer_artifact_sha256",
}


class GhApiError(RuntimeError):
    """A failed GitHub API call with its HTTP status or classified transport failure."""

    def __init__(self, message: str, http_status: int | None, *, transient_transport: bool = False):
        super().__init__(message)
        self.http_status = http_status
        self.transient_transport = transient_transport


def _interrupted_pages(output: str, *, truncated: bool = False) -> bool:
    """Recognize the page wrapper left on stdout by a failed paginated Actions read."""
    # WHY: gh --slurp emits [] even if the first connection fails. A later
    # failure can leave earlier pages. Discard the entire incomplete inventory.
    try:
        pages = json.loads(output)
    except json.JSONDecodeError as error:
        # A failed gh --slurp can stop part-way through the last page.
        # Discard the whole read only for the CLI's explicit end-of-input error.
        return (truncated and output.startswith("[")
                and (error.pos == len(output) or error.msg.startswith("Unterminated string")))
    if not isinstance(pages, list):
        return False
    for page in pages:
        # Annotation pages are arrays. Jobs and artifacts have named arrays.
        if isinstance(page, dict) and "message" not in page:
            page = page.get("jobs", page.get("artifacts"))
        if not isinstance(page, list) or not all(isinstance(row, dict) for row in page):
            return False
    return True


def run_gh(arguments: list[str], *, json_output: bool = True, timeout: float = 60) -> Any:
    """Run GitHub CLI and return parsed JSON or stripped text."""

    result = subprocess.run(
        ["gh", *arguments],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout,
    )
    output = result.stdout.strip()
    if result.returncode != 0:
        detail = result.stderr.strip() or output or f"exit code {result.returncode}"
        message = f"gh {' '.join(arguments)} failed: {detail}"
        # gh can collapse a DNS failure to two lines with no HTTP response.
        disconnected = detail.replace("\r\n", "\n") == GH_CONNECTION_ERROR
        if arguments[:1] == ["api"]:
            # WHY: gh api writes JSON error bodies to stdout. They cannot be
            # used as data, unlike gh pr checks JSON for a failed check suite.
            status = re.search(r"\(HTTP ([1-5][0-9]{2})\)", result.stderr)
            paginated = arguments[3:5] == ["--paginate", "--slurp"]
            truncated = paginated and result.stderr.strip() == "unexpected end of JSON input"
            transient = (arguments[1:3] == ["--method", "GET"] and status is None
                         and (truncated or disconnected or TRANSIENT_GET_TRANSPORT.fullmatch(detail) is not None)
                         and (not output or (paginated and _interrupted_pages(output, truncated=truncated))))
            raise GhApiError(message, int(status[1]) if status else None, transient_transport=transient)
        # gh sends both read-only PR commands as GraphQL POSTs. Only the monitor
        # may restart an empty read. Never replay a general API call or mutation.
        # GitHub may expose a replacement head before the first check suite.
        # gh pr checks then exits 1 instead of returning an empty JSON array.
        if (json_output and result.returncode == 1 and not output and arguments[:2] == ["pr", "checks"]
                and re.fullmatch(r"no checks reported on the '[^\r\n]+' branch", detail)):
            return []
        if arguments[:2] in (["pr", "view"], ["pr", "checks"]):
            # WHY: gh may report only the HTTP status and GraphQL endpoint.
            # Never accept a partial PR as a completed observation.
            server_error = PR_GRAPHQL_SERVER_ERROR.fullmatch(detail)
            if server_error:
                if output:
                    raise RuntimeError(message)
                raise GhApiError(message, int(server_error[1]), transient_transport=True)
            if not output and (disconnected or TRANSIENT_PR_TRANSPORT.fullmatch(detail)):
                raise GhApiError(message, None, transient_transport=True)
        if not (json_output and output):
            raise RuntimeError(message)
    if json_output and output:
        try:
            return json.loads(output)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"gh returned invalid JSON: {output}") from exc
    if json_output:
        return None
    return output


def read_api(endpoint: str, *, paginate: bool = False, timeout: float = 60) -> Any:
    """Retry transient GitHub gateway and connection errors on bounded REST reads."""
    # WHY: An ambiguous response to a mutation can follow an accepted dispatch or rerun.
    arguments = ["api", "--method", "GET", *(["--paginate", "--slurp"] if paginate else []), endpoint]
    for delay in (2, 5):
        try:
            return run_gh(arguments, timeout=timeout)
        except GhApiError as error:
            if error.http_status in GATEWAY_ERRORS:
                reason = f"returned HTTP {error.http_status}"
            elif error.transient_transport:
                reason = "encountered a transient connection error"
            else:
                raise
            print(f"GitHub API read {endpoint} {reason}. Retrying in {delay}s.", file=sys.stderr, flush=True)
            time.sleep(delay)
    return run_gh(arguments, timeout=timeout)


def resolve_repo(explicit_repo: str | None) -> str:
    """Return OWNER/REPO for the current checkout or explicit override."""

    if explicit_repo:
        return explicit_repo
    value = run_gh(
        ["repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"],
        json_output=False,
    )
    if not value:
        raise RuntimeError("unable to resolve the current GitHub repository")
    return value


def read_pr(repo: str, pr_number: int) -> dict[str, Any]:
    """Return current pull request metadata needed by the monitor."""

    value = run_gh(
        [
            "pr",
            "view",
            str(pr_number),
            "--repo",
            repo,
            "--json",
            "headRefName,headRefOid,mergeStateStatus,mergeable,reviewDecision,state,url",
        ]
    )
    if not isinstance(value, dict):
        raise RuntimeError(f"pull request #{pr_number} returned no metadata")
    return value


def read_checks(repo: str, pr_number: int) -> list[dict[str, Any]]:
    """Return pull request check rollup entries regardless of gh exit status."""

    value = run_gh(
        [
            "pr",
            "checks",
            str(pr_number),
            "--repo",
            repo,
            "--json",
            "link,name,state,workflow",
        ]
    )
    if value is None:
        return []
    if not isinstance(value, list):
        raise RuntimeError(f"pull request #{pr_number} returned invalid check data")
    return value


def read_head_runs(repo: str, head_sha: str) -> list[dict[str, Any]]:
    """Return exact-head workflow runs, including no-job definition failures."""

    value = read_api(f"repos/{repo}/actions/runs?head_sha={quote(head_sha, safe='')}&per_page=100")
    if not isinstance(value, dict) or not isinstance(value.get("workflow_runs"), list):
        raise RuntimeError(f"head {head_sha} returned invalid workflow run data")
    return value["workflow_runs"]


def read_push_workflows(
    repo: str, head_sha: str, branch: str, workflows: list[str]
) -> tuple[list[dict[str, Any]], list[str]]:
    """Read the latest exact push invocation and attempt for each expected workflow."""
    runs, missing = [], []
    query = f"head_sha={quote(head_sha, safe='')}&branch={quote(branch, safe='')}&event=push&per_page=100"
    for workflow in workflows:
        value = read_api(f"repos/{repo}/actions/workflows/{workflow}/runs?{query}")
        rows = value.get("workflow_runs") if isinstance(value, dict) else None
        if (not isinstance(rows, list) or type(value.get("total_count")) is not int
                or value["total_count"] != len(rows)):
            raise RuntimeError(f"Incomplete push workflow inventory for {workflow}")
        attempts = {}
        run_ids = {}
        for row in rows:
            if (not isinstance(row, dict) or row.get("head_sha") != head_sha
                    or row.get("head_branch") != branch or row.get("event") != "push"
                    or row.get("path") != f".github/workflows/{workflow}"
                    or any(type(row.get(key)) is not int or row[key] < 1
                           for key in ("id", "run_number", "run_attempt"))):
                raise RuntimeError(f"Unexpected push workflow identity for {workflow}")
            status, conclusion = row.get("status"), row.get("conclusion")
            if (status not in ("queued", "in_progress", "requested", "waiting", "pending", "completed")
                    or (status == "completed" and (not isinstance(conclusion, str) or not conclusion))
                    or (status != "completed" and conclusion is not None)):
                raise RuntimeError(f"Unexpected push workflow state for {workflow}")
            number, attempt = row["run_number"], row["run_attempt"]
            previous = attempts.setdefault((number, attempt), row)
            if (run_ids.setdefault(number, row["id"]) != row["id"]
                    or (previous["status"], previous["conclusion"]) != (status, conclusion)):
                raise RuntimeError(f"Inconsistent push workflow attempts for {workflow}")
        if attempts:
            runs.append(attempts[max(attempts)])
        else:
            missing.append(workflow)
    return runs, missing


def read_run(repo: str, run_id: int, *, timeout: float = 60) -> dict[str, Any]:
    """Return one exact workflow run."""

    value = read_api(f"repos/{repo}/actions/runs/{run_id}", timeout=timeout)
    if not isinstance(value, dict) or type(value.get("id")) is not int or value["id"] < 1:
        raise RuntimeError(f"workflow run {run_id} returned invalid data")
    if value["id"] != run_id:
        raise ValueError(f"Expected workflow run {run_id}, received {value['id']}")
    return value


def read_dispatched_run(repo: str, run_id: int) -> dict[str, Any]:
    """Wait briefly for an accepted run ID to become visible to the read API."""
    for delay in (1, 2):
        try:
            return read_run(repo, run_id, timeout=5)
        except GhApiError as error:
            if error.http_status != 404:
                raise
            time.sleep(delay)
    return read_run(repo, run_id, timeout=5)


def read_attempt_jobs(repo: str, run: dict[str, Any]) -> list[dict[str, Any]]:
    """Read exact-attempt jobs, including successful work reused from earlier attempts."""
    attempt = run.get("run_attempt")
    if type(attempt) is not int or attempt < 1:
        raise RuntimeError("workflow metadata has no valid attempt")
    return read_jobs(f"repos/{repo}/actions/runs/{run['id']}/attempts/{attempt}/jobs?per_page={JOB_PAGE_SIZE}", run["id"])


def read_jobs(endpoint: str, run_id: int) -> list[dict[str, Any]]:
    """Read the paginated inventory for a single run."""
    pages = read_api(endpoint, paginate=True)
    if not isinstance(pages, list) or not pages:
        raise RuntimeError("workflow attempt returned no job inventory")
    jobs = []
    for page in pages:
        if not isinstance(page, dict) or not isinstance(page.get("jobs"), list):
            raise RuntimeError("workflow attempt returned invalid job data")
        jobs.extend(page["jobs"])
    if any(not isinstance(job, dict) or type(job.get("id")) is not int or job.get("run_id") != run_id
           or type(job.get("run_attempt")) is not int or not isinstance(job.get("name"), str) for job in jobs):
        raise RuntimeError("workflow attempt returned invalid job identity")
    return jobs


def previous_jobs(repo: str, run: dict[str, Any]) -> list[dict[str, Any]]:
    """Read earlier executed jobs once per rerun, preserving first failures."""
    if run["run_attempt"] == 1:
        return []
    history = read_jobs(f"repos/{repo}/actions/runs/{run['id']}/jobs?filter=all&per_page={JOB_PAGE_SIZE}", run["id"])
    return [job for job in history if job["run_attempt"] < run["run_attempt"]
            and job.get("conclusion") not in {None, "skipped"}]


def job_state(job: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    """Key visible transitions by state and any failed steps."""
    state = str(job.get("conclusion") or job.get("status") or "unknown")
    failed = tuple(str(step["name"]) for step in job.get("steps") or []
                   if step.get("name") and step.get("conclusion") in RUN_FAILURE_CONCLUSIONS)
    return state, failed


def job_transition(job: dict[str, Any]) -> tuple[str, tuple[str, ...], str | None]:
    active_step = next((str(step["name"]) for step in job.get("steps") or []
                        if step.get("name") and step.get("status") == "in_progress"), None)
    return (*job_state(job), active_step)


def check_failure_messages(repo: str, job_id: int) -> list[str]:
    """Read the complete set of failure annotations without printing untrusted messages."""
    try:
        pages = read_api(f"repos/{repo}/check-runs/{job_id}/annotations?per_page=100", paginate=True)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired):
        return []
    if not isinstance(pages, list) or not all(isinstance(page, list) for page in pages):
        return []
    messages = []
    for page in pages:
        for row in page:
            if (not isinstance(row, dict) or row.get("annotation_level") not in ("failure", "warning", "notice")
                    or not isinstance(row.get("message"), str)):
                return []
            if row["annotation_level"] == "failure":
                messages.append(row["message"])
    return messages


def observe_job_failure(repo: str, job: dict[str, Any], observed: dict[int, str | None]) -> dict[str, Any]:
    """Enrich the report without changing retry eligibility or the conclusion."""
    if job.get("conclusion") != "failure":
        return observe_cancellation(repo, job, observed)
    # WHY: After a runner disconnects, GitHub can leave a step in progress
    # on a terminal job. A failed step always takes precedence, even on a
    # subsequent poll of a job whose annotations have already been read.
    job_id = job["id"]
    runner = job.get("runner_id")
    steps = job.get("steps") or []
    if (job.get("status") != "completed" or type(runner) is not int or runner <= 0
            or job.get("check_run_url") != f"https://api.github.com/repos/{repo}/check-runs/{job_id}"
            or not any(step.get("status") == "in_progress" for step in steps)
            or any(step.get("conclusion") in RUN_FAILURE_CONCLUSIONS for step in steps)
            or completion_predates_job(job)):
        return job
    if job_id not in observed:
        messages = check_failure_messages(repo, job_id)
        observed[job_id] = ("hosted_runner_communication_loss"
                            if messages == [HOSTED_RUNNER_COMMUNICATION_LOSS] else None)
    if observed[job_id] == "hosted_runner_communication_loss":
        return {**job, "hosted_runner_communication_loss": True}
    return job


def observe_cancellation(repo: str, job: dict[str, Any], observed: dict[int, str | None]) -> dict[str, Any]:
    """Distinguish GitHub's deadline and supersession from an unexplained cancellation."""
    if job.get("conclusion") != "cancelled":
        return job
    job_id = job["id"]
    if job_id not in observed:
        # WHY: user and concurrency cancellations can have the same job shape.
        # Require GitHub's explicit assignment-failure annotation before labeling a capacity failure.
        messages = check_failure_messages(repo, job_id)
        cause = None
        if any(message.startswith(SUPERSEDED_RUN) for message in messages):
            cause = "superseded_run"
        elif any(JOB_EXECUTION_DEADLINE.fullmatch(message) for message in messages):
            cause = "job_execution_deadline"
        elif not job.get("runner_id") and not job.get("steps") and HOSTED_RUNNER_ASSIGNMENT_FAILURE in messages:
            cause = "hosted_runner_assignment_failure"
        observed[job_id] = cause
    cause = observed[job_id]
    return {**job, cause: True} if cause else job


def completion_predates_job(job: dict[str, Any]) -> bool:
    """Recognize an earlier terminal timestamp carried into a new job record."""
    created, completed = job.get("created_at"), job.get("completed_at")
    return bool(created and completed and datetime.fromisoformat(completed) < datetime.fromisoformat(created))


def assignment_history_candidates(job: dict[str, Any], history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Identify the original same-source, unassigned cancellation behind a copied record."""
    if (job.get("conclusion") != "cancelled" or job.get("runner_id") or job.get("steps")
            or job.get("superseded_run") or job.get("job_execution_deadline")
            or job.get("hosted_runner_assignment_failure") or not completion_predates_job(job)
            or not job.get("head_sha")):
        return []
    return [row for row in history if row["name"] == job["name"] and row.get("run_id") == job.get("run_id")
            and row.get("head_sha") == job["head_sha"] and row["run_attempt"] < job["run_attempt"]
            and row.get("completed_at") == job["completed_at"] and row.get("conclusion") == "cancelled"
            and not row.get("runner_id") and not row.get("steps") and not completion_predates_job(row)]


def inherit_runner_assignment(job: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]:
    """Carry only an explicitly annotated earlier hosted assignment failure."""
    candidates = assignment_history_candidates(job, history)
    if len(candidates) == 1 and candidates[0].get("hosted_runner_assignment_failure") is True:
        return {**job, "hosted_runner_assignment_failure": True, "assignment_source_job": candidates[0]["id"]}
    return job


def failure_kind(job: dict[str, Any]) -> str | None:
    """Identify the failed stage or an observed runner failure from job metadata."""
    state, steps = job_state(job)
    first = steps[0].lower() if steps else ""
    if state == "skipped":
        return "skipped"
    if state == "failure" and not steps and job.get("hosted_runner_communication_loss") is True:
        return "hosted-runner-communication-loss"
    if state == "cancelled" and job.get("hosted_runner_assignment_failure") is True:
        return "hosted-runner-assignment"
    if state == "cancelled" and job.get("job_execution_deadline") is True:
        return "job-execution-deadline"
    if state == "cancelled" and job.get("superseded_run") is True:
        return "superseded-run"
    if state in {"queued", "waiting", "pending", "requested"} and not job.get("runner_id"):
        return "waiting-for-runner"
    if state in {"startup_failure", "timed_out"} and not job.get("runner_id") and not steps:
        return "runner-startup"
    if state == "timed_out":
        return "job-execution-deadline"
    if state not in RUN_FAILURE_CONCLUSIONS:
        return None
    if first in {"require every ci job", "report independent platform outcomes"}:
        return "required-verdict"
    if first in ("check workspace clippy before platform fanout", "check webui types before compiler fanout",
                 "check pinned rest contract before native tool setup", "verify the selected source revision",
                 "check cross-repository ci and release policy before compiling",
                 "select the release validator from the checked source",
                 "verify the release inventory and bsd artifact routes"):
        return "source-check"
    if first.startswith(("download ", "install ", "restore ", "set up ")):
        # WHY: A combined install-and-run step gives no evidence of which phase failed.
        return "unknown" if SETUP_WITH_EXECUTION.search(first) else "dependency-setup"
    if any(word in first for word in ("test", "smoke", "conformance")):
        return "product-or-test"
    return "unknown"


def write_snapshot(destination: Path, payload: dict[str, Any]) -> None:
    """Replace the snapshot only once complete JSON is available."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix="actions-status-") as temp:
        staged = Path(temp) / "snapshot.json"
        staged.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        # Windows can deny replacement while a reader holds the last good snapshot.
        # Reuse this complete file. Never replay the observation or a workflow action.
        delays = (0.025, 0.05, 0.1, 0.2, 0.4)
        for attempt in range(len(delays) + 1):
            try:
                staged.replace(destination)
                return
            except OSError as error:
                if getattr(error, "winerror", None) not in (5, 32, 33) or attempt == len(delays):
                    raise
                time.sleep(delays[attempt])


def elapsed_seconds(start: str | None, end: str | None, now: datetime) -> int | None:
    """Use the reported start and end rather than the polling interval."""
    if not start:
        return None
    started = datetime.fromisoformat(start)
    finished = datetime.fromisoformat(end) if end else now
    return max(0, int((finished - started).total_seconds()))


def actionable_job_failure(job: dict[str, Any]) -> bool:
    """Include cancellations with independently observed execution or runner failures."""
    conclusion = job.get("conclusion")
    return conclusion in RUN_FAILURE_CONCLUSIONS and (
        conclusion != "cancelled" or job.get("hosted_runner_assignment_failure") is True
        or job.get("job_execution_deadline") is True
    )


def job_failure_elapsed(run_start: str | None, job: dict[str, Any], now: datetime) -> int | None:
    """Measure a terminal failure from its first failed step or job completion."""
    if not actionable_job_failure(job):
        return None
    failed = next((step for step in job.get("steps") or []
                   if step.get("conclusion") in RUN_FAILURE_CONCLUSIONS), {})
    ended = failed.get("completed_at") or job.get("completed_at")
    return elapsed_seconds(run_start, ended, now) if ended else None


def job_timing(job: dict[str, Any], prior_names: set[str], now: datetime) -> tuple[str, int | None, int | None]:
    """Distinguish queue and execution time from copied Actions job records."""
    if job.get("conclusion") == "skipped":
        return "skipped", None, None
    created, started, completed = (job.get(field) for field in ("created_at", "started_at", "completed_at"))
    unassigned = job.get("hosted_runner_assignment_failure") is True
    # WHY: GitHub gives copied jobs new IDs, creation times and attempt numbers,
    # while preserving the execution timestamps of the earlier attempt.
    if completion_predates_job(job) and (not started or datetime.fromisoformat(started) >= datetime.fromisoformat(created)):
        return "reused", None, 0 if unassigned else None
    if created and started and datetime.fromisoformat(started) < datetime.fromisoformat(created):
        return "reused", None, 0 if unassigned else elapsed_seconds(started, completed, now)
    disposition = "rerun" if job["name"] in prior_names else "new"
    if unassigned:
        # The acquisition failure annotation proves that the reported start was not execution.
        return disposition, elapsed_seconds(created, completed, now) if completed else None, 0
    if job.get("status") in {"queued", "waiting", "pending", "requested"}:
        return disposition, elapsed_seconds(created, None, now), None
    queue = elapsed_seconds(created, started, now) if started else None
    return disposition, queue, elapsed_seconds(started, completed, now)


NATIVE_PUBLICATION_JOB = "Publish verified native release assets"
NIGHTLY_PUBLICATION_JOBS = {
    "Publish both verified container variants",
    NATIVE_PUBLICATION_JOB,
    "Advance both verified nightly image channels",
}
NIGHTLY_SEAL_JOB = "Seal base candidate and qualified optional packages"
STABLE_REHEARSAL_JOBS = {
    "windows-x64 packaged lifecycle",
    "Upgrade the Linux x64 musl profile",
    "Upgrade the signed Android profile (API 34)",
    "windows-x86 packaged release candidate",
    "Verify the LoongArch package and guest independently",
    "Assemble verified application, native and container candidate",
    NIGHTLY_SEAL_JOB,
}
STABLE_REHEARSAL_ARTIFACTS = {
    # WHY: The import suite's XML cannot establish that a stopped Stable download survived.
    "stable-windows-x64-profile-upgrade",
    "windows-x64-partial-upgrade",
    "linux-amd64-partial-upgrade",
    "emulebb-rust-android-profile-upgrade",
    "emulebb-rust-port-candidate-windows-x86",
    "emulebb-rust-release-candidate",
}
STABLE_HOLD_JOB = "Hold the sealed Stable candidate for an approved tag"
STABLE_WAIT_STEP = "Wait for the bound Stable tag"
STAGED_MAIN_JOBS = STABLE_REHEARSAL_JOBS | {
    "Prepare release identity",
    "Require green source checks",
    "Verify the exact release ZIP in native Windows 10 x86",
    "Verify IBM Z package and guest independently",
}
STAGED_PUBLICATION_JOBS = NIGHTLY_PUBLICATION_JOBS | {
    "Verify GitHub release state before registry publication",
    "Retain the newest 14 nightlies",
}
PORT_DEPENDENT_JOBS = {
    # Each GNU guest and its verifier require the sibling package generated
    # in the same attempt. The caller identifies which CPU owns that package.
    **{
        f"Build and independently qualify the GNU/Linux {cpu} archive": {
            "Replay the same-attempt GNU archive in an isolated guest",
            "Read back the GNU package and guest evidence independently",
        }
        for cpu in ("ARMv7", "RISC-V64", "PPC64LE", "i686")
    },
    "Build and independently qualify the IBM Z archive": {
        "Replay the same IBM Z package in full-system QEMU",
        "Verify IBM Z package and guest independently",
    },
    "Build and independently qualify the LoongArch64 archive": {
        "Install and replay the LoongArch guest",
        "Verify the LoongArch package and guest independently",
    },
}


def nightly_phases(run: dict[str, Any], jobs: list[dict[str, Any]]) -> dict[str, str]:
    """Report qualification and distribution independently of the workflow color."""
    if run.get("path") != ".github/workflows/nightly.yml":
        return {}
    statuses = {job["name"].rsplit(" / ", 1)[-1]: job_state(job)[0] for job in jobs}
    diagnostic = statuses.get("Read-only original APK diagnostic replay")
    if diagnostic and diagnostic != "skipped":
        return {"nightly": "diagnostic", "diagnostic": diagnostic}

    assembly = statuses.get("Assemble verified application, native and container candidate", "not-run")
    publishing = {name: statuses.get(name, "not-run") for name in NIGHTLY_PUBLICATION_JOBS}
    if all(state == "success" for state in publishing.values()):
        # The final tag and asset digests still need independent API verification.
        publication = "jobs-passed"
    elif any(state in RUN_FAILURE_CONCLUSIONS for state in publishing.values()):
        publication = "failed"
    elif any(state in {"queued", "in_progress", "waiting", "pending", "requested"} for state in publishing.values()):
        publication = "pending"
    else:
        publication = "not-run"
    seal = statuses.get(NIGHTLY_SEAL_JOB)
    if seal is not None:
        if seal == "success":
            distribution = "passed"
        elif seal in RUN_FAILURE_CONCLUSIONS:
            distribution = "failed"
        else:
            distribution = "not-run" if seal == "skipped" else "pending"
    else:
        candidates = [job_state(job) for job in jobs if job["name"].startswith("Build optional distribution candidates / ")]
        states = {state for state, _ in candidates}
        if states & RUN_FAILURE_CONCLUSIONS or any(steps for _, steps in candidates):
            distribution = "failed"
        elif states & {"queued", "in_progress", "waiting", "pending", "requested"}:
            distribution = "pending"
        elif "success" in states:
            distribution = "passed"
        else:
            distribution = "not-run"
    return {"qualification": assembly, "publication": publication, "distribution": distribution}


def runner_evidence(job: dict[str, Any]) -> dict[str, Any]:
    """Keep numeric assignment IDs and public OpenBSD groups without host names."""
    evidence = {}
    for key, field in (("runner_id", "runnerId"), ("runner_group_id", "runnerGroupId")):
        if type(job.get(key)) is int and job[key] > 0:
            evidence[field] = job[key]
    if job.get("runner_group_name") in (OPENBSD_RELEASE_GROUP, OPENBSD_REHEARSAL_GROUP):
        evidence["runnerGroupName"] = job["runner_group_name"]
    return evidence


def original_execution(job: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Resolve a copied success only to its unique original execution in the same run."""
    now = datetime.now(timezone.utc)
    if job_timing(job, set(), now)[0] != "reused":
        return job
    # WHY: Failed-only reruns can copy completion timestamps but omit runner identity.
    matches = [row for row in history
               if all(row.get(key) == job.get(key) for key in ("run_id", "head_sha", "name", "completed_at"))
               and 0 < row["run_attempt"] < job["run_attempt"] and row["id"] != job["id"]
               and row.get("status") == "completed" and row.get("conclusion") == "success"
               and row.get("started_at") and job_timing(row, set(), now)[0] != "reused"]
    if len(matches) != 1:
        return None
    original = matches[0]
    if (job.get("started_at") and datetime.fromisoformat(job["started_at"]) < datetime.fromisoformat(job["created_at"])
            and job["started_at"] != original["started_at"]):
        return None
    if any(job.get(key) and job[key] != original.get(key)
           for key in ("runner_id", "runner_group_id", "runner_group_name")):
        return None
    return original


def is_rust_stable(run: dict[str, Any]) -> bool:
    return (run.get("path") == ".github/workflows/release.yml"
            and (run.get("repository") or {}).get("full_name") == RUST_REPO)


def stable_retry_block(run: dict[str, Any], jobs: list[dict[str, Any]]) -> str | None:
    """Protect immutable Stable publication across attempts of the same run."""
    # WHY: An optional failure can leave a published run red. Retrying even
    # an upstream job can replay publication through its dependents.
    if is_rust_stable(run) and any(
        job["name"].rsplit(" / ", 1)[-1] == NATIVE_PUBLICATION_JOB and job.get("conclusion") == "success"
        for job in jobs
    ):
        return "Retry unavailable: native Stable publication succeeded and the release is immutable."
    return None


def report_attempt(run: dict[str, Any], jobs: list[dict[str, Any]],
                   previous: dict[int, tuple[str, tuple[str, ...], str | None]], history: list[dict[str, Any]],
                   destination: Path | None, *, announce: bool = True) -> bool:
    """Update the snapshot, optionally report transitions, and identify actionable failures."""
    now = datetime.now(timezone.utc)
    elapsed = elapsed_seconds(run.get("run_started_at"),
                              run.get("updated_at") if run.get("status") == "completed" else None, now)
    counts = Counter(job_state(job)[0] for job in jobs)
    count_summary = " ".join(f"{name}={count}" for name, count in sorted(counts.items()))
    prior_names = {row["name"] for row in history}
    timings = {job["id"]: job_timing(job, prior_names, now) for job in jobs}
    leaf_names = {job["id"]: job["name"].rsplit(" / ", 1)[-1] for job in jobs}
    leaf_counts = Counter(leaf_names.values())
    kinds = {job["id"]: failure_kind(job) for job in jobs}
    superseded = run.get("conclusion") == "cancelled" and "superseded-run" in kinds.values()
    actionable_ids = {
        job["id"] for job in jobs
        if not superseded and job.get("run_attempt") == run["run_attempt"] and timings[job["id"]][0] != "reused"
        and actionable_job_failure(job)
    }
    primary_ids = {job_id for job_id in actionable_ids if kinds[job_id] != "required-verdict"}
    verdict_ids = actionable_ids - primary_ids
    # A lone verdict can still identify a broken workflow decision. When there
    # are direct failures, prefer those jobs while retaining the verdict record.
    focus_ids = primary_ids or actionable_ids
    failure_times = {}
    for job in jobs:
        if job["id"] in actionable_ids:
            failure_elapsed = job_failure_elapsed(run.get("run_started_at"), job, now)
            if failure_elapsed is not None:
                failure_times[job["id"]] = failure_elapsed
    first_failure_id = min(focus_ids, key=lambda job_id: (job_id not in failure_times,
                                                         failure_times.get(job_id, 0), job_id), default=None)
    disposition_counts = Counter(state for state, _, _ in timings.values())
    max_queue = max((queue for _, queue, _ in timings.values() if queue is not None), default=None)
    max_execution = max((execution for state, _, execution in timings.values()
                         if state != "reused" and execution is not None), default=None)
    phases = nightly_phases(run, jobs)
    phase_summary = "".join(f" {name}={state}" for name, state in phases.items())
    terminal = run["status"] == "completed"
    if announce:
        failure_summary = ""
        if terminal and actionable_ids:
            failure_summary = f" directFailures={len(primary_ids)} requiredVerdictFailures={len(verdict_ids)}"
        print(f"run {run['id']} attempt {run['run_attempt']}: {run.get('conclusion') or run['status']}"
              f" elapsed={elapsed if elapsed is not None else '?'}s {count_summary}{failure_summary}"
              f" rerun={disposition_counts['rerun']} reused={disposition_counts['reused']}"
              f" maxQueue={max_queue if max_queue is not None else '?'}s"
              f" maxExecution={max_execution if max_execution is not None else '?'}s{phase_summary}", flush=True)
    snapshot = []
    requirements: dict[int, dict[str, Any]] = {}
    by_id = {job["id"]: job for job in jobs}
    retryable_job_ids = []
    retry_scope_messages = []
    retry_block = stable_retry_block(run, jobs + history)
    if retry_block and run.get("conclusion") in RUN_FAILURE_CONCLUSIONS:
        retry_scope_messages.append(retry_block)
    for job in jobs:
        state, steps, active_step = job_transition(job)
        kind = kinds[job["id"]]
        disposition, queue, duration = timings[job["id"]]
        group = None
        if (not retry_block and not superseded and (not terminal or run.get("conclusion") in RUN_FAILURE_CONCLUSIONS)
                and kind != "job-execution-deadline" and job.get("run_attempt") == run["run_attempt"]
                and actionable_job_failure(job)
                and (job["id"] in focus_ids or job.get("assignment_source_job"))):
            producers = port_package_producers(run, job, jobs)
            # WHY: multiple failed guests can share one successful producer. A
            # single producer replay already schedules all of its dependents.
            if producers is not None and len(producers) == 1:
                group = requirements.setdefault(producers[0], {
                    "scope": "producer-and-dependents", "producerJobId": producers[0],
                    "producerAttempt": by_id[producers[0]]["run_attempt"], "failedJobIds": [],
                })
                group["failedJobIds"].append(job["id"])
            else:
                group = {"scope": "direct" if producers is None else "unresolved", "failedJobIds": [job["id"]]}
                requirements[job["id"]] = group
            if exact_failed_job(run, job) and len(group["failedJobIds"]) == 1:
                if blocked := port_retry_scope(run, job, jobs):
                    retry_scope_messages.append(blocked)
                else:
                    retryable_job_ids.append(job["id"])
        snapshot.append({"id": job["id"], "attempt": job.get("run_attempt"),
                         "name": job["name"], "state": state, "disposition": disposition,
                         "queueSeconds": queue, "elapsedSeconds": duration,
                         "failedSteps": steps, "firstFailedStep": steps[0] if steps else None,
                         "activeStep": active_step,
                         "failureKind": kind, "failureElapsedSeconds": failure_times.get(job["id"]),
                         "url": job.get("html_url"), **runner_evidence(job)})
        if job["name"] == OPENBSD_ARM64_JOB and state == "success" and disposition == "reused":
            original = original_execution(job, history)
            if original is not None and original is not job:
                snapshot[-1].update(runner_evidence(original), assignmentSourceJobId=original["id"])
        if "assignment_source_job" in job:
            snapshot[-1]["assignmentSourceJobId"] = job["assignment_source_job"]
        if not announce or previous.get(job["id"]) == (state, steps, active_step) or state == "skipped":
            continue
        if not previous and state in {"success", "neutral"} and disposition != "rerun":
            continue
        leaf = leaf_names[job["id"]]
        name = job["name"] if leaf_counts[leaf] > 1 else leaf
        suffix = f" step={', '.join(steps)}" if steps else f" active={active_step}" if active_step else ""
        if state in RUN_FAILURE_CONCLUSIONS:
            if job["id"] in failure_times:
                label = "firstFailureAt" if job["id"] == first_failure_id else "failedAt"
                suffix += f" {label}={failure_times[job['id']]}s"
            if group and not terminal:
                suffix += f" job={job['id']} replay=pending scope={group['scope']}"
                if "producerJobId" in group:
                    suffix += f" producer={group['producerJobId']} producerAttempt={group['producerAttempt']}"
            suffix += f" kind={kind} {job.get('html_url') or ''}"
        print(f"  {name}: {state} ({disposition}) queue={queue if queue is not None else '?'}s"
              f" execution={duration if duration is not None else '?'}s{suffix}", flush=True)
    if announce:
        for job_id in retryable_job_ids:
            print(f"  explicit retry: --run {run['id']} --attempt {run['run_attempt']} --retry-job {job_id}", flush=True)
        for message in retry_scope_messages:
            print(f"  {message}", flush=True)
    if destination is not None:
        payload = {"id": run["id"], "attempt": run["run_attempt"], "sourceSha": run.get("head_sha"),
                   "status": run["status"], "conclusion": run.get("conclusion"), "elapsedSeconds": elapsed,
                   "observedAt": now.isoformat(), "jobs": snapshot, "url": run.get("html_url"),
                   "firstFailure": next((job for job in snapshot if job["id"] == first_failure_id), None),
                   "directFailureJobIds": sorted(primary_ids),
                   "requiredVerdictFailureJobIds": sorted(verdict_ids),
                   "maxQueueSeconds": max_queue, "maxExecutionSeconds": max_execution,
                   "rerunJobs": [job["name"] for job in snapshot if job["disposition"] == "rerun"],
                   "retryableJobIds": retryable_job_ids,
                   "replayRequirements": list(requirements.values()),
                   "reusedJobCount": disposition_counts["reused"],
                   "phases": phases,
                   "earlierFailures": [
                       {"attempt": row["run_attempt"], "id": row["id"], "name": row["name"],
                        "state": row["conclusion"], "failedSteps": job_state(row)[1],
                        "failureKind": failure_kind(row), "url": row.get("html_url"), **runner_evidence(row)}
                       for row in history if row.get("conclusion") in RUN_FAILURE_CONCLUSIONS
                   ]}
        if retry_block and run.get("conclusion") in RUN_FAILURE_CONCLUSIONS:
            payload["retryBlockedReason"] = retry_block
        write_snapshot(destination, payload)
    return first_failure_id is not None


def exact_failed_job(run: dict[str, Any], job: dict[str, Any]) -> bool:
    return (run["status"] == "completed" and job.get("run_attempt") == run["run_attempt"]
            and actionable_job_failure(job))


JOB_LOG_READ_LIMIT = 32 * 1024 * 1024
JOB_LOG_LINE_BYTES = 8 * 1024
JOB_LOG_ERROR_LINES = 18
JOB_LOG_ASSERTION_PAIRS = 2  # Leave room for eight panic lines and six annotation lines.
JOB_ANNOTATION_LIMIT = 10
JOB_LOG_TAIL_LINES = 24
TERMINAL_ESCAPE = re.compile(
    r"(?:\x1b\]|\x9d)[^\x07\x1b\x9c]*(?:\x07|\x1b\\|\x9c|\Z)"
    r"|(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]"
)
CREDENTIAL_LINE = re.compile(r"\b(?:authorization|cookie|[a-z0-9_-]*(?:token|password|secret|api[-_]?key))\s*[:=]", re.I)
CREDENTIAL_TOKEN = re.compile(r"\b(?:gh[pousr]_|github_pat_|glpat-|npm_)[A-Za-z0-9_-]+\b")
SENSITIVE_URL = re.compile(r"https?://[^\s<>'\"]+", re.I)

JOB_LOG_ERROR = re.compile(
    r"(?:panicked at\b|##\[error\]|(?:^|\s)(?:error(?:\[[A-Z]\d+\])?|fatal|fail|[A-Z][A-Z0-9_]*Error):(?:\s|$))",
    re.I,
)


def sanitized_job_log_line(line: str) -> str:
    """Render one remote log line without terminal controls or common credentials."""
    line = TERMINAL_ESCAPE.sub("", line)
    line = "".join(char for char in line if not category(char).startswith("C"))
    if CREDENTIAL_LINE.search(line):
        return "[credential-bearing line redacted]"
    line = CREDENTIAL_TOKEN.sub("[credential redacted]", line)
    # Signed URLs may carry credentials in either the authority or the query.
    line = SENSITIVE_URL.sub("[URL redacted]", line)
    return line[:1000] + ("…" if len(line) > 1000 else "")


class JobLogUnavailable(RuntimeError):
    """The selected terminal job has no readable GitHub log."""


def job_log_lines(repo: str, job_id: int) -> Iterator[bytes]:
    """@brief Stream bounded first fragments of nonempty lines without retaining raw logs."""
    received = 0
    continued = False
    with subprocess.Popen(
        # WHY: gh rejects ANSI-bearing responses unless explicitly enabled.
        # The only destination is this pipe and every printed line is sanitized.
        ["gh", "api", "--allow-escape-sequences", "--method", "GET", f"repos/{repo}/actions/jobs/{job_id}/logs"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ) as process:
        assert process.stdout is not None
        deadline = Timer(60, process.kill)
        deadline.start()
        try:
            while raw := process.stdout.readline(JOB_LOG_LINE_BYTES):
                received += len(raw)
                if received > JOB_LOG_READ_LIMIT:
                    process.kill()
                    raise RuntimeError("Job log exceeds the read limit; inspect the job on GitHub")
                if not continued and raw.strip():
                    yield raw
                continued = not raw.endswith(b"\n")
            status = process.wait()
        finally:
            deadline.cancel()
    if status:
        # WHY: gh may emit a response containing an expiring signed URL or raw log bytes.
        raise JobLogUnavailable(f"Log for terminal job {job_id} is unavailable from GitHub")


def rust_panic_message(raw: bytes) -> str:
    """@brief Ignore terminal escapes and optional Actions timestamps when matching Rust diagnostics."""
    line = TERMINAL_ESCAPE.sub("", raw.decode("utf-8", errors="replace"))
    return re.sub(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z\s+", "", line).strip()


def download_job_log_evidence(repo: str, job_id: int) -> tuple[list[bytes], list[bytes]]:
    """Retain bounded error context and the closing log lines without spilling raw logs."""
    errors: deque[tuple[int, bytes]] = deque(maxlen=JOB_LOG_ERROR_LINES)
    previous: deque[tuple[int, bytes]] = deque(maxlen=4)
    tail: deque[tuple[int, bytes]] = deque(maxlen=JOB_LOG_TAIL_LINES)
    first_annotation: list[tuple[int, bytes]] = []
    # Cargo --no-fail-fast can print thousands of later test lines, backtraces
    # and generic target failures before the runner's first annotation.
    panic_context: list[tuple[int, bytes]] = []
    assertion_context: list[tuple[int, bytes]] = []
    keep_reason = False
    last_annotation: tuple[int, bytes] | None = None
    context = 0
    for index, raw in enumerate(job_log_lines(repo, job_id)):
        tail.append((index, raw))
        if b"##[error]" in raw:
            # A noisy Docker teardown can displace the failing command
            # and a separate upload error from the rolling excerpt.
            if not first_annotation:
                first_annotation = list(tail)[-5:]
            last_annotation = (index, raw)
        if keep_reason:
            panic_context.append((index, raw))
            keep_reason = False
        elif b"panicked at" in raw and len(panic_context) < 8:
            panic_context.append((index, raw))
            keep_reason = True
        # WHY: Later target failures evict the compared values from the rolling
        # excerpt. Reserve only complete pairs immediately after a retained reason.
        if (panic_context and panic_context[-1][0] == index - 2
                and len(assertion_context) < 2 * JOB_LOG_ASSERTION_PAIRS):
            reason, left, right = (rust_panic_message(tail[i][1]) for i in (-3, -2, -1))
            if (re.match(r"assertion `left (?:==|!=) right` failed(?:$|:)", reason)
                    and left.startswith("left: ") and right.startswith("right: ")):
                assertion_context.extend((tail[-2], tail[-1]))
        if JOB_LOG_ERROR.search(TERMINAL_ESCAPE.sub("", raw.decode("utf-8", errors="replace"))):
            # WHY: a command's diagnostic often precedes the generic
            # process exit marker and disappears behind runner cleanup.
            errors.extend(previous)
            previous.clear()
            errors.append((index, raw))
            context = 2
        elif context:
            errors.append((index, raw))
            context -= 1
        else:
            previous.append((index, raw))
    tail_indexes = {index for index, _ in tail}
    if last_annotation is not None:
        first_annotation.append(last_annotation)
    reserved = first_annotation + panic_context + assertion_context
    earlier = {i: line for i, line in reserved if i not in tail_indexes}
    for i, line in reversed(errors):
        if len(earlier) >= JOB_LOG_ERROR_LINES:
            break
        if i not in tail_indexes:
            earlier[i] = line
    return [earlier[i] for i in sorted(earlier)], [line for _, line in tail]


RUST_CACHE_RUN = re.compile(r"Run Swatinem/rust-cache@[0-9a-f]{40}")
CARGO_ACTIVITY = re.compile(r"(Compiling|Checking) [A-Za-z0-9_-]+ v[0-9]")
CACHE_STEPS = {"Cache cargo dependencies", "Cache cargo build"}
# GitHub prefixes the reusable workflow's macOS jobs on pull requests.
# Keep the full name for log attribution and scope comparisons.
NATIVE_BUILD_JOB = re.compile(
    r"build\+test \((?:ubuntu|windows)-[\w.-]+\)"
    r"|(?:extra-platforms / )?(?:build\+test \(macos-[\w.-]+\)|Standalone shutdown \(macOS ARM64\))"
)
NATIVE_STEPS = {
    "Rust build/test gate", "Check Rust with Clippy", "Check the packet diagnostics binary",
    "Compile and run the workspace tests", "Build the debug and release workspace",
    "Test VPN leak protection", "Build and stop the exact standalone daemon",
    "Check workspace Clippy before platform fanout", "Check WebUI types before compiler fanout",
}


def cache_observations(lines: Iterator[bytes]) -> dict[str, Any]:
    """@brief Extract recognized rust-cache outcomes without retaining paths, keys or raw output."""
    result = {}
    phase = ""
    target = ""
    for raw in lines:
        line = raw.decode("utf-8", errors="replace").partition(" ")[2].strip()
        if line.startswith("##[group]") and RUST_CACHE_RUN.fullmatch(line.removeprefix("##[group]")):
            phase = "config"
        elif not phase:
            continue
        elif line.startswith("##[group]Run "):
            phase = "work"
        elif line == "Post job cleanup.":
            phase = "post"
        elif phase == "work":
            # WHY: A slower runner can do less compilation even when its wall time increases.
            message = re.sub(r"\x1b\[[0-9;]*m", "", line).strip()
            if match := CARGO_ACTIVITY.match(message):
                counts = result.setdefault("cargoMessages", {"Compiling": 0, "Checking": 0})
                counts[match[1]] += 1
        elif phase == "config" and line.startswith("CARGO_TARGET_DIR: "):
            target = line.removeprefix("CARGO_TARGET_DIR: ").replace("\\", "/")
        elif phase == "config" and line == "Cache Paths:":
            phase = "paths"
        elif phase == "paths":
            # WHY: A checkout-local cache can hit even when Cargo builds outside the checkout.
            path = line.replace("\\", "/")
            if line == "Cache Key:":
                phase = "restore"
            elif path == target and path.endswith(("/emulebb-rust-out/builds/rust/target",
                                                     "/emulebb-shutdown/builds/rust/target")):
                result["target"] = "external"
            elif path.endswith("/emulebb-rust/emulebb-rust/target"):
                result["target"] = "checkout"
        elif phase in {"restore", "save"} and (size := re.fullmatch(r"Cache Size: .+ \(([0-9]{1,16}) B\)", line)):
            result[f"{phase}Bytes"] = int(size[1])
        elif phase == "restore":
            if line == "No cache found.":
                result["restore"] = "miss"
            elif match := re.fullmatch(r'Restored from cache key ".+" full match: (true|false)\.', line):
                result.update(restore="hit", fullMatch=match[1] == "true")
        elif phase == "post":
            if line == "Cache up-to-date.":
                result["save"] = "up-to-date"
            elif line == "... Saving cache ...":
                phase = "save"
        elif phase == "save" and line == "Cache saved successfully":
            result["save"] = "saved"
        elif phase == "save" and (sent := re.fullmatch(
                r"Sent ([0-9]{1,16}) of ([0-9]{1,16}) \(100(?:\.0+)?%\), .+", line)):
            # WHY: Some runners end with upload progress. Only a later restore proves reuse.
            if int(sent[1]) == int(sent[2]) > 0 and result.get("save") != "saved":
                result.update(save="uploaded", saveBytes=int(sent[2]))
    return result


def native_cache_report(run_id: int, destination: Path | None) -> None:
    """@brief Read one completed Rust CI attempt without polling or modifying the run."""
    run = read_run(RUST_REPO, run_id)
    if ((run.get("repository") or {}).get("full_name") != RUST_REPO or run.get("status") != "completed"
            or run.get("path") not in RUST_VALIDATION_PATHS
            or not re.fullmatch(r"[0-9a-f]{40}", run.get("head_sha") or "")):
        raise RuntimeError("Expected a completed Rust CI or optional platforms run with a source SHA")
    jobs = read_attempt_jobs(RUST_REPO, run)
    history = previous_jobs(RUST_REPO, run)
    prior_names = {row["name"] for row in history}
    now = datetime.now(timezone.utc)
    rows = []
    for job in jobs:
        if not (NATIVE_BUILD_JOB.fullmatch(job["name"])
                or job["name"] in {"Clippy + WebUI typecheck preflight",
                                   "Clippy + WebUI typecheck preflight / Clippy + WebUI typecheck preflight"}):
            continue
        if (job.get("status") != "completed" or job.get("head_sha") != run["head_sha"]
                or not 1 <= job["run_attempt"] <= run["run_attempt"]):
            raise RuntimeError("Inconsistent native job identity or state")
        disposition, queue, execution = job_timing(job, prior_names, now)
        if job["run_attempt"] < run["run_attempt"] or disposition == "reused":
            disposition, queue, execution = "reused", None, None
        elif disposition != "skipped" and not job.get("steps") and not job.get("runner_id"):
            disposition, queue, execution = "unassigned", elapsed_seconds(
                job.get("created_at"), job.get("completed_at"), now), None
        cache = {"restore": "unknown", "target": "unknown", "save": "unknown"}
        steps = {}
        rows.append({"id": job["id"], "attempt": job["run_attempt"], "name": job["name"],
                     "conclusion": job.get("conclusion"), "disposition": disposition,
                     "startedAt": job.get("started_at"), "completedAt": job.get("completed_at"),
                     "queueSeconds": queue, "executionSeconds": execution, "steps": steps, "cache": cache})
        if disposition == "reused" and job.get("conclusion") == "success":
            if original := original_execution(job, history):
                rows[-1].update(sourceJobId=original["id"], sourceAttempt=original["run_attempt"])
        if disposition not in {"new", "rerun"}:
            continue
        for step in job.get("steps") or []:
            name = step["name"]
            action = name.removeprefix("Post ")
            cache_step = action in CACHE_STEPS or RUST_CACHE_RUN.fullmatch(action)
            if name not in NATIVE_STEPS and not cache_step:
                continue
            seconds = elapsed_seconds(step.get("started_at"), step.get("completed_at"), now) if (
                step.get("completed_at") and step.get("conclusion") != "skipped") else None
            steps[name] = {"conclusion": step.get("conclusion"), "seconds": seconds}
            if cache_step and action == name and step.get("conclusion") != "skipped":
                try:
                    cache.update(cache_observations(job_log_lines(RUST_REPO, job["id"])))
                except (OSError, RuntimeError):
                    cache["log"] = "unavailable"
    wall = elapsed_seconds(run.get("run_started_at"), run["updated_at"], now) if run.get("updated_at") else None
    payload = {"repository": RUST_REPO, "workflow": run["path"], "sourceSha": run["head_sha"],
               "headBranch": run.get("head_branch"),
               "executedJobs": sorted(j["name"] for j in jobs if j.get("conclusion") != "skipped"),
               "event": run.get("event"), "elapsedSeconds": wall,
               "runId": run_id, "attempt": run["run_attempt"], "conclusion": run.get("conclusion"), "jobs": rows}
    if destination:
        write_snapshot(destination, payload)
    print(json.dumps(payload))


def compare_native_cache_reports(first: dict[str, Any], second: dict[str, Any]) -> dict[str, Any]:
    """@brief Compare two fresh, like-for-like native dispatches without reading GitHub."""
    def selected(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
        # WHY: Full and narrow runs can have identical native rows. Include the other executed jobs.
        if (report["repository"] != RUST_REPO or report["workflow"] not in RUST_VALIDATION_PATHS
                or report["event"] != "workflow_dispatch" or report["conclusion"] != "success"
                or report["attempt"] != 1 or not report["headBranch"] or not report["executedJobs"]
                or type(report["runId"]) is not int or report["runId"] < 1
                or not re.fullmatch(r"[0-9a-f]{40}", report["sourceSha"])):
            raise ValueError("Expected a successful first-attempt Rust validation dispatch")
        native = {}
        for row in report["jobs"]:
            name = row["name"]
            if not NATIVE_BUILD_JOB.fullmatch(name):
                continue
            if row["disposition"] == "skipped" and name not in report["executedJobs"]:
                continue
            if (name in native or row["disposition"] != "new" or row["attempt"] != report["attempt"]
                    or row["conclusion"] != "success" or name not in report["executedJobs"]):
                raise ValueError("Expected distinct fresh successful native jobs")
            native[name] = row
        expected = [name for name in report["executedJobs"] if NATIVE_BUILD_JOB.fullmatch(name)]
        if not native or sorted(native) != sorted(expected):
            raise ValueError("Incomplete native job coverage")
        return native

    def step_totals(row: dict[str, Any]) -> tuple[int, int]:
        build, cache = [], {}
        for name, step in row["steps"].items():
            seconds = step["seconds"]
            if type(seconds) is not int or seconds < 0 or step["conclusion"] != "success":
                raise ValueError("Incomplete native step timing")
            if name in NATIVE_STEPS:
                build.append(seconds)
            else:
                action = name.removeprefix("Post ")
                if action not in CACHE_STEPS and not RUST_CACHE_RUN.fullmatch(action):
                    raise ValueError("Unexpected native step")
                cache[name] = seconds
        if not build or len(cache) != 2 or not any(f"Post {name}" in cache for name in cache):
            raise ValueError("Expected build, cache and post-cache timings")
        return sum(build), sum(cache.values())

    def restore(before: dict[str, Any], after: dict[str, Any]) -> str:
        if (before["target"] != "external" or after["target"] != "external"
                or before["restore"] != "miss" or before["save"] not in {"saved", "uploaded"}):
            return "unknown"
        if after["restore"] == "miss":
            return "miss"
        if after["restore"] == "hit" and type(after.get("fullMatch")) is bool:
            return "full" if after["fullMatch"] else "partial"
        return "unknown"

    try:
        left, right = selected(first), selected(second)
        identity = ("workflow", "sourceSha", "headBranch", "executedJobs")
        if (first["runId"] == second["runId"] or left.keys() != right.keys()
                or any(first[k] != second[k] for k in identity)):
            raise ValueError("Use distinct runs on the same source, branch, workflow and job selection")
        rows = []
        for name in sorted(left):
            a, b = left[name], right[name]
            # Independent lanes may overlap once a particular native job has finished saving its cache.
            if (not (datetime.fromisoformat(a["startedAt"]) <= datetime.fromisoformat(a["completedAt"])
                     <= datetime.fromisoformat(b["startedAt"]) <= datetime.fromisoformat(b["completedAt"]))
                    or a["id"] == b["id"] or a["steps"].keys() != b["steps"].keys()):
                raise ValueError("Compare sequential native executions with identical successful steps")
            build_a, cache_a = step_totals(a)
            build_b, cache_b = step_totals(b)
            rows.append({"name": name, "restore": restore(a["cache"], b["cache"]),
                         "saveBytes": a["cache"].get("saveBytes"), "restoreBytes": b["cache"].get("restoreBytes"),
                         "earlierCargoMessages": a["cache"].get("cargoMessages"),
                         "laterCargoMessages": b["cache"].get("cargoMessages"),
                         "queueSecondsDelta": b["queueSeconds"] - a["queueSeconds"],
                         "executionSecondsDelta": b["executionSeconds"] - a["executionSeconds"],
                         "buildSecondsDelta": build_b - build_a, "cacheSecondsDelta": cache_b - cache_a})
        return {"workflow": first["workflow"], "sourceSha": first["sourceSha"], "headBranch": first["headBranch"],
                "executedJobs": first["executedJobs"],
                "earlierRunId": first["runId"], "laterRunId": second["runId"],
                "elapsedSecondsDelta": second["elapsedSeconds"] - first["elapsedSeconds"], "jobs": rows}
    except (KeyError, AttributeError, TypeError) as exc:
        raise ValueError("Incomplete native cache report. Regenerate it with --native-cache-report.") from exc


def job_check_annotations(repo: str, job: dict[str, Any]) -> list[tuple[str, str]]:
    """Read public-facing messages from the check run linked by the exact job."""
    value = job.get("check_run_url")
    if not isinstance(value, str):
        return []
    url = urlsplit(value)
    endpoint = re.fullmatch(rf"/(repos/{re.escape(repo)}/check-runs/[1-9][0-9]*)", url.path, re.I)
    if url.scheme != "https" or url.netloc != "api.github.com" or not endpoint or url.query or url.fragment:
        return []
    try:
        # WHY: Requests for evidence never retry. API failures may contain private details.
        rows = run_gh(["api", "--method", "GET",
                       f"{endpoint[1]}/annotations?per_page={JOB_ANNOTATION_LIMIT}"], timeout=20)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired):
        return []
    if not isinstance(rows, list):
        return []
    messages = []
    for row in rows[:JOB_ANNOTATION_LIMIT]:
        if not isinstance(row, dict) or row.get("annotation_level") not in {"failure", "warning", "notice"}:
            continue
        message = row.get("message")
        if isinstance(message, str) and message.strip():
            messages.append((row["annotation_level"], message))
    return messages


def print_job_evidence_line(raw: str, prefix: str) -> None:
    """Print sanitized evidence using the current pipe's encoding."""
    if line := sanitized_job_log_line(raw):
        encoding = sys.stdout.encoding or "utf-8"
        print(prefix + line.encode(encoding, errors="backslashreplace").decode(encoding))


def report_failed_job_log(repo: str, run_id: int, attempt: int, job_id: int) -> None:
    """Show a failed job's log without waiting for unrelated jobs in its run."""
    job = read_api(f"repos/{repo}/actions/jobs/{job_id}")
    if (not isinstance(job, dict) or job.get("id") != job_id or job.get("run_id") != run_id
            or job.get("run_attempt") != attempt):
        raise RuntimeError("Job log requires a job from the exact requested run and attempt")
    if job.get("status") != "completed" or job.get("conclusion") not in RUN_FAILURE_CONCLUSIONS:
        raise RuntimeError("Job log requires a terminal job with a failure conclusion")
    steps = job.get("steps")
    no_executed_steps = isinstance(steps, list) and all(
        isinstance(step, dict) and not step.get("started_at")
        and step.get("conclusion") in {"cancelled", "skipped"} for step in steps
    )
    if no_executed_steps:
        errors, tail = [], []
    else:
        try:
            errors, tail = download_job_log_evidence(repo, job_id)
        except JobLogUnavailable:
            # GitHub may retain the check annotations after a job log expires.
            errors, tail = [], []
    title = f"job {job_id} run {run_id} attempt {attempt}: {job['conclusion']}"
    if not (errors or tail):
        annotations = job_check_annotations(repo, job)
        if not annotations:
            raise JobLogUnavailable(f"No log or check annotations are available for terminal job {job_id}")
        reason = "no executed steps" if no_executed_steps else "log unavailable"
        print(f"{title} ({reason}; sanitized check annotations)")
        for level, message in annotations:
            for raw in message[:JOB_LOG_LINE_BYTES].split("\n", maxsplit=2)[:2]:
                print_job_evidence_line(raw, f"  | {level}: ")
        return
    print(f"{title} (sanitized job log)")
    for label, block in (("earlier errors and context", errors), ("log tail", tail)):
        if block:
            print(f"  {label}")
        for raw in block:
            print_job_evidence_line(raw.decode("utf-8", errors="replace"), "  | ")


def port_package_producers(run: dict[str, Any], job: dict[str, Any],
                           jobs: list[dict[str, Any]]) -> list[int] | None:
    """Identify successful same-run producers for a guest bound to its producer attempt."""
    if ((run.get("repository") or {}).get("full_name") != RUST_REPO
            or run.get("path") not in {".github/workflows/nightly.yml", ".github/workflows/release.yml"}):
        return None
    parent, separator, leaf = job["name"].rpartition(" / ")
    lane = parent.rsplit(" / ", 1)[-1]
    # WHY: the Windows media builder checks the current attempt against the
    # ZIP manifest. Its producer is a sibling, including inside Nightly.
    if leaf == "Verify the exact release ZIP in native Windows 10 x86":
        producer_name = parent + separator + "windows-x86 packaged release candidate"
    elif leaf in PORT_DEPENDENT_JOBS.get(lane, ()):
        producer_name = parent + " / package / Build the exact portable GNU archive"
    else:
        return None
    return [row["id"] for row in jobs
            if row["name"] == producer_name and row["run_id"] == run["id"]
            and 0 < row["run_attempt"] <= run["run_attempt"] and row["conclusion"] == "success"]


def port_retry_scope(run: dict[str, Any], job: dict[str, Any], jobs: list[dict[str, Any]]) -> str | None:
    """Explain when a guest or verifier needs a fresh upstream package."""
    producers = port_package_producers(run, job, jobs)
    if producers is None:
        return None
    message = f"Job {job['id']} requires its package producer in the same attempt."
    if len(producers) == 1:
        return (f"{message} Rerun upstream package job {producers[0]} with its dependents in this run: "
                f"--run {run['id']} --attempt {run['run_attempt']} --retry-job {job['id']} --with-port-package")
    return f"{message} Check the same-run package producer and its dependents before retrying."


def verify_branch_head(repo: str, ref: str, sha: str, operation: str) -> None:
    """Require the full Git ref and commit before a dispatch or push retry."""
    branch = read_api(f"repos/{repo}/git/ref/heads/{quote(ref, safe='/')}")
    if (not isinstance(branch, dict) or branch.get("ref") != f"refs/heads/{ref}"
            or (branch.get("object") or {}).get("sha") != sha):
        raise RuntimeError(f"{repo} branch {ref} does not point to {sha}; no {operation} was sent")


def verify_retry_source(repo: str, run: dict[str, Any], ref: str, sha: str) -> None:
    """@brief Check the live branch or pull request before an explicitly pinned job retry."""
    if (not ref or not re.fullmatch(r"[a-f0-9]{40}", sha or "")
            or run.get("head_branch") != ref or run.get("head_sha") != sha
            or (run.get("repository") or {}).get("full_name") != repo
            or (run.get("head_repository") or {}).get("full_name") != repo):
        raise RuntimeError("Retry requires the selected run to match the same-repository branch and SHA")
    if run.get("event") == "workflow_dispatch":
        if repo != RUST_REPO or run.get("path") not in RUST_VALIDATION_PATHS or run.get("pull_requests") != []:
            raise RuntimeError("Source-pinned manual retries require a Rust validation workflow without an associated PR")
        verify_branch_head(repo, ref, sha, "retry")
        return
    if run.get("event") == "push":
        verify_branch_head(repo, ref, sha, "retry")
        return
    linked = run.get("pull_requests")
    if (run.get("event") != "pull_request" or not isinstance(linked, list) or len(linked) != 1
            or not isinstance(linked[0], dict) or type(linked[0].get("number")) is not int
            or linked[0]["number"] < 1):
        raise RuntimeError("Source-pinned retries require a push or one associated pull request")
    # GitHub reruns the original inputs, even if the base advanced during the wait.
    association = linked[0]
    number = association["number"]
    pr = read_api(f"repos/{repo}/pulls/{number}")
    if not isinstance(pr, dict) or pr.get("number") != number or pr.get("state") != "open":
        raise RuntimeError(f"Retry requires open pull request #{number}")
    for side in ("head", "base"):
        expected, current = association.get(side), pr.get(side)
        if (not isinstance(expected, dict) or not isinstance(current, dict)
                or not expected.get("ref") or not re.fullmatch(r"[a-f0-9]{40}", expected.get("sha") or "")
                or (side == "head" and (expected["ref"], expected["sha"]) != (ref, sha))
                or (current.get("repo") or {}).get("full_name") != repo
                or current.get("ref") != expected["ref"] or current.get("sha") != expected["sha"]):
            raise RuntimeError(f"Pull request #{number} {side} changed or could not be verified; no retry was sent")


def retry_job(repo: str, run_id: int, attempt: int, job_id: int, *, with_port_package: bool = False,
              ref: str | None = None, source_sha: str | None = None) -> None:
    """Request one job rerun after verifying its current failed attempt."""
    run = read_run(repo, run_id)
    if run["run_attempt"] != attempt or run["status"] != "completed":
        raise RuntimeError("Retry requires the requested run attempt to be current and completed")
    jobs = read_attempt_jobs(repo, run)
    job = next((row for row in jobs if row["id"] == job_id and row.get("run_attempt") == attempt), None)
    if not job:
        raise RuntimeError("Retry requires a failed job from that exact attempt")
    history = None
    if blocked := stable_retry_block(run, jobs):
        raise RuntimeError(blocked)
    if is_rust_stable(run) and attempt > 1:
        history = previous_jobs(repo, run)
        if blocked := stable_retry_block(run, history):
            raise RuntimeError(blocked)
    observed: dict[int, str | None] = {}
    if run.get("conclusion") == "cancelled" and any(
        observe_cancellation(repo, row, observed).get("superseded_run") is True
        for row in jobs if row.get("run_attempt") == attempt
    ):
        raise RuntimeError("The selected workflow attempt was superseded by a newer run")
    job = observe_cancellation(repo, job, observed)
    if not actionable_job_failure(job) and job.get("conclusion") == "cancelled" and completion_predates_job(job):
        original = assignment_history_candidates(job, history if history is not None else previous_jobs(repo, run))
        if len(original) == 1:
            job = inherit_runner_assignment(job, [observe_cancellation(repo, original[0], observed)])
    if not exact_failed_job(run, job):
        raise RuntimeError("Retry requires a failed job from that exact attempt")
    producers = port_package_producers(run, job, jobs)
    if with_port_package:
        if producers is None or len(producers) != 1:
            raise RuntimeError("Port retry requires a recognized failed guest or verifier and one successful same-run package producer")
        target_id = producers[0]
        print(f"Retrying upstream package job {target_id} and its dependents for failed job {job_id}", flush=True)
    elif blocked := port_retry_scope(run, job, jobs):
        raise RuntimeError(blocked)
    else:
        target_id = job_id
    if ref is not None or source_sha is not None:
        if not ref or not source_sha or job.get("head_sha") != source_sha:
            raise RuntimeError("Supply --ref and the selected job's exact --source-sha to verify a retry")
        verify_retry_source(repo, run, ref, source_sha)
    try:
        run_gh(["api", "--method", "POST", f"repos/{repo}/actions/jobs/{target_id}/rerun"], json_output=False)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
        # WHY: an unsuccessful response can follow an accepted mutation.
        current = read_run(repo, run_id)
        if current["run_attempt"] <= attempt and current["status"] == "completed":
            raise RuntimeError(
                "Retry acceptance is unresolved. Observe the run before issuing any further request"
            ) from error
    print(f"Observe the retry at {run['html_url']}")


def verify_nightly_publication(repo: str, run: dict[str, Any], jobs: list[dict[str, Any]], tag: str) -> bool:
    """Require executed publication jobs and a final release on the producer commit."""
    if run.get("path") != ".github/workflows/nightly.yml" or not re.fullmatch(r"rust-v[0-9][A-Za-z0-9.+-]*", tag):
        raise RuntimeError("Publication verification requires a Nightly run and exact Rust tag")
    now = datetime.now(timezone.utc)
    executed = {job["name"].rsplit(" / ", 1)[-1] for job in jobs
                if job.get("conclusion") == "success" and job.get("started_at")
                and job_timing(job, set(), now)[0] != "reused"}
    if not NIGHTLY_PUBLICATION_JOBS <= executed:
        print("Publication skipped or incomplete. Expected publication jobs did not all pass.")
        return False
    if any(job["name"].rsplit(" / ", 1)[-1] == NIGHTLY_SEAL_JOB for job in jobs) and NIGHTLY_SEAL_JOB not in executed:
        print("Publication verification requires a successful same-attempt candidate seal.")
        return False
    release = read_api(f"repos/{repo}/releases/tags/{tag}")
    commit = read_api(f"repos/{repo}/commits/{tag}")
    assets = release["assets"]
    if (release["draft"] or not assets or commit["sha"] != run["head_sha"]
            or any(not re.fullmatch(r"sha256:[0-9a-f]{64}", asset.get("digest") or "") for asset in assets)):
        raise RuntimeError("Final release bytes or tag do not match the Nightly source")
    print(f"Verified Nightly publication with {len(assets)} digested assets {release['html_url']}")
    return True


def runner_group_items(endpoint: str, field: str) -> list[dict[str, Any]]:
    """@brief Require complete GitHub runner group listings with distinct record IDs."""
    pages = read_api(f"{endpoint}?per_page=100", paginate=True)
    if not isinstance(pages, list) or not pages:
        raise RuntimeError(f"Missing runner group listing for {field}")
    items = []
    ids = set()
    for page in pages:
        if not isinstance(page, dict) or not isinstance(page.get(field), list):
            raise RuntimeError(f"Invalid runner group listing for {field}")
        for item in page[field]:
            if (not isinstance(item, dict) or type(item.get("id")) is not int
                    or item["id"] < 1 or item["id"] in ids):
                raise RuntimeError(f"Missing or ambiguous identity in {field}")
            ids.add(item["id"])
            items.append(item)
    if any(type(page.get("total_count")) is not int or page["total_count"] != len(items) for page in pages):
        raise RuntimeError(f"Incomplete or changing runner group listing for {field}")
    return items


def preflight_openbsd_runner(role: str, builder_sha: str) -> None:
    """@brief Check the reviewed Builder pin, group isolation and current capacity before dispatch."""
    builder = "emulebb/emulebb-build"
    workflow = f"{builder}/.github/workflows/rust-openbsd-install.yml@{builder_sha}"
    name = {"release": OPENBSD_RELEASE_GROUP, "rehearsal": OPENBSD_REHEARSAL_GROUP}[role]
    root = "orgs/emulebb/actions/runner-groups"
    groups = runner_group_items(root, "runner_groups")
    matches = [group for group in groups if group.get("name") == name]
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one runner group named {name}")
    group = matches[0]
    if (group.get("visibility") != "selected" or group.get("allows_public_repositories") is not True
            or group.get("inherited") is not False or group.get("default") is not False):
        raise RuntimeError(f"{name} must be a dedicated selected-repository group allowing public repositories")
    if group.get("restricted_to_workflows") is not True or group.get("selected_workflows") != [workflow]:
        raise RuntimeError(f"{name} must allow only {workflow}")
    endpoint = f"{root}/{group['id']}"
    repos = runner_group_items(f"{endpoint}/repositories", "repositories")
    if not repos:
        raise RuntimeError(
            f"{name} has no selected repository. Check {RUST_REPO} membership after a workflow pin update."
        )
    if len(repos) != 1 or repos[0].get("full_name") != RUST_REPO:
        raise RuntimeError(f"{name} must allow only {RUST_REPO}")

    # WHY: A reviewed role-specific pin may precede main. Verify ancestry without replacing the pin.
    comparison = read_api(f"repos/{builder}/compare/{builder_sha}...main?per_page=1")
    if (not isinstance(comparison, dict) or comparison.get("status") not in ("ahead", "identical")
            or not isinstance(comparison.get("merge_base_commit"), dict)
            or comparison["merge_base_commit"].get("sha") != builder_sha):
        raise RuntimeError(f"Cannot verify {builder_sha} is merged into {builder} main")
    runners = runner_group_items(f"{endpoint}/runners", "runners")
    ready = []
    for runner in runners:
        labels = runner.get("labels")
        if not isinstance(labels, list) or any(
                not isinstance(label, dict) or not isinstance(label.get("name"), str) for label in labels):
            raise RuntimeError(f"Invalid runner labels in {name}")
        if (runner.get("status") == "online" and runner.get("busy") is False
                and {"self-hosted", "linux", "x64"} <= {label["name"].lower() for label in labels}):
            ready.append(str(runner["id"]))
    if not ready:
        raise RuntimeError(f"{name} has no online idle self-hosted Linux x64 runner ({len(runners)} registered)")
    print(f"{name} ready for {RUST_REPO} at {workflow} runner IDs={','.join(ready)}")


def verify_openbsd_runner(repo: str, run_id: int, run: dict[str, Any], jobs: list[dict[str, Any]],
                          history: list[dict[str, Any]], runner_id: int, *, rehearsal: bool) -> None:
    """Bind a successful Rust Release job to the selected dedicated OpenBSD worker."""
    branch = run.get("head_branch") or ""
    valid_ref = branch == "main"
    if rehearsal:
        valid_ref = (re.fullmatch(r"(?:chore|fix|feature)/[A-Za-z0-9][A-Za-z0-9._-]*", branch) is not None
                     and ".." not in branch and not branch.endswith((".", ".lock")))
    if (repo != RUST_REPO or run.get("id") != run_id or not valid_ref
            or any((run.get(key) or {}).get("full_name") != repo for key in ("repository", "head_repository"))
            or run.get("path") != ".github/workflows/release.yml" or run.get("event") != "workflow_dispatch"
            or run.get("status") != "completed" or run.get("conclusion") != "success"
            or not re.fullmatch(r"[0-9a-f]{40}", run.get("head_sha") or "")):
        raise RuntimeError("Expected the selected successful Rust Release dispatch on the required branch")
    verify_openbsd_assignment(run, jobs, history, runner_id, rehearsal=rehearsal)


def verify_openbsd_assignment(run: dict[str, Any], jobs: list[dict[str, Any]], history: list[dict[str, Any]],
                              runner_id: int, *, rehearsal: bool) -> None:
    """@brief Check the dedicated worker after the caller verifies the Release dispatch."""
    run_id = run["id"]
    matches = [job for job in jobs if job["name"] == OPENBSD_ARM64_JOB]
    if len(matches) != 1:
        raise RuntimeError("Expected exactly one OpenBSD ARM64 package job")
    job = matches[0]
    if (job.get("run_id") != run_id or job.get("head_sha") != run["head_sha"]
            or not 0 < job["run_attempt"] <= run["run_attempt"]
            or job.get("status") != "completed" or job.get("conclusion") != "success"):
        raise RuntimeError("Expected a successful OpenBSD ARM64 package job for this run and source")
    execution = original_execution(job, history)
    group = OPENBSD_REHEARSAL_GROUP if rehearsal else OPENBSD_RELEASE_GROUP
    if (not execution or not execution.get("started_at") or not execution.get("completed_at")
            or type(execution.get("runner_id")) is not int or execution["runner_id"] != runner_id
            or execution.get("runner_group_name") != group):
        raise RuntimeError(f"Cannot confirm OpenBSD ARM64 execution on runner {runner_id} in {group}")
    print(f"Verified OpenBSD ARM64 job {execution['id']} on runner {runner_id} in {group}")


def rehearsal_artifact_matches(asset: dict[str, Any], run: dict[str, Any]) -> bool:
    """Bind an archive to the rehearsal, including producers reused after a retry."""
    workflow = asset.get("workflow_run")
    digest = asset.get("digest")
    return (isinstance(workflow, dict) and workflow.get("id") == run["id"]
            and workflow.get("head_sha") == run["head_sha"]
            and type(asset.get("id")) is int and asset["id"] > 0
            and type(asset.get("size_in_bytes")) is int and asset["size_in_bytes"] > 0
            and isinstance(digest, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is not None)


def verify_pr_candidate(repo: str, number: int, run: dict[str, Any], jobs: list[dict[str, Any]]) -> None:
    """Require an unpublished full Stable rehearsal for the open PR's exact head."""
    pr = read_api(f"repos/{repo}/pulls/{number}")
    head, base = pr["head"], pr["base"]
    if (pr["state"] != "open" or pr["draft"] or base["ref"] != "main"
            or base["repo"]["full_name"] != repo or head["repo"]["full_name"] != repo
            or (run.get("head_repository") or {}).get("full_name") != repo
            or run.get("head_branch") != head["ref"] or run.get("head_sha") != head["sha"]
            or run.get("path") != ".github/workflows/release.yml" or run.get("event") != "workflow_dispatch"
            or run.get("status") != "completed" or run.get("conclusion") != "success"):
        raise RuntimeError("Expected a successful Release dispatch for the open PR's exact same-repository head")
    comparison = read_api(f"repos/{repo}/compare/{base['sha']}...{head['sha']}?per_page=1")
    if comparison["merge_base_commit"]["sha"] != base["sha"]:
        raise RuntimeError("PR candidate head must contain the current base")
    # WHY: Nested workflows can share a leaf name. A later row must never mask a
    # publication or a failed check. Only the required leaves need to be unique.
    by_name: dict[str, list[dict[str, Any]]] = {}
    for job in jobs:
        by_name.setdefault(job["name"].rsplit(" / ", 1)[-1], []).append(job)

    def confirmed(name: str, conclusion: str) -> bool:
        matches = by_name.get(name, [])
        if len(matches) != 1:
            return False
        job = matches[0]
        return (job["run_id"] == run["id"] and job.get("head_sha") == run["head_sha"]
                and 0 < job["run_attempt"] <= run["run_attempt"]
                and job.get("status") == "completed" and job.get("conclusion") == conclusion)

    if any(not confirmed(name, "skipped") for name in NIGHTLY_PUBLICATION_JOBS):
        raise RuntimeError("Stable rehearsal requires publication explicitly skipped")
    if not confirmed("Verify the exact release ZIP in native Windows 10 x86", "skipped"):
        raise RuntimeError("PR candidate must leave the dedicated Windows 10 x86 runner to main")
    missing_jobs = sorted(name for name in STABLE_REHEARSAL_JOBS if not confirmed(name, "success"))
    if missing_jobs:
        raise RuntimeError(f"Stable rehearsal requires successful jobs: {', '.join(missing_jobs)}")
    verify_rehearsal_artifacts(repo, run, STABLE_REHEARSAL_ARTIFACTS)
    print(f"Verified unpublished Stable rehearsal for PR #{number} at {head['sha']} {run['html_url']}")


def verify_rehearsal_artifacts(repo: str, run: dict[str, Any], required: set[str]) -> None:
    """@brief Require one retained archive for each selected Stable proof."""
    artifacts = read_api(f"repos/{repo}/actions/runs/{run['id']}/artifacts?per_page=100", paginate=True)
    for name in sorted(required):
        matches = [asset for page in artifacts for asset in page["artifacts"]
                   if asset.get("name") == name and asset.get("expired") is False]
        if len(matches) != 1 or not rehearsal_artifact_matches(matches[0], run):
            raise RuntimeError(f"Stable rehearsal requires one retained digested artifact: {name}")


def staged_main_ready(args: argparse.Namespace, run: dict[str, Any], jobs: list[dict[str, Any]],
                      history: list[dict[str, Any]]) -> bool:
    """@brief Observe the sealed candidate only during its live pre-publication wait."""
    pending = {"queued", "waiting", "pending", "requested"}
    if (not is_rust_stable(run) or run["id"] != args.run or run.get("event") != "workflow_dispatch"
            or (run.get("head_repository") or {}).get("full_name") != RUST_REPO
            or run.get("head_branch") != "main" or run.get("head_sha") != args.staged_main
            or run["status"] not in pending | {"in_progress"} or run.get("conclusion") is not None):
        raise RuntimeError("Expected an open Rust Release dispatch on the selected main commit")

    # WHY: A failed-only rerun can hide publication from the current inventory.
    if any(row["name"].rsplit(" / ", 1)[-1] in STAGED_PUBLICATION_JOBS for row in history):
        raise RuntimeError("Publication already started on an earlier attempt")
    if len({job["id"] for job in jobs}) != len(jobs):
        raise RuntimeError("Ambiguous Stable job inventory")
    relevant = STAGED_MAIN_JOBS | STAGED_PUBLICATION_JOBS | {STABLE_HOLD_JOB}
    selected = {}
    for job in jobs:
        name = job["name"].rsplit(" / ", 1)[-1]
        status, conclusion = job.get("status"), job.get("conclusion")
        if (job["id"] < 1 or job["run_id"] != run["id"] or job.get("head_sha") != args.staged_main
                or not 0 < job["run_attempt"] <= run["run_attempt"]
                or not ((status == "completed" and conclusion in {"success", "skipped"})
                        or (status in pending | {"in_progress"} and conclusion is None))):
            raise RuntimeError(f"Failed or unverified Stable job: {job['name']}")
        if name not in relevant:
            continue
        if name in selected:
            raise RuntimeError(f"Ambiguous Stable job: {name}")
        selected[name] = job
        if name in STAGED_PUBLICATION_JOBS and conclusion != "skipped" and (
                status not in pending or job.get("started_at")):
            raise RuntimeError(f"Publication already started: {name}")

    hold = selected.get(STABLE_HOLD_JOB)
    if not hold or hold["status"] in pending:
        return False
    if (hold["name"] != STABLE_HOLD_JOB or hold["run_attempt"] != run["run_attempt"]
            or hold["status"] != "in_progress" or run["status"] != "in_progress"):
        raise RuntimeError("Expected the active Stable tag hold in the current attempt")
    steps = hold.get("steps") or []
    waits = [step for step in steps if step.get("name") == STABLE_WAIT_STEP]
    if job_state(hold)[1] or len(waits) > 1 or any(step.get("conclusion") is not None for step in waits):
        raise RuntimeError("Ambiguous or finished Stable tag wait")
    if not waits or waits[0].get("status") in pending:
        return False
    if [step for step in steps if step.get("status") == "in_progress"] != waits:
        raise RuntimeError("Expected only the bound Stable tag wait to be active")
    if any(job["status"] != "completed" and job is not hold
           and job["name"].rsplit(" / ", 1)[-1] not in STAGED_PUBLICATION_JOBS for job in jobs):
        return False
    for name in sorted(STAGED_MAIN_JOBS):
        job = selected.get(name)
        if not job or job.get("conclusion") != "success" or not original_execution(job, history):
            raise RuntimeError(f"Missing or unverified Stable qualification: {name}")
    if args.openbsd_arm64_runner_id is not None:
        verify_openbsd_assignment(run, jobs, history, args.openbsd_arm64_runner_id, rehearsal=False)
    verify_rehearsal_artifacts(RUST_REPO, run, STABLE_REHEARSAL_ARTIFACTS | {"emulebb-rust-windows-x86-guest-proof"})
    verify_branch_head(RUST_REPO, "main", args.staged_main, "tag request")
    print(f"Verified sealed Stable candidate at {args.staged_main} awaiting the approved tag in run {run['id']}")
    return True


def read_dispatch_inputs(inputs: list[str], required: set[str]) -> dict[str, str]:
    """Parse exactly one value for each allowed workflow input."""
    pairs = dict(item.split("=", 1) for item in inputs)
    if set(pairs) != required or len(pairs) != len(inputs) or not all(pairs.values()):
        raise RuntimeError(f"Supply each workflow input exactly once: {', '.join(sorted(required))}")
    return pairs


def dispatch_diagnostic(repo: str, request_id: str, inputs: list[str]) -> None:
    """Send each correlated ARM64 diagnostic dispatch at most once locally."""
    if repo != RUST_REPO or not re.fullmatch(r"[a-f0-9]{32}", request_id):
        raise RuntimeError("Select emulebb/emulebb-rust and a 32-character lowercase hexadecimal request ID")
    required = {"run_id", "attempt", "source_sha", "artifact_name", "artifact_sha256", "harness_sha"}
    pairs = read_dispatch_inputs(inputs, required)
    endpoint = f"repos/{repo}/actions/workflows/arm64-package-replay.yml"
    title = f"ARM64 package replay {request_id}"
    receipt = resolve_snapshot(Path("reports/actions-dispatch") / f"{request_id}.json")

    def find_run() -> dict[str, Any] | None:
        runs = read_api(f"{endpoint}/runs?event=workflow_dispatch&branch=main&per_page=100")
        matches = [run for run in runs["workflow_runs"] if run["display_title"] == title]
        if len(matches) > 1:
            raise RuntimeError("More than one Actions run has the diagnostic request ID")
        return matches[0] if matches else None

    found = find_run()
    if found:
        print(found["html_url"])
        return
    receipt.parent.mkdir(parents=True, exist_ok=True)
    try:
        with receipt.open("x", encoding="utf-8") as stream:
            json.dump({"workflow": endpoint, "requestId": request_id, "inputs": pairs}, stream)
    except FileExistsError as exc:
        raise RuntimeError("Dispatch was already attempted. Observe Actions for this request ID") from exc
    arguments = ["api", "--method", "POST", f"{endpoint}/dispatches", "-f", "ref=main"]
    for name, value in {**pairs, "request_id": request_id}.items():
        arguments.extend(["-f", f"inputs[{name}]={value}"])
    try:
        run_gh(arguments, json_output=False)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        found = find_run()
        if not found:
            raise RuntimeError("Dispatch acceptance is unresolved. Observe Actions using the same request ID") from exc
    print(found["html_url"] if found else f"Dispatched {title}")


def dispatch_rust_validation(repo: str, args: argparse.Namespace, destination: Path | None) -> None:
    """Submit one allowlisted run and verify its identity without waiting for jobs."""
    if repo != RUST_REPO:
        raise RuntimeError(f"Select {RUST_REPO} for Rust validation dispatch")
    ref, sha = args.ref, args.source_sha
    if not ref or not re.fullmatch(r"[a-f0-9]{40}", sha or ""):
        raise RuntimeError("Supply --ref with a pushed branch name and --source-sha with its full lowercase SHA")

    workflow = RUST_CI_WORKFLOW
    if args.dispatch_platforms is not None:
        workflow = RUST_PLATFORMS_WORKFLOW
        inputs = {"lane": args.dispatch_platforms}
    elif args.dispatch_ci is not None:
        inputs = {"lane": args.dispatch_ci}
    elif args.dispatch_soak is not None:
        inputs = {"lane": "persistence-qualification", "library_files": args.dispatch_soak}
    else:
        producer_sha = sha if args.producer_source_sha is None else args.producer_source_sha
        if not re.fullmatch(r"[a-f0-9]{40}", producer_sha):
            raise RuntimeError("--producer-source-sha requires a full lowercase SHA")
        inputs = read_dispatch_inputs(args.input, REST_REPLAY_INPUTS)
        for name in ("producer_run_id", "producer_attempt", "producer_artifact_id"):
            if not re.fullmatch(r"[1-9][0-9]*", inputs[name]):
                raise RuntimeError(f"{name} must be a positive integer")
        if not re.fullmatch(r"(?:sha256:)?[a-f0-9]{64}", inputs["producer_artifact_sha256"]):
            raise RuntimeError("producer_artifact_sha256 must be a SHA-256 digest")
        inputs.update(lane="rest-replay", scope=args.dispatch_rest_replay, source_sha=producer_sha)
    inputs["expected_source_sha"] = sha

    verify_branch_head(repo, ref, sha, "dispatch")

    request_id = uuid4().hex
    receipt = destination or resolve_snapshot(Path("reports/actions-dispatch") / f"{request_id}.json")
    assert receipt is not None
    receipt.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "repository": repo, "requestId": request_id, "workflow": workflow, "ref": ref,
        "sourceSha": sha, "inputs": inputs, "status": "attempted",
        "requestedAt": datetime.now(timezone.utc).isoformat(),
    }
    try:
        with receipt.open("x", encoding="utf-8") as stream:
            json.dump(payload, stream)
    except FileExistsError as exc:
        raise RuntimeError(f"Dispatch receipt already exists at {receipt}; no dispatch was sent") from exc

    endpoint = f"repos/{repo}/actions/workflows/{workflow}/dispatches"
    arguments = ["api", "--method", "POST", endpoint, "-H", "X-GitHub-Api-Version: 2026-03-10", "-f", f"ref={ref}"]
    for name, value in inputs.items():
        arguments.extend(["-f", f"inputs[{name}]={value}"])
    try:
        response = run_gh(arguments)
        run_id = response.get("workflow_run_id") if isinstance(response, dict) else None
        if type(run_id) is not int or run_id < 1:
            raise RuntimeError("GitHub did not return a valid run ID")
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        payload.update(status="acceptance-unresolved")
        write_snapshot(receipt, payload)
        raise RuntimeError(
            f"Dispatch acceptance is unresolved; check Actions before repeating. Receipt: {receipt}. {exc}"
        ) from exc

    url = f"https://github.com/{repo}/actions/runs/{run_id}"
    payload.update(runId=run_id, url=url, status="submitted")
    write_snapshot(receipt, payload)
    try:
        run = read_dispatched_run(repo, run_id)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Dispatched {url}; run identity is unverified. Receipt: {receipt}. {exc}") from exc
    payload.update(observedSourceSha=run.get("head_sha"), observedRef=run.get("head_branch"),
                   observedWorkflowPath=run.get("path"),
                   observedAt=datetime.now(timezone.utc).isoformat())
    if (run.get("id") != run_id or run.get("head_sha") != sha or run.get("head_branch") != ref
            or run.get("event") != "workflow_dispatch" or run.get("path") != f".github/workflows/{workflow}"
            or (run.get("head_repository") or {}).get("full_name") != repo):
        payload.update(status="identity-mismatch")
        write_snapshot(receipt, payload)
        raise RuntimeError(f"Dispatched run identity did not match the request: {url}. Receipt: {receipt}")
    payload.update(status="verified")
    write_snapshot(receipt, payload)
    print(f"Dispatched {workflow} lane {inputs['lane']} at {sha} {url}\nReceipt: {receipt}", flush=True)


def check_bucket(check: dict[str, Any]) -> str:
    """Classify one pull request check."""

    state = str(check.get("state") or "").upper()
    if state in CHECK_FAILURE_STATES:
        return "failed"
    if state in {"SUCCESS", "SKIPPED", "NEUTRAL"}:
        return "passed"
    return "pending"


def run_bucket(run: dict[str, Any], *, require_success: bool = False) -> str:
    """Classify one workflow run."""

    status = str(run.get("status") or "").lower()
    conclusion = str(run.get("conclusion") or "").lower()
    if status != "completed":
        return "pending"
    if conclusion in RUN_FAILURE_CONCLUSIONS or (require_success and conclusion != "success"):
        return "failed"
    return "passed"


def format_counts(label: str, buckets: list[str]) -> str:
    """Format deterministic compact bucket counts."""

    if not buckets:
        return f"{label}[none]"
    counts = Counter(buckets)
    values = [f"{name}={counts[name]}" for name in ("failed", "pending", "passed") if counts[name]]
    return f"{label}[{','.join(values)}]"


def resolve_commit(repo: str, commit: str) -> str:
    """Resolve one commit-ish to its full repository SHA."""

    result = read_api(f"repos/{repo}/commits/{quote(commit, safe='/')}")
    value = result.get("sha") if isinstance(result, dict) else None
    if not value:
        raise RuntimeError(f"unable to resolve commit {commit} in {repo}")
    return value


def snapshot_pr(
    repo: str, pr_number: int
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Read one consistent-enough Actions snapshot for the current PR head."""

    pr = read_pr(repo, pr_number)
    head_sha = str(pr.get("headRefOid") or "")
    if not head_sha:
        raise RuntimeError(f"pull request #{pr_number} has no head SHA")
    checks = read_checks(repo, pr_number)
    if not checks and pr.get("state") != "OPEN":
        raise RuntimeError(f"pull request #{pr_number} has no checks and is not open")
    return pr, checks, read_head_runs(repo, head_sha)


def snapshot_signature(
    head_sha: str, checks: list[dict[str, Any]], runs: list[dict[str, Any]]
) -> tuple[Any, ...]:
    """Return a stable signature used to suppress unchanged polling output."""

    check_values = tuple(
        sorted((str(item.get("name") or ""), str(item.get("state") or ""), str(item.get("link") or ""))
               for item in checks)
    )
    run_values = tuple(
        sorted(
            (
                str(item.get("id") or ""),
                str(item.get("name") or item.get("path") or ""),
                str(item.get("status") or ""),
                str(item.get("conclusion") or ""),
            )
            for item in runs
        )
    )
    return head_sha, check_values, run_values


def print_summary(checks: list[dict[str, Any]], runs: list[dict[str, Any]], *, require_success: bool = False) -> None:
    """Print one compact state line."""

    check_buckets = [check_bucket(item) for item in checks]
    run_buckets = [run_bucket(item, require_success=require_success) for item in runs]
    print(f"{format_counts('checks', check_buckets)} {format_counts('head-runs', run_buckets)}", flush=True)


CHECK_CANCELLATION_LIMIT = 3


def report_check_cancellations(repo: str, head_sha: str, checks: list[dict[str, Any]], seen: set[int]) -> None:
    """Report confirmed cancellation causes once per job, within a monitor-wide lookup budget."""
    for check in checks:
        if len(seen) >= CHECK_CANCELLATION_LIMIT:
            break
        if str(check.get("state")).upper() != "CANCELLED":
            continue
        # WHY: external checks supply arbitrary links. Extract only a local Actions job ID.
        match = re.fullmatch(
            r"https://github\.com/([a-z0-9-]+/[a-z0-9_.-]+)/actions/runs/([1-9][0-9]{0,19})"
            r"/job/([1-9][0-9]{0,19})(?:\?check_suite_focus=true)?",
            str(check.get("link")), re.ASCII | re.IGNORECASE,
        )
        if not match or match[1].lower() != repo.lower():
            continue
        run_id, job_id = int(match[2]), int(match[3])
        if job_id in seen:
            continue
        seen.add(job_id)
        try:
            job = read_api(f"repos/{repo}/actions/jobs/{job_id}")
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            continue
        # WHY: an absent runner or steps field in the rollup cannot prove the job never started.
        if (not isinstance(job, dict) or type(job.get("id")) is not int or job["id"] != job_id
                or type(job.get("run_id")) is not int or job["run_id"] != run_id
                or not head_sha or job.get("head_sha") != head_sha
                or job.get("status") != "completed" or job.get("conclusion") != "cancelled"
                or type(job.get("runner_id")) is not int or job["runner_id"] != 0 or job.get("steps") != []):
            continue
        job = observe_cancellation(repo, job, {})
        if job.get("hosted_runner_assignment_failure") is True:
            name = check.get("name") or "unknown"
            print(f"cancelled check: {name} job={job_id} cause={failure_kind(job)}", flush=True)


def failure_lines(checks: list[dict[str, Any]], runs: list[dict[str, Any]], *, require_success: bool = False) -> list[str]:
    """Return failed names and links in observation order."""

    lines = []
    for check in checks:
        if check_bucket(check) == "failed":
            lines.append(f"failed check: {check.get('name') or 'unknown'} {check.get('link') or ''}".rstrip())
    for run in runs:
        if run_bucket(run, require_success=require_success) == "failed":
            name = run.get("name") or run.get("path") or "unknown"
            lines.append(f"failed run: {name} {run.get('html_url') or ''}".rstrip())
    return lines


def parse_args() -> argparse.Namespace:
    """Parse command-line options."""

    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--pr", type=int, help="Pull request number to monitor.")
    target.add_argument("--commit", help="Exact commit or commit-ish to monitor.")
    parser.add_argument("--push-branch", help="Exact branch for an explicit --commit push workflow scope.")
    parser.add_argument("--push-workflow", action="append", default=[], metavar="FILE",
                        help="Require this workflow filename in --commit push scope. Repeat for every expected workflow.")
    target.add_argument("--run", type=int, help="Exact workflow run ID to monitor.")
    parser.add_argument("--native-cache-report", action="store_true",
                        help="Report native job timings and cache evidence once for a completed Rust CI --run.")
    target.add_argument("--compare-native-caches", type=Path, nargs=2, metavar=("EARLIER", "LATER"),
                        help="Compare two saved Rust cache reports offline. Deltas are later minus earlier.")
    target.add_argument("--preflight-openbsd-arm64", choices=("release", "rehearsal"),
                        help="Check the Rust runner group and idle capacity once without dispatching.")
    parser.add_argument("--builder-sha", help="Reviewed merged Builder workflow SHA for --preflight-openbsd-arm64.")
    target.add_argument("--dispatch-arm64", metavar="REQUEST_ID", help="Dispatch one correlated ARM64 diagnostic.")
    target.add_argument("--dispatch-ci", choices=RUST_CI_LANES, help="Dispatch a Rust CI lane without waiting.")
    target.add_argument("--dispatch-platforms", choices=RUST_PLATFORM_LANES,
                        help="Dispatch a Rust optional platform lane without waiting.")
    target.add_argument("--dispatch-rest-replay", choices=REST_REPLAY_SCOPES,
                        help="Dispatch Rust REST replay using a retained producer artifact.")
    target.add_argument("--dispatch-soak", choices=PERSISTENCE_SOAK_SIZES, nargs="?", const="50000",
                        help="Dispatch the hosted Rust persistence comparison for this library size.")
    parser.add_argument("--ref", help="Branch for Rust validation dispatch or a pinned PR, push or Rust CI job retry.")
    parser.add_argument("--source-sha", help="Full SHA expected at --ref for validation dispatch or a targeted retry.")
    parser.add_argument("--producer-source-sha", help="REST replay daemon SHA. Defaults to --source-sha.")
    parser.add_argument("--input", action="append", default=[], metavar="NAME=VALUE", help="Diagnostic or replay workflow input.")
    parser.add_argument("--repo", help="OWNER/REPO. Defaults to emulebb/emulebb-rust for Rust dispatch, otherwise the current checkout.")
    parser.add_argument("--once", action="store_true", help="Print one snapshot without waiting.")
    parser.add_argument("--fail-fast", action="store_true",
                        help="Exit on a failed PR check, commit workflow or actionable job in the selected run.")
    parser.add_argument("--snapshot", type=Path, help="Save status or a dispatch receipt under the inherited output root.")
    parser.add_argument("--retry-job", type=int, metavar="JOB_ID", help="Explicitly retry a failed job and its dependents.")
    parser.add_argument("--with-port-package", action="store_true",
                        help="Retry the package and dependents for a failed Windows x86 or GNU port guest or verifier.")
    parser.add_argument("--job-log", type=int, metavar="JOB_ID", help="Read a bounded log tail for one failed terminal job.")
    parser.add_argument("--attempt", type=int, help="Exact attempt for --retry-job or --job-log.")
    parser.add_argument("--publication-tag", help="Require actual Nightly publication of this exact tag in --run mode.")
    parser.add_argument("--staged-main", metavar="SHA",
                        help="Stop at the sealed Stable tag wait on this exact Rust main commit in --run mode.")
    parser.add_argument("--candidate-pr", type=int, metavar="NUMBER",
                        help="Require an unpublished full Stable rehearsal for the current PR head in --run mode.")
    parser.add_argument("--openbsd-arm64-runner-id", type=int, metavar="ID",
                        help="Require the dedicated OpenBSD ARM64 worker on main or with --candidate-pr.")
    parser.add_argument("--interval-seconds", type=float, default=20.0)
    parser.add_argument("--settle-seconds", type=float, default=30.0)
    deadline = parser.add_mutually_exclusive_group()
    deadline.add_argument("--timeout-seconds", type=float,
                          help="Limit this observation only. The default is to wait for a terminal result.")
    deadline.add_argument("--until-terminal", action="store_true",
                          help="Observe PR, commit or run status until completion (the default).")
    return parser.parse_args()


def is_rust_validation_dispatch(args: argparse.Namespace) -> bool:
    """Identify one of the Rust validation dispatch modes."""
    return any(mode is not None for mode in (
        args.dispatch_ci, args.dispatch_platforms, args.dispatch_rest_replay, args.dispatch_soak,
    ))


def validate_timing(args: argparse.Namespace) -> None:
    """Reject invalid poll intervals, timing conflicts and mutation-mode options."""

    if args.staged_main is not None and (
            not re.fullmatch(r"[0-9a-f]{40}", args.staged_main) or args.repo != RUST_REPO
            or not args.run or args.run < 1 or args.candidate_pr is not None or args.publication_tag is not None
            or args.retry_job is not None or args.job_log is not None or args.native_cache_report):
        raise RuntimeError(f"--staged-main requires a full SHA and read-only --repo {RUST_REPO} --run monitoring")
    if args.native_cache_report and (
            not args.run or args.run < 1 or args.repo not in (None, RUST_REPO) or args.retry_job is not None
            or args.job_log is not None or args.once or args.fail_fast or args.until_terminal
            or args.timeout_seconds is not None or args.interval_seconds != 20 or args.settle_seconds != 30
            or args.publication_tag is not None or args.candidate_pr is not None or args.openbsd_arm64_runner_id is not None):
        raise RuntimeError("--native-cache-report requires a Rust --run without monitoring or retry options")
    if args.compare_native_caches and (
            args.repo is not None or args.once or args.fail_fast or args.until_terminal or args.timeout_seconds is not None
            or args.interval_seconds != 20 or args.settle_seconds != 30):
        raise RuntimeError("--compare-native-caches accepts only two report paths and an optional --snapshot")
    if args.preflight_openbsd_arm64:
        if not re.fullmatch(r"[a-f0-9]{40}", args.builder_sha or ""):
            raise RuntimeError("--preflight-openbsd-arm64 requires a full --builder-sha")
        if args.repo not in (None, RUST_REPO):
            raise RuntimeError(f"--preflight-openbsd-arm64 requires {RUST_REPO}")
        if (args.once or args.snapshot or args.until_terminal or args.fail_fast or args.timeout_seconds is not None
                or args.interval_seconds != 20 or args.settle_seconds != 30):
            raise RuntimeError("--preflight-openbsd-arm64 does not accept monitoring options")
    elif args.builder_sha is not None:
        raise RuntimeError("--builder-sha requires --preflight-openbsd-arm64")
    if args.push_branch is not None or args.push_workflow:
        if not args.commit or not args.push_branch or not args.push_workflow:
            raise RuntimeError("Push workflow scope requires --commit, --push-branch and --push-workflow")
        if (any(not re.fullmatch(r"[A-Za-z0-9_.-]+\.ya?ml", name) for name in args.push_workflow)
                or len(set(args.push_workflow)) != len(args.push_workflow)):
            raise RuntimeError("Provide distinct push workflow filenames ending in .yml or .yaml")
    if not math.isfinite(args.interval_seconds) or args.interval_seconds < 5:
        raise RuntimeError("--interval-seconds must be finite and at least 5")
    if not math.isfinite(args.settle_seconds) or args.settle_seconds < 0:
        raise RuntimeError("--settle-seconds must be finite and nonnegative")
    if args.timeout_seconds is not None and (not math.isfinite(args.timeout_seconds) or args.timeout_seconds <= 0):
        raise RuntimeError("--timeout-seconds must be finite and positive")
    if args.job_log is not None:
        if (not args.run or args.run < 1 or not args.attempt or args.attempt < 1 or args.job_log < 1
                or args.retry_job is not None or args.once or args.snapshot or args.fail_fast
                or args.until_terminal or args.timeout_seconds is not None or args.publication_tag
                or args.candidate_pr is not None or args.openbsd_arm64_runner_id is not None or args.with_port_package):
            raise RuntimeError("--job-log requires --run and a positive --attempt in place of monitoring or retry options")
    mutation = args.retry_job is not None or args.dispatch_arm64 is not None or is_rust_validation_dispatch(args)
    if args.until_terminal and (args.once or mutation):
        raise RuntimeError("--until-terminal requires PR, commit or run monitoring without --once")
    if args.fail_fast and mutation:
        raise RuntimeError("--fail-fast requires PR, commit or run monitoring")
    if args.retry_job is not None:
        if (not args.run or args.run < 1 or not args.attempt or args.attempt < 1
                or args.retry_job < 1 or args.once or args.snapshot):
            raise RuntimeError("--retry-job requires --run and a positive --attempt in place of monitoring options")
    elif args.attempt is not None and args.job_log is None:
        raise RuntimeError("--attempt requires --retry-job or --job-log")
    if args.with_port_package and args.retry_job is None:
        raise RuntimeError("--with-port-package requires --retry-job")
    if args.publication_tag and (args.run is None or args.retry_job is not None):
        raise RuntimeError("--publication-tag requires --run monitoring")
    if args.candidate_pr is not None and (args.candidate_pr < 1 or args.run is None
                                          or args.retry_job is not None or args.publication_tag):
        raise RuntimeError("--candidate-pr requires --run monitoring and a positive PR number")
    if args.openbsd_arm64_runner_id is not None and (args.openbsd_arm64_runner_id < 1 or not args.run or args.run < 1
                                                    or args.retry_job is not None or args.publication_tag):
        raise RuntimeError("--openbsd-arm64-runner-id requires --run monitoring and a positive runner ID")
    if args.dispatch_arm64 is not None:
        if args.once or args.snapshot:
            raise RuntimeError("Diagnostic dispatch does not accept monitoring options")
    elif args.dispatch_rest_replay is None and args.input:
        raise RuntimeError("--input requires --dispatch-arm64 or --dispatch-rest-replay")
    rust_dispatch = is_rust_validation_dispatch(args)
    if rust_dispatch and args.once:
        raise RuntimeError("Rust validation dispatch does not accept --once")
    if not rust_dispatch and (args.ref is not None or args.source_sha is not None):
        if args.retry_job is None or not args.ref or not re.fullmatch(r"[a-f0-9]{40}", args.source_sha or ""):
            raise RuntimeError("Supply --ref and a full --source-sha together for Rust validation dispatch or --retry-job")
    if args.producer_source_sha is not None and args.dispatch_rest_replay is None:
        raise RuntimeError("--producer-source-sha requires --dispatch-rest-replay")


def resolve_snapshot(destination: Path | None) -> Path | None:
    """Keep persisted snapshots within the operator's inherited output root."""
    if destination is None:
        return None
    value = os.environ.get("EMULEBB_WORKSPACE_OUTPUT_ROOT")
    if not value or not Path(value).is_absolute() or not Path(value).is_dir():
        raise RuntimeError("--snapshot requires an existing absolute EMULEBB_WORKSPACE_OUTPUT_ROOT")
    root = Path(value).resolve()
    path = (root / destination).resolve()
    if path == root or not path.is_relative_to(root):
        raise RuntimeError("--snapshot must name a file below EMULEBB_WORKSPACE_OUTPUT_ROOT")
    return path


def main() -> int:
    """Keep dispatch and rerun requests outside the read-only monitoring loop."""

    args = parse_args()
    try:
        validate_timing(args)
        if args.preflight_openbsd_arm64:
            preflight_openbsd_runner(args.preflight_openbsd_arm64, args.builder_sha)
            return 0
        destination = resolve_snapshot(args.snapshot)
        if args.compare_native_caches:
            paths = [resolve_snapshot(p) for p in args.compare_native_caches]
            if destination in paths:
                raise ValueError("The comparison snapshot cannot replace an input report")
            payload = compare_native_cache_reports(*(json.loads(p.read_text(encoding="utf-8")) for p in paths))
            if destination:
                write_snapshot(destination, payload)
            print(json.dumps(payload))
            return 0
        if args.native_cache_report:
            native_cache_report(args.run, destination)
            return 0
        if is_rust_validation_dispatch(args):
            dispatch_rust_validation(args.repo or RUST_REPO, args, destination)
            return 0
        repo = resolve_repo(args.repo)
        if args.dispatch_arm64 is not None:
            dispatch_diagnostic(repo, args.dispatch_arm64, args.input)
            return 0
        if args.job_log is not None:
            report_failed_job_log(repo, args.run, args.attempt, args.job_log)
            return 0
        if args.retry_job is not None:
            retry_job(repo, args.run, args.attempt, args.retry_job, with_port_package=args.with_port_package,
                      ref=args.ref, source_sha=args.source_sha)
            return 0
        return monitor_actions(repo, args, destination)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def monitor_actions(repo: str, args: argparse.Namespace, destination: Path | None) -> int:
    """Resume continuous observation from a fresh snapshot after a transient read failure."""
    commit_sha = None
    scoped_push = bool(args.push_workflow)
    deadline = None if args.timeout_seconds is None else time.monotonic() + args.timeout_seconds
    last_signature: tuple[Any, ...] | None = None
    seen_check_jobs: set[int] = set()
    saved_pr: dict[str, Any] | None = None
    last_failures: set[str] = set()
    last_attempt = None
    pending_inventory_attempt = None
    last_jobs: dict[int, tuple[str, tuple[str, ...], str | None]] = {}
    history: list[dict[str, Any]] = []
    job_causes: dict[int, str | None] = {}
    stable_since = time.monotonic()
    interrupted = False

    while True:
        try:
            if args.commit and commit_sha is None:
                commit_sha = resolve_commit(repo, args.commit)
            jobs = []
            missing = []
            if args.pr is not None:
                pr, checks, runs = snapshot_pr(repo, args.pr)
                head_sha = str(pr["headRefOid"])
            elif args.run is not None:
                pr = None
                run = read_run(repo, args.run)
                head_sha = str(run.get("head_sha") or "")
                checks = []
                runs = [run]
                try:
                    jobs = read_attempt_jobs(repo, run)
                except GhApiError as error:
                    # GitHub can expose a new attempt before its jobs endpoint exists.
                    # Refresh the entire run once, without replaying the rerun request.
                    attempt = run["run_attempt"]
                    if (error.http_status != 404 or args.once or deadline is not None or attempt <= 1
                            or attempt in (last_attempt, pending_inventory_attempt)
                            or run["status"] not in {"queued", "waiting", "pending", "requested", "in_progress"}):
                        raise
                    pending_inventory_attempt = attempt
                    interrupted = True
                    print(f"Waiting for run {args.run} attempt {attempt} jobs to become visible.",
                          file=sys.stderr, flush=True)
                    time.sleep(args.interval_seconds)
                    continue
            else:
                pr = None
                head_sha = str(commit_sha)
                checks = []
                if scoped_push:
                    runs, missing = read_push_workflows(repo, head_sha, args.push_branch, args.push_workflow)
                else:
                    runs = read_head_runs(repo, head_sha)
            signature = snapshot_signature(head_sha, checks, runs)
            if scoped_push:
                signature += (tuple(missing), tuple(run["run_attempt"] for run in runs))
            if args.run is not None:
                job_states = {job["id"]: job_transition(job) for job in jobs}
                signature += (run["run_attempt"], tuple(sorted(job_states.items())))
            now = time.monotonic()
            changed = signature != last_signature
            if args.run is not None and (changed or (destination is not None and run["status"] != "completed")):
                if run["run_attempt"] != last_attempt:
                    history = [observe_job_failure(repo, job, job_causes)
                               for job in previous_jobs(repo, run)]
                    last_jobs = {}
                # Unchanged job states reuse the cached job observations.
                reported_jobs = [inherit_runner_assignment(observe_job_failure(repo, job, job_causes), history)
                                 for job in jobs]
                attempt_failed = report_attempt(run, reported_jobs, last_jobs, history, destination, announce=changed)
                if changed and args.fail_fast and attempt_failed:
                    print("An actionable job failed in the current attempt.", file=sys.stderr)
                    return 1
                last_attempt, last_jobs = run["run_attempt"], job_states
            elif args.run is None:
                if changed:
                    print_summary(checks, runs, require_success=scoped_push)
                    if missing:
                        print(f"awaiting push workflows: {', '.join(missing)}", flush=True)
                # WHY: mergeability can change while checks settle. Refresh PR evidence without restarting that wait.
                if destination is not None and (changed or pr != saved_pr):
                    snapshot = {
                        "repository": repo, "sourceSha": head_sha, "pullRequest": pr,
                        "checks": checks, "runs": runs, "observedAt": datetime.now(timezone.utc).isoformat(),
                    }
                    if scoped_push:
                        snapshot["pushScope"] = {
                            "branch": args.push_branch, "workflows": args.push_workflow, "missing": missing,
                        }
                    write_snapshot(destination, snapshot)
                    saved_pr = pr
            if interrupted:
                # WHY: elapsed time offline cannot prove that a green result settled.
                stable_since = now
                interrupted = False
                print("GitHub Actions observation resumed.", file=sys.stderr, flush=True)
            if changed:
                last_signature = signature
                stable_since = now

            buckets = [check_bucket(item) for item in checks] + [
                run_bucket(item, require_success=scoped_push) for item in runs]
            failed = "failed" in buckets
            # A push-only workflow can finish before the PR checks are registered.
            pending = bool(missing) or "pending" in buckets or (pr is not None and not checks)
            observed = bool(checks or runs)

            if changed:
                failures = failure_lines(checks, runs, require_success=scoped_push) if failed else []
                for line in failures:
                    if line not in last_failures:
                        print(line, flush=True)
                last_failures = set(failures)
                if failed and checks:
                    report_check_cancellations(repo, head_sha, checks, seen_check_jobs)
            # Report failures immediately. A retry must wait for active siblings,
            # but a failed workflow can prevent a missing sibling from ever starting.
            if failed and (args.once or args.fail_fast or "pending" not in buckets):
                return 1
            if args.staged_main is not None and staged_main_ready(args, run, jobs, history):
                return 0
            if args.publication_tag and observed and not pending:
                return 0 if verify_nightly_publication(repo, run, jobs, args.publication_tag) else 4
            if (args.candidate_pr is not None or args.openbsd_arm64_runner_id is not None) and observed and not pending:
                if args.openbsd_arm64_runner_id is not None:
                    verify_openbsd_runner(repo, args.run, run, jobs, history, args.openbsd_arm64_runner_id,
                                          rehearsal=args.candidate_pr is not None)
                if args.candidate_pr is not None:
                    verify_pr_candidate(repo, args.candidate_pr, run, jobs)
                return 0
            if args.once:
                return 0 if observed and not pending else 8
            if observed and not pending and now - stable_since >= args.settle_seconds:
                if pr is not None:
                    detail = (
                        f"PR #{args.pr} head={head_sha[:8]} "
                        f"merge={pr.get('mergeStateStatus')}/{pr.get('mergeable')} {pr.get('url')}"
                    )
                elif args.run is not None:
                    detail = f"run {args.run} head={head_sha[:8]} {runs[0].get('html_url') or ''}".rstrip()
                else:
                    detail = f"commit {head_sha[:8]} https://github.com/{repo}/commit/{head_sha}"
                print(f"complete: {detail}", flush=True)
                return 0
            if deadline is not None and now >= deadline:
                if args.pr is not None:
                    target_name = f"PR #{args.pr}"
                elif args.run is not None:
                    target_name = f"run {args.run}"
                else:
                    target_name = f"commit {head_sha[:8]}"
                print(f"timeout: {target_name} did not reach a final Actions state", file=sys.stderr)
                return 3
        except (GhApiError, subprocess.TimeoutExpired) as error:
            if args.once or deadline is not None:
                raise
            if isinstance(error, GhApiError) and not error.transient_transport and error.http_status not in GATEWAY_ERRORS:
                raise
            if not interrupted:
                print("GitHub Actions read interrupted. Waiting to refresh the full snapshot.",
                      file=sys.stderr, flush=True)
                interrupted = True
        time.sleep(args.interval_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
