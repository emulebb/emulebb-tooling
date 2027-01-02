#!/usr/bin/env python3
"""Run the local gate for publishing Markdown docs as HTML."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]


def require_path_env(name: str) -> Path:
    """Return one required absolute path from the inherited environment."""

    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"{name} must be set; refusing to derive or override it")
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise SystemExit(f"{name} must be an absolute path: {path}")
    if path.resolve() != path:
        raise SystemExit(f"{name} must be a direct path without redirects: {path}")
    if not path.is_dir():
        raise SystemExit(f"{name} must be an existing directory: {path}")
    return path


def docs_scratch_root() -> Path:
    """Return the validated parent for private local publishing runs."""

    workspace_root = require_path_env("EMULEBB_WORKSPACE_ROOT")
    output_root = require_path_env("EMULEBB_WORKSPACE_OUTPUT_ROOT")
    try:
        ROOT.resolve().relative_to(workspace_root)
    except ValueError as exc:
        raise SystemExit(f"EMULEBB_WORKSPACE_ROOT must contain this checkout: {workspace_root}") from exc
    if output_root.is_relative_to(workspace_root) or workspace_root.is_relative_to(output_root):
        raise SystemExit(f"EMULEBB_WORKSPACE_OUTPUT_ROOT must be separate from the source tree: {output_root}")
    scratch_root = output_root / "tmp"
    if scratch_root.resolve() != scratch_root:
        raise SystemExit(f"Refusing redirected documentation scratch: {scratch_root}")
    scratch_root.mkdir(exist_ok=True)
    return scratch_root


def run_step(label: str, args: list[str], env: dict[str, str]) -> int:
    """Run one publishing check and return its process status."""

    print(f"==> {label}")
    result = subprocess.run(args, cwd=ROOT, env=env)
    if result.returncode != 0:
        print(f"failed: {label}", file=sys.stderr)
    return result.returncode


def run_checks(scratch: Path) -> int:
    """Run docs taxonomy, structure, and MkDocs HTML checks."""

    site_dir = scratch / "site"
    # WHY: -B stops at the process boundary. MkDocs imports checkout hooks.
    child_env = os.environ.copy()
    child_env.update(PYTHONDONTWRITEBYTECODE="1", TEMP=str(scratch), TMP=str(scratch), TMPDIR=str(scratch))
    steps = [
        # A valid HTML build can still describe inconsistent upgrade paths.
        (
            "workspace and product guidance",
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", "ci/tests",
             "-p", "test_check_workspace_policy.py"],
            child_env,
        ),
        ("item taxonomy", [sys.executable, "scripts/docs-item-taxonomy-check.py"], child_env),
        ("eD2K inventory", [sys.executable, "scripts/ed2k-inventory-check.py"], child_env),
        (
            "docs structure",
            [sys.executable, "scripts/docs-structure-check.py", "--fail-on-wide-tables"],
            child_env,
        ),
    ]

    mkdocs_env = child_env.copy()
    mkdocs_env["NO_MKDOCS_2_WARNING"] = "1"
    steps.append(
        (
            "MkDocs strict HTML build",
            [
                sys.executable,
                "-m",
                "mkdocs",
                "build",
                "--strict",
                "--site-dir",
                str(site_dir),
            ],
            mkdocs_env,
        )
    )
    steps.append(
        ("eD2K inventory feed", [sys.executable, "scripts/ed2k-inventory-check.py", "--site-dir", str(site_dir)], child_env)
    )

    for label, args, env in steps:
        status = run_step(label, args, env)
        if status != 0:
            return status

    print("docs publish check passed")
    return 0


def main() -> int:
    """Isolate concurrent checks and discard their rendered sites on exit."""
    with TemporaryDirectory(prefix="docs-publish-", dir=docs_scratch_root()) as scratch:
        return run_checks(Path(scratch))


if __name__ == "__main__":
    raise SystemExit(main())
