#!/usr/bin/env python3
"""Summarize a Rust milestone and release workflow for human review.

Exit status indicates whether the report was generated. Inspect warnings,
job results and declared issues separately from release qualification.
"""

from __future__ import annotations

import argparse
import base64
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tomllib


# Reuse the monitor's GET-only readers, pagination checks and transient retries.
ACTIONS = runpy.run_path(str(Path(__file__).with_name("gh-actions-status.py")))
REPO = ACTIONS["RUST_REPO"]
WEB = f"https://github.com/{REPO}"
SCOPE = "docs/products/emulebb-rust/RELEASE-SCOPE.md"
SHA = re.compile(r"[0-9a-f]{40}")
# Only show a recognized platform token, never arbitrary job or issue titles.
PLATFORM = re.compile(r"\b(?:(?:freebsd|netbsd|openbsd|dragonfly|windows|linux|macos)-(?:x64|arm64|x86)(?:-baseline)?"
                      r"|macos-universal2|Windows 10 x86|IBM Z|LoongArch|Android|Debian|Alpine)\b", re.IGNORECASE | re.ASCII)
ANDROID_GUEST = re.compile(r"Android application runtime \(apk([1-9][0-9])\)")
STATES = {"queued", "waiting", "pending", "in_progress", "completed", "requested", "success", "skipped",
          "cancelled", "neutral", "failure", "startup_failure", "action_required", "timed_out", "stale"}


def number(value) -> int:
    if type(value) is not int or value < 1:
        raise ValueError("Invalid GitHub identifier")
    return value


def timestamp(value: str) -> str:
    when = datetime.fromisoformat(value)
    if when.utcoffset() is None:
        raise ValueError("Missing UTC offset")
    return when.astimezone(timezone.utc).isoformat(timespec="seconds")


def content(repo: str, path: str, revision: str) -> str:
    blob = ACTIONS["read_api"](f"repos/{repo}/contents/{path}?ref={revision}")
    if blob.get("encoding") != "base64" or blob.get("path") != path:
        raise ValueError("Unexpected specification response")
    return base64.b64decode(blob["content"]).decode("utf-8")


def pages(path: str) -> list[dict]:
    data = ACTIONS["read_api"](f"repos/{REPO}/{path}", paginate=True)
    if not isinstance(data, list) or not data or any(not isinstance(page, list) for page in data):
        raise ValueError("Incomplete GitHub listing")
    return [row for page in data for row in page]


def open_issues(milestone: int, warnings: list[str]) -> list[dict]:
    """! Link declared blockers only. An open issue alone does not establish a release hold."""
    rows = pages(f"issues?milestone={milestone}&state=open&per_page=100")
    result = []
    seen = set()
    for item in rows:
        if "pull_request" in item:
            continue
        n = number(item["number"])
        if n in seen or item["state"] != "open" or item["milestone"]["number"] != milestone:
            raise ValueError("Issue listing changed while reading")
        seen.add(n)
        count = (item.get("issue_dependencies_summary") or {}).get("blocked_by")
        links = []
        if type(count) is not int or count < 0:
            warnings.append(f"Dependency information is unavailable for #{n}.")
            count = None
        elif count:
            for blocker in pages(f"issues/{n}/dependencies/blocked_by?per_page=100"):
                if blocker["state"] == "open" and blocker["repository_url"] == f"https://api.github.com/repos/{REPO}":
                    links.append(number(blocker["number"]))
            if len(set(links)) != count:
                warnings.append(f"Some blockers for #{n} are external or changed during the read.")
        result.append({"number": n, "updatedAt": timestamp(item["updated_at"]),
                       "blockerCount": count, "blockedBy": sorted(set(links))})
    return sorted(result, key=lambda row: row["number"])


def revision(repo: str) -> str:
    ref = ACTIONS["read_api"](f"repos/{repo}/git/ref/heads/main")
    sha = ref["object"]["sha"]
    if ref["ref"] != "refs/heads/main" or not SHA.fullmatch(sha):
        raise ValueError("Unexpected main revision")
    return sha


def state(row: dict) -> str:
    value = row.get("conclusion") or row.get("status")
    return value if value in STATES else "unknown"


def platform_label(name: str) -> str | None:
    """! Distinguish the Android runtime matrix without forwarding arbitrary job text."""
    if guest := ANDROID_GUEST.fullmatch(name):
        return f"Android API {guest[1]}"
    platform = PLATFORM.search(name)
    return platform.group() if platform else None


def digest(milestone: int, source_sha: str, run_id: int, attempt: int) -> dict:
    """! Correlate canonical scope, requested revision, latest main and the live run attempt."""
    number(milestone)
    number(run_id)
    number(attempt)
    if not SHA.fullmatch(source_sha):
        raise ValueError("Expected full Git SHA")
    warnings = []
    selected = ACTIONS["read_api"](f"repos/{REPO}/milestones/{milestone}")
    version = selected["title"]
    if selected["number"] != milestone or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("A numbered release milestone is required")
    tooling = "emulebb/emulebb-tooling"
    spec = revision(tooling)
    scope = content(tooling, SCOPE, spec)
    if f"[{version} milestone]({WEB}/milestone/{milestone})" not in scope:
        warnings.append("The current release scope does not identify this milestone.")
    cargo = tomllib.loads(content(REPO, "Cargo.toml", source_sha))
    if cargo["workspace"]["package"]["version"] != version:
        warnings.append("The selected Cargo version differs from the milestone.")
    issues = open_issues(milestone, warnings)
    run = ACTIONS["read_run"](REPO, run_id)
    if (run["id"] != run_id or run["path"] != ".github/workflows/release.yml"
            or run["repository"]["full_name"] != REPO or run["head_repository"]["full_name"] != REPO
            or not SHA.fullmatch(run["head_sha"])):
        raise ValueError("Unrelated workflow")
    current = number(run["run_attempt"])
    jobs = ACTIONS["read_attempt_jobs"](REPO, run)
    if len({number(row["id"]) for row in jobs}) != len(jobs):
        raise ValueError("Repeated job")
    if not jobs:
        warnings.append("No jobs are visible yet.")
    counts = Counter()
    attention = []
    observed = {}
    history = None
    now = datetime.now(timezone.utc)
    for job in jobs:
        if job["run_id"] != run_id or number(job["run_attempt"]) > current:
            raise ValueError("Inconsistent job identity")
        result = state(job)
        counts[result] += 1
        if result not in {"success", "skipped", "neutral"}:
            if result == "cancelled":
                job = ACTIONS["observe_cancellation"](REPO, job, observed)
                # WHY: A copied cancellation can lack the original annotation. Only
                # read history for these jobs and let the monitor verify provenance.
                if current > 1 and ACTIONS["completion_predates_job"](job):
                    if history is None:
                        history = ACTIONS["previous_jobs"](REPO, run)
                    candidates = ACTIONS["assignment_history_candidates"](job, history)
                    if len(candidates) == 1:
                        original = ACTIONS["observe_cancellation"](REPO, candidates[0], observed)
                        job = ACTIONS["inherit_runner_assignment"](job, [original])
            disposition, queue, execution = ACTIONS["job_timing"](job, set(), now)
            attention.append({"job": job["id"], "attempt": job["run_attempt"], "state": result,
                              "platform": platform_label(job["name"]), "kind": ACTIONS["failure_kind"](job),
                              "reused": disposition == "reused", "queueSeconds": queue, "executionSeconds": execution})
    if state(run) in ACTIONS["RUN_FAILURE_CONCLUSIONS"]:
        # A cancelled optional job can coexist with successful publication.
        blocked = ACTIONS["stable_retry_block"](run, jobs)
        if not blocked and current > 1:
            if history is None:
                history = ACTIONS["previous_jobs"](REPO, run)
            blocked = ACTIONS["stable_retry_block"](run, history)
        if blocked:
            warnings.append(blocked)
    latest = ACTIONS["read_run"](REPO, run_id)
    changed = any(latest[key] != run[key] for key in ("id", "run_attempt", "head_sha", "status", "conclusion"))
    if changed:
        warnings.append("Run state changed during the read. Refresh the report.")
    main = revision(REPO)
    if main != source_sha:
        warnings.append("The requested revision differs from current main.")
    if run["head_branch"] != "main" or run["head_sha"] != source_sha:
        warnings.append("Run does not cover the requested main revision.")
    if current != attempt:
        warnings.append(f"Attempt {attempt} is stale or unavailable. Showing current attempt {current}.")
    # WHY: GitHub names and annotations can include arbitrary text. Render only
    # structured identifiers, timestamps and states with canonical source links.
    return {"observedAt": now.isoformat(timespec="seconds"),
            "matchesRequestedMainAttempt": (not changed and current == attempt and run["head_branch"] == "main"
                                           and main == source_sha == run["head_sha"]),
            "version": version, "milestone": milestone, "scope": f"https://github.com/{tooling}/blob/{spec}/{SCOPE}",
            "requestedSha": source_sha, "mainSha": main, "runId": run_id, "workflowHead": run["head_sha"],
            "attempt": current, "requestedAttempt": attempt, "runState": state(run),
            "runUpdatedAt": timestamp(run["updated_at"]),
            "jobs": dict(counts), "attention": attention, "issues": issues, "warnings": warnings}


def markdown(report: dict) -> str:
    """! Render a short copyable digest without issue bodies, log text or local paths."""
    url = f"{WEB}/actions/runs/{report['runId']}"
    lines = [
        f"[Rust {report['version']}]({WEB}/milestone/{report['milestone']}) · [scope]({report['scope']}) · {report['observedAt']}",
        f"[Requested {report['requestedSha'][:10]}]({WEB}/commit/{report['requestedSha']}) · "
        f"[main {report['mainSha'][:10]}]({WEB}/commit/{report['mainSha']})",
        f"[Run {report['runId']} attempt {report['attempt']}]({url}/attempts/{report['attempt']}) "
        f"on {report['workflowHead'][:10]} · {report['runState']} · updated {report['runUpdatedAt']}",
        " · ".join(f"{count} {key}" for key, count in sorted(report["jobs"].items())),
    ]
    lines.extend(f"- **Review** {message}" for message in report["warnings"])
    for job in report["attention"]:
        label = job["platform"] or f"Job {job['job']}"
        details = [f"- [{label}]({url}/job/{job['job']})", job["state"], f"attempt {job['attempt']}"]
        if job["reused"]:
            details.append("reused")
        if job["kind"]:
            details.append(job["kind"])
        for field, title in (("queueSeconds", "queue"), ("executionSeconds", "execution")):
            if job[field] is not None:
                details.append(f"{title} {job[field]}s")
        lines.append(" · ".join(details))
    lines.append(f"**{len(report['issues'])} open milestone issues** · GitHub dependencies only")
    for row in report["issues"]:
        suffix = ""
        if row["blockerCount"]:
            blockers = ", ".join(f"[#{n}]({WEB}/issues/{n})" for n in row["blockedBy"])
            suffix = f" · {row['blockerCount']} open blockers {blockers}".rstrip()
        n = row["number"]
        lines.append(f"- [#{n}]({WEB}/issues/{n}) · updated {row['updatedAt']}{suffix}")
    lines.append("This report does not authorize publication or verify candidate bytes.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--milestone", type=int, required=True, help="Number of the Stable milestone on GitHub")
    parser.add_argument("--source-sha", required=True, help="Expected full Rust commit SHA")
    parser.add_argument("--run", type=int, required=True, help="Rust release.yml run ID")
    parser.add_argument("--attempt", type=int, required=True, help="Expected attempt, checked against the current one")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = digest(args.milestone, args.source_sha, args.run, args.attempt)
    except (ValueError, RuntimeError, KeyError, TypeError, OSError, AttributeError, subprocess.SubprocessError):
        print("Readiness unknown. Check the milestone, source, release run and GitHub access.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2) if args.json else markdown(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
