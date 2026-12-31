#!/usr/bin/env python3
"""Check Rust delivery inputs before hooks or qualification acquire resources."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path


def output(repo: Path, *command: str) -> str:
    return subprocess.check_output(command, cwd=repo, text=True, stderr=subprocess.PIPE, timeout=30).strip()


def prepared_image_advisory(repo: Path, head: str) -> dict:
    """@brief Describe local Builder ancestry only. Builder verifies the image evidence."""
    advisory = {"ancestry": "unknown"}
    git = ("git", "--no-lazy-fetch", "--git-dir=.git")
    try:
        workflow = output(repo, *git, "show", f"{head}:.github/workflows/release.yml")
        # WHY: a job repeats this pin. Only recognize the canonical workflow-level
        # env block here and leave general YAML validation to Builder.
        blocks = re.findall(r"^env:[ \t]*\n((?:[ \t].*\n?|\n)*)", workflow, re.MULTILINE)
        if len(blocks) != 1:
            return advisory
        pins = re.findall(r"^  EMULEBB_BUILD_REF: *(.*)$", blocks[0], re.MULTILINE)
        if len(pins) != 1 or not re.fullmatch(r"[0-9a-f]{40}", pins[0]):
            return advisory
        pin = advisory["builderSha"] = pins[0]
        builder = repo.parent / "emulebb-build"
        if output(builder, *git, "rev-parse", "--is-shallow-repository") != "false":
            return advisory
        # Unrelated histories, missing commits and missing refs fail merge-base.
        bases = output(builder, *git, "merge-base", "--all", pin, "refs/remotes/origin/main")
    except (OSError, ValueError, subprocess.SubprocessError):
        return advisory
    if bases == pin:
        advisory["ancestry"] = "on-origin-main"
    elif bases and all(re.fullmatch(r"[0-9a-f]{40}", base) for base in bases.splitlines()):
        advisory.update(
            ancestry="outside-origin-main",
            guidance=(
                "This pin is outside the locally fetched Builder origin/main. Another revision's "
                "attestation cannot cover it. Hosted CI requires Builder main ancestry. "
                "Pass --workstream <id> to both commands. "
                "For unpublished PR checks use "
                f"build-local-prepared-linux-image --builder-sha {pin}, then "
                f"check-rust-release-inputs --rust-sha {head} --local-prepared-image-receipt <receipt>. "
                "After merge pin the actual Builder main SHA and attested digest, then rerun "
                "check-rust-release-inputs without the local receipt."
            ),
        )
    return advisory


def preflight(repo: Path, remote: str, offline: bool) -> tuple[dict, list[str]]:
    manifest = json.loads((repo / "tools" / "ci-toolchain.json").read_text(encoding="utf-8"))
    problems = []
    versions = {}
    for tool, pattern, args in (("go", r"go version go(\S+)", ("version",)),
                                ("npm", r"^(\d+\.\d+\.\d+)$", ("--version",))):
        try:
            executable = "npm.cmd" if tool == "npm" and os.name == "nt" else tool
            actual = re.search(pattern, output(repo, executable, *args))
            versions[tool] = actual[1] if actual else None
        except (OSError, subprocess.SubprocessError):
            versions[tool] = None
        if versions[tool] != manifest[tool]:
            problems.append(f"{tool}: expected {manifest[tool]}, observed {versions[tool] or 'unavailable'}")
    head = output(repo, "git", "rev-parse", "HEAD")
    report = {"head": head, "versions": versions, "inputs": manifest["inputs"]}
    report["preparedImageAdvisory"] = prepared_image_advisory(repo, head)
    for name, revision in manifest["inputs"].items():
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            problems.append(f"{name}: missing full pinned revision")
    if not offline:
        try:
            base_line = output(repo, "git", "ls-remote", "--exit-code", remote, "refs/heads/main")
            base = base_line.split()[0]
            report["base"] = base
            report["commits"] = int(output(repo, "git", "rev-list", "--count", f"{base}..{head}"))
            if report["commits"] > 100:
                problems.append("GitHub rebase merge allows at most 100 commits")
        except (OSError, subprocess.SubprocessError, IndexError, ValueError):
            problems.append("Could not compare HEAD with actual remote main. Fetch main and rerun")
        try:
            methods = json.loads(output(repo, "gh", "repo", "view", "--json", "mergeCommitAllowed,rebaseMergeAllowed"))
            rules = json.loads(output(repo, "gh", "api", "repos/{owner}/{repo}/rules/branches/main"))
            permitted = [row["parameters"]["allowed_merge_methods"] for row in rules if row["type"] == "pull_request"]
            linear = any(row["type"] == "required_linear_history" for row in rules)
            report["mergeMethod"] = "rebase"
            if (not methods["rebaseMergeAllowed"] or any("rebase" not in allowed for allowed in permitted)
                    or methods["mergeCommitAllowed"] and not linear and all("merge" in allowed for allowed in permitted)):
                problems.append("Rust repository is expected to use rebase merge")
        except (OSError, subprocess.SubprocessError, ValueError, KeyError):
            problems.append("Could not verify the GitHub rebase merge settings")
    return report, problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--offline", action="store_true", help="Check tool and manifest inputs without GitHub access.")
    args = parser.parse_args()
    try:
        report, problems = preflight(args.repo.resolve(), args.remote, args.offline)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Preflight could not read the Rust inputs: {error}\n")
    print(json.dumps({**report, "problems": problems}, indent=2))
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
