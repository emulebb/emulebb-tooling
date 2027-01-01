#!/usr/bin/env python3
"""Audit the live Rust backlog in GitHub Issues and Project #3."""

from __future__ import annotations

import argparse
import re
import sys

from github_roadmap_common import OWNER, PROJECT_TITLE, load_json, run_gh


RUST_REPO = "emulebb/emulebb-rust"
PROJECT_NUMBER = "3"
RUST_ID = re.compile(r"^RUST-[A-Z]+-\d+\b")
TRUNCATED_BODY = re.compile(
    r"^Warning: truncated output \(original token count: [0-9]+\)\r?$"
    r"|\u2026[0-9]+ tokens? truncated\u2026",
    re.MULTILINE,
)
MOVING_SPEC = re.compile(
    r"https://github\.com/emulebb/emulebb-tooling/blob/main/"
    r"docs/products/emulebb-rust/(?:active|history)/items/"
)


def project_items_by_url(project_number_value: str, errors: list[str]) -> dict[str, dict[str, object]]:
    """Return project items keyed by GitHub issue URL."""

    if not project_number_value:
        return {}
    overview = run_gh(
        ["project", "view", project_number_value, "--owner", OWNER, "--format", "json"]
    )
    if overview.returncode != 0:
        errors.append(f"cannot read project inventory for {OWNER}/{PROJECT_TITLE}")
        return {}
    project = load_json(overview, "read project inventory")
    inventory = project.get("items") if isinstance(project, dict) else None
    total = inventory.get("totalCount") if isinstance(inventory, dict) else None
    if type(total) is not int or total < 0:
        errors.append(f"invalid project item count for {OWNER}/{PROJECT_TITLE}")
        return {}
    if total == 0:
        return {}
    result = run_gh(
        [
            "project",
            "item-list",
            project_number_value,
            "--owner",
            OWNER,
            "--format",
            "json",
            "--limit",
            str(total),
        ]
    )
    if result.returncode != 0:
        errors.append(f"cannot list project items for {OWNER}/{PROJECT_TITLE}")
        return {}
    data = load_json(result, "list project items")
    items = data.get("items", []) if isinstance(data, dict) else []
    if not isinstance(items, list) or len(items) != total:
        errors.append(f"project item inventory changed while reading {OWNER}/{PROJECT_TITLE}")
        return {}
    by_url: dict[str, dict[str, object]] = {}
    for project_item in items:
        if not isinstance(project_item, dict):
            continue
        content = project_item.get("content")
        if isinstance(content, dict):
            url = str(content.get("url", ""))
            if url:
                by_url[url] = project_item
    return by_url


def project_item_field_value(project_item: dict[str, object], field_name: str) -> str:
    """Return a project item field value from gh's item-list JSON shape."""

    key = field_name[:1].lower() + field_name[1:]
    value = project_item.get(key, "")
    if isinstance(value, dict):
        option = value.get("name")
        if option:
            return str(option)
    return str(value) if value is not None else ""


def open_rust_issues(errors: list[str]) -> list[dict[str, object]]:
    """Read every open Rust issue through GitHub's paginated REST endpoint."""

    result = run_gh(["api", "--paginate", "--slurp", f"repos/{RUST_REPO}/issues?state=open&per_page=100"])
    if result.returncode:
        errors.append(f"cannot read open issues for {RUST_REPO}")
        return []
    pages = load_json(result, "read open Rust issues")
    if not isinstance(pages, list) or not pages or not all(isinstance(page, list) for page in pages):
        errors.append(f"invalid issue inventory for {RUST_REPO}")
        return []
    issues = []
    seen = set()
    for page in pages:
        for row in page:
            number = row.get("number") if isinstance(row, dict) else None
            if type(number) is not int or number < 1 or number in seen:
                errors.append(f"invalid or repeated entry in {RUST_REPO} issue inventory, refresh all pages")
                return []
            seen.add(number)
            if "pull_request" not in row:
                issues.append(row)
    return issues


def check_rust_issues(issues, items, errors: list[str], *, require_no_open_bugs: bool = False) -> None:
    """Check the live backlog without using a Markdown backlog as input."""

    for issue in issues:
        url = str(issue.get("html_url", ""))
        if not url:
            errors.append("GitHub returned an open Rust issue without a URL")
            continue
        body = str(issue.get("body") or "")
        if not body.strip():
            errors.append(f"{url}: missing issue body")
        if MOVING_SPEC.search(body):
            errors.append(f"{url}: references a mutable Markdown issue record")
        managed = RUST_ID.match(str(issue.get("title") or ""))
        if managed and TRUNCATED_BODY.search(body):
            errors.append(f"{url}: incomplete issue body, compare the edit history before restoring the missing text")
        issue_type = issue.get("type")
        kind = issue_type.get("name") if isinstance(issue_type, dict) else None
        if managed and kind not in ("Bug", "Task", "Feature"):
            errors.append(f"{url}: GitHub Issue Type must be Bug, Task or Feature")
        if require_no_open_bugs:
            # GitHub sends null for untyped community intake. An absent field can
            # mean this API response cannot report issue types at all.
            if "type" not in issue or (issue_type is not None and not kind):
                errors.append(f"{url}: cannot verify GitHub Issue Type")
            elif kind == "Bug":
                errors.append(f"{url}: open Bug blocks Rust Stable")
        project_item = items.get(url)
        if not project_item:
            errors.append(f"{url}: missing Project #3 item")
            continue
        if project_item_field_value(project_item, "Status") not in {"Todo", "In Progress"}:
            errors.append(f"{url}: open issue requires Todo or In Progress in Project #3")
        if project_item_field_value(project_item, "Product") != "emulebb-rust":
            errors.append(f"{url}: Project #3 Product must be emulebb-rust")
        if managed:
            if project_item_field_value(project_item, "Phase") not in {"Phase 0", "Phase 1", "Phase 2"}:
                errors.append(f"{url}: Project #3 Phase must be Phase 0, Phase 1 or Phase 2")
            if project_item_field_value(project_item, "Priority") not in {"Minor", "Major", "Critical"}:
                errors.append(f"{url}: Project #3 Priority must be Minor, Major or Critical")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-no-open-bugs", action="store_true",
        help="Fail Stable qualification on any open Rust Bug, across all milestones.",
    )
    args = parser.parse_args()
    errors: list[str] = []
    issues = open_rust_issues(errors)
    items = project_items_by_url(PROJECT_NUMBER, errors)
    check_rust_issues(issues, items, errors, require_no_open_bugs=args.require_no_open_bugs)
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        print(f"errors: {len(errors)}", file=sys.stderr)
        return 1
    print(f"checked {len(issues)} open Rust issues against GitHub Project #{PROJECT_NUMBER}")
    if args.require_no_open_bugs:
        print("verified zero open Rust Bugs across all milestones")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
