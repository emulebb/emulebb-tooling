#!/usr/bin/env python3
"""Check or refresh the eD2K inventory dashboard from its detail pages."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs" / "reference"
DASHBOARD = REFERENCE / "ED2K-PROJECT-INVENTORY.md"
STATUS_MARKERS = ("🟢", "🟡", "🟣", "⚫")
ADOPTION_MARKERS = ("🟢", "🟡", "⚪", "❔")


def replace_once(text: str, pattern: str, replacement: str, label: str) -> str:
    """Require exactly one dashboard location for each derived value."""
    result, count = re.subn(pattern, replacement, text, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected one dashboard row for {label}, found {count}")
    return result


def check_baseline(path: Path, current: str, baseline: str) -> None:
    """Catch dropped entries compared with a published revision."""
    git_path = path.relative_to(ROOT).as_posix()
    previous = subprocess.check_output(
        ["git", "show", f"{baseline}:{git_path}"], cwd=ROOT, encoding="utf-8"
    )
    headings = r"^#### (.+)$"
    missing = Counter(re.findall(headings, previous, re.M)) - Counter(re.findall(headings, current, re.M))
    if missing:
        raise ValueError(f"{path.name} lost entries from {baseline}: {', '.join(missing)}")


def project_markers(path: Path, title: str, body: str) -> tuple[str, str]:
    """Read the single status and adoption marker from one project."""
    statuses = re.findall(r"^- Status: (\S+)", body, re.M)
    assessments = re.findall(r"^- Assessment: (.+)$", body, re.M)
    if len(statuses) != 1 or len(assessments) != 1:
        raise ValueError(f"{path.name}: {title} needs one Status and one Assessment")
    adoption = re.match(r"\*\*[^*]+\*\* · \*\*(\S+)", assessments[0])
    if statuses[0] not in STATUS_MARKERS or not adoption or adoption[1] not in ADOPTION_MARKERS:
        raise ValueError(f"{path.name}: {title} has an invalid status or adoption marker")
    return statuses[0], adoption[1]


def derive_dashboard(text: str, baseline: str | None) -> tuple[str, int, int]:
    """Derive category counts and mixes while keeping editorial text intact."""
    total = 0
    categories = 0
    paths = sorted((REFERENCE / "ed2k-inventory").glob("*.md"))
    for path in paths:
        if path.stem in {"AGENTS", "METHODOLOGY"}:
            continue
        detail = path.read_text(encoding="utf-8")
        if baseline:
            check_baseline(path, detail, baseline)
        sections = re.split(r"^## (.+)$", detail, flags=re.M)
        for heading, section in zip(sections[1::2], sections[2::2]):
            projects = re.split(r"^#### (.+)$", section, flags=re.M)
            titles = projects[1::2]
            if not titles:
                continue
            if len(titles) != len(set(titles)):
                raise ValueError(f"{path.name}: repeated project heading in {heading}")
            markers = [project_markers(path, title, body) for title, body in zip(titles, projects[2::2])]
            statuses, adoptions = map(Counter, zip(*markers))
            count = len(titles)
            categories += 1
            total += count
            slug = re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")
            link = re.escape(f"ed2k-inventory/{path.name}#{slug}")
            status_mix = " ".join(f"{marker}{statuses[marker]}" for marker in STATUS_MARKERS)
            adoption_mix = " ".join(f"{marker}{adoptions[marker]}" for marker in ADOPTION_MARKERS)
            text = replace_once(
                text, rf"^(\| \[[^\]]+\]\({link}\) \|) .+$",
                rf"\1 {count} | {status_mix} | {adoption_mix} |", heading,
            )
            status_prose = " · ".join(f"{marker} {statuses[marker]}" for marker in STATUS_MARKERS)
            text = replace_once(
                text, rf"\*\*\d+ entries\*\*; status mix [^.]+\. (\[Open the ranked details →\]\({link}\))",
                rf"**{count} entries**; status mix {status_prose}. \1", heading,
            )
    if categories != 9:
        raise ValueError(f"Expected nine eD2K inventory categories, found {categories}")
    text = replace_once(text, r"\*\*\d+ detailed entries\*\*", f"**{total} detailed entries**", "total")
    return text, total, categories


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true", help="Write recomputed counts to the dashboard")
    parser.add_argument("--baseline", metavar="REF", help="Check that all detail headings from this Git ref remain")
    args = parser.parse_args()
    current = DASHBOARD.read_text(encoding="utf-8")
    try:
        expected, total, categories = derive_dashboard(current, args.baseline)
    except (ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
    if expected != current:
        if not args.update:
            raise SystemExit("Inventory counts are stale. Run python scripts/ed2k-inventory-check.py --update")
        DASHBOARD.write_text(expected, encoding="utf-8", newline="\n")
    print(f"Checked {total} detailed eD2K inventory entries across {categories} categories")


if __name__ == "__main__":
    main()
