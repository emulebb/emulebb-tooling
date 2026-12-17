#!/usr/bin/env python3
"""Enforce the Rust GitHub-only backlog and validate the legacy ID catalog."""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
RUST = DOCS / "products" / "emulebb-rust"
RUST_ACTIVE = RUST / "active" / "items"
RUST_HISTORY = RUST / "history" / "items"
LEGACY_CATALOG = DOCS / "history" / "LEGACY-ITEM-CATALOG.md"

RECORDED_STATUSES = {"OPEN", "IN_PROGRESS", "BLOCKED", "DONE", "PASSED", "WONT_DO", "DEFERRED"}
RUST_ID = re.compile(r"^RUST-(?:BUG|FEAT|REF|CI)-\d{3}$", re.IGNORECASE)
LEGACY_ID = re.compile(r"^(?:BUG|FEAT|REF|CI|AMUT|ARR)-\d{3}$")
CATALOG_ROW = re.compile(
    r"^\| `([A-Z]+-\d{3,})` \| ([^|]+) \| ([^|]+) \| (.*?) \|$",
    re.MULTILINE,
)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="strict")


def check_catalog(errors: list[str], ids: defaultdict[str, list[Path]]) -> int:
    text = read_text(LEGACY_CATALOG)
    rows = list(CATALOG_ROW.finditer(text))
    if not rows:
        errors.append(f"{LEGACY_CATALOG}: no legacy item rows found")
        return 0

    for row in rows:
        item_id = row.group(1)
        status = row.group(2).strip()
        if not LEGACY_ID.fullmatch(item_id):
            errors.append(f"{LEGACY_CATALOG}: invalid legacy item id {item_id!r}")
        if status not in RECORDED_STATUSES:
            errors.append(
                f"{LEGACY_CATALOG}: unsupported recorded status {status!r} for {item_id}"
            )
        ids[item_id].append(LEGACY_CATALOG)
    return len(rows)


def check_rust_issue_files(errors: list[str]) -> None:
    """Keep Rust backlog files out of maintained Markdown."""

    for path in sorted(RUST.rglob("*.md")):
        if (
            path.is_relative_to(RUST_ACTIVE)
            or path.is_relative_to(RUST_HISTORY)
            or path == RUST / "active" / "INDEX.md"
            or path.stem == "CI-054"
            or RUST_ID.fullmatch(path.stem)
        ):
            errors.append(f"{path.relative_to(ROOT)}: manage Rust issues in GitHub Issues and Project #3")


def main() -> int:
    errors: list[str] = []
    ids: defaultdict[str, list[Path]] = defaultdict(list)

    legacy_count = check_catalog(errors, ids)
    check_rust_issue_files(errors)

    obsolete_active = DOCS / "active" / "items"
    if obsolete_active.exists():
        errors.append(f"{obsolete_active}: central active item directory must not exist")

    for item_id, paths in sorted(ids.items()):
        if len(paths) > 1:
            joined = ", ".join(str(path.relative_to(ROOT)) for path in paths)
            errors.append(f"{item_id}: duplicate reserved id in {joined}")

    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    print(f"checked {legacy_count} legacy IDs and the Rust GitHub-only backlog boundary")
    if errors:
        print(f"errors: {len(errors)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
