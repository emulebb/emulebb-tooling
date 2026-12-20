#!/usr/bin/env python3
"""Check or refresh the eD2K inventory dashboard from its detail pages."""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterator
from datetime import date
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs" / "reference"
DASHBOARD = REFERENCE / "ED2K-PROJECT-INVENTORY.md"
STATUS_MARKERS = ("🟢", "🟡", "🟣", "⚫")
ADOPTION_MARKERS = ("🟢", "🟡", "⚪", "❔")
PUBLIC_SITE = "https://emulebb.org/emulebb-tooling/reference/"
SOURCE_REPO = "https://github.com/emulebb/emulebb-tooling"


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


def project_labels(path: Path, title: str, body: str) -> tuple[str, list[str]]:
    """Read the structured labels used in both inventory projections."""
    statuses = re.findall(r"^- Status: (.+)$", body, re.M)
    assessments = re.findall(r"^- Assessment: (.+)$", body, re.M)
    if len(statuses) != 1 or len(assessments) != 1:
        raise ValueError(f"{path.name}: {title} needs one Status and one Assessment")
    labels = re.fullmatch(" · ".join([r"\*\*([^*]+)\*\*"] * 5), assessments[0])
    if (not labels or statuses[0].split()[0] not in STATUS_MARKERS
            or labels[2].split()[0] not in ADOPTION_MARKERS):
        raise ValueError(f"{path.name}: {title} has an invalid status or adoption marker")
    return statuses[0], list(labels.groups())


def inventory_sections(baseline: str | None = None) -> Iterator[tuple[Path, str, list[tuple[str, str]]]]:
    """Yield the categorized project headings and bodies from the detail pages."""
    for path in sorted((REFERENCE / "ed2k-inventory").glob("*.md")):
        if path.stem in {"AGENTS", "METHODOLOGY"}:
            continue
        detail = path.read_text(encoding="utf-8")
        if baseline:
            check_baseline(path, detail, baseline)
        sections = re.split(r"^## (.+)$", detail, flags=re.M)
        for heading, section in zip(sections[1::2], sections[2::2]):
            projects = re.split(r"^#### (.+)$", section, flags=re.M)
            titles = projects[1::2]
            if titles:
                if len(titles) != len(set(titles)):
                    raise ValueError(f"{path.name}: repeated project heading in {heading}")
                yield path, heading, list(zip(titles, projects[2::2]))


def category_slug(heading: str) -> str:
    """Match the existing published category anchors."""
    return re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")


def derive_dashboard(text: str, baseline: str | None) -> tuple[str, int, int]:
    """Derive category counts and mixes while keeping editorial text intact."""
    total = 0
    categories = 0
    for path, heading, projects in inventory_sections(baseline):
        labels = [project_labels(path, title, body) for title, body in projects]
        statuses = Counter(status.split()[0] for status, _ in labels)
        adoptions = Counter(fields[1].split()[0] for _, fields in labels)
        count = len(projects)
        categories += 1
        total += count
        link = re.escape(f"ed2k-inventory/{path.name}#{category_slug(heading)}")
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


class ProjectHeadings(HTMLParser):
    """Collect project anchors and visible headings from rendered documentation."""

    def __init__(self) -> None:
        super().__init__()
        self.headings: list[tuple[str, str]] = []
        self.anchor: str | None = None
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "h4":
            self.anchor = dict(attrs).get("id")
            self.parts = []

    def handle_data(self, data: str) -> None:
        if self.anchor is not None:
            self.parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "h4" and self.anchor is not None:
            self.headings.append((self.anchor, "".join(self.parts).removesuffix("¶").strip()))
            self.anchor = None


def is_public_url(url: str) -> bool:
    """Accept public-looking HTTP links without credentials or local addresses."""
    parsed = urlsplit(url)
    return bool(
        parsed.scheme in ("https", "http") and parsed.hostname
        and re.fullmatch(r"[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", parsed.hostname)
        and parsed.netloc == parsed.hostname and not parsed.query
        and not parsed.hostname.endswith((".local", ".internal", ".test", ".example"))
    )


def upstream_links(body: str) -> list[str]:
    """Export public link fields without copying free-text research notes."""
    links = []
    fields = re.findall(r"^- (?:Link|Current upstream|Source or archive|Archive/source evidence): (.+)$", body, re.M)
    for field in fields:
        for candidate in re.findall(r'https?://[^\s<>()`"]+', field):
            url = candidate.rstrip(".,;")
            if is_public_url(url) and url not in links:
                links.append(url)
    return links


def repository_snapshot(body: str, links: list[str]) -> tuple[dict | None, dict | None]:
    """Use the dated GitHub snapshot for the upstream named by the entry."""
    snapshot = re.search(r"^- Repo stats \(GitHub, (\d{4}-\d\d-\d\d)\):\n((?: +[^\n]+\n?)+)", body, re.M)
    if not snapshot:
        return None, None
    repositories = {urlsplit(link).path.strip("/").lower(): link for link in links
                    if urlsplit(link).hostname == "github.com"}
    entries = re.split(r"^  - `([^`]+)`(?: \([^)]+\))?: ", snapshot[2], flags=re.M)
    for repository, details in zip(entries[1::2], entries[2::2]):
        upstream = repositories.get(repository.lower())
        if not upstream:
            continue
        stars = re.match(r"([0-9,]+) stars?", details)
        release = re.search(r"latest (?:stable )?release\s+`([^`]+)`\s+(?:on\s+)?\((\d{4}-\d\d-\d\d)\)", details)
        return (
            {"count": int(stars[1].replace(",", "")), "checked_on": snapshot[1], "source_url": upstream}
            if stars else None,
            {"tag": release[1], "published_on": release[2], "source_url": upstream}
            if release else None,
        )
    return None, None


def verified_release(path: Path, title: str, body: str) -> dict[str, str] | None:
    """Read an explicitly verified, dated release from any upstream."""
    fields = re.findall(r"^- Verified release: (.*)$", body, re.M)
    if not fields:
        return None
    match = re.fullmatch(r"\[([^\[\]]+)\]\((https?://[^\s()]+)\) \((\d{4}-\d\d-\d\d)\)\.?", fields[0])
    if len(fields) != 1 or not match or not is_public_url(match[2]):
        raise ValueError(f"{path.name}: {title} needs one dated public Verified release link")
    tag, source_url, published_on = match.groups()
    try:
        date.fromisoformat(published_on)
    except ValueError as error:
        raise ValueError(f"{path.name}: {title} has an invalid Verified release date") from error
    return {"tag": tag, "published_on": published_on, "source_url": source_url}


def export_inventory(site: Path, dashboard: str, total: int) -> None:
    """Write the deterministic v1 feed beside its generated HTML pages."""
    site = site.resolve()
    if site.is_relative_to(ROOT):
        raise ValueError("Build the documentation outside the source checkout before exporting the feed")
    directory = site / "reference" / "ed2k-inventory"
    files = [DASHBOARD]
    pages = {}
    categories = []
    projects = {}
    for path, heading, section in inventory_sections():
        category = category_slug(heading)
        page_url = f"{PUBLIC_SITE}ed2k-inventory/{path.stem}/"
        categories.append({"id": category, "name": heading, "url": f"{page_url}#{category}"})
        if path not in pages:
            rendered = ProjectHeadings()
            rendered.feed((directory / path.stem / "index.html").read_text(encoding="utf-8"))
            pages[path] = {title: anchor for anchor, title in rendered.headings}
            if len(pages[path]) != len(rendered.headings):
                raise ValueError(f"{path.name}: repeated rendered project name")
            files.append(path)
        for title, body in section:
            name = re.sub(r"\s+\{\s*#[^}]+\}\s*$", "", title).replace("`", "")
            anchor = pages[path].get(name)
            if not anchor:
                raise ValueError(f"{path.name}: missing rendered anchor for {title}")
            identifier = f"{path.stem.lower()}/{anchor}"
            if identifier in projects:
                raise ValueError(f"Duplicate feed project ID {identifier}")
            status, (activity, adoption, maturity, relevance, participation) = project_labels(path, title, body)
            links = upstream_links(body)
            stars, release = repository_snapshot(body, links)
            release = verified_release(path, title, body) or release
            projects[identifier] = {
                "id": identifier, "category": category, "name": name, "role": heading,
                "status": status, "activity": activity, "adoption": adoption, "maturity": maturity,
                "relevance": relevance, "participation": participation,
                "evidence_url": f"{page_url}#{anchor}", "upstream_urls": links,
                "github_stars": stars, "latest_release": release,
            }

    if len(projects) != total:
        raise ValueError(f"Expected {total} feed projects, got {len(projects)}")
    reviewed = re.search(r"^Inventory review: (\d{4}-\d\d-\d\d)$", dashboard, re.M)
    if not reviewed:
        raise ValueError("Missing dated inventory review")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, encoding="utf-8").strip()
    dirty = subprocess.run(["git", "diff", "--quiet", "HEAD", "--",
                            *(path.relative_to(ROOT).as_posix() for path in files)], cwd=ROOT)
    if dirty.returncode not in (0, 1):
        raise ValueError("Cannot verify source revision for the inventory feed")
    source_hash = hashlib.sha256()
    for path in sorted(files):
        digest = hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
        source_hash.update(f"{path.name} {digest}\n".encode("utf-8"))
    payload = {
        "schema_version": 1, "reviewed_on": reviewed[1], "entry_count": total,
        "source": {"repository": SOURCE_REPO, "revision": None if dirty.returncode else revision,
                   "inventory_sha256": source_hash.hexdigest(), "url": f"{PUBLIC_SITE}ED2K-PROJECT-INVENTORY/"},
        "categories": sorted(categories, key=lambda category: category["id"]),
        "projects": [projects[identifier] for identifier in sorted(projects)],
    }
    output = directory / "feed-v1.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Exported {total} eD2K inventory entries to {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true", help="Write recomputed counts to the dashboard")
    parser.add_argument("--baseline", metavar="REF", help="Check that all detail headings from this Git ref remain")
    parser.add_argument("--site-dir", type=Path, help="Export v1 JSON into this already rendered MkDocs site")
    args = parser.parse_args()
    current = DASHBOARD.read_text(encoding="utf-8")
    try:
        expected, total, categories = derive_dashboard(current, args.baseline)
        if expected != current:
            if not args.update:
                raise ValueError("Inventory counts are stale. Run python scripts/ed2k-inventory-check.py --update")
            DASHBOARD.write_text(expected, encoding="utf-8", newline="\n")
        if args.site_dir:
            export_inventory(args.site_dir, expected, total)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
    print(f"Checked {total} detailed eD2K inventory entries across {categories} categories")


if __name__ == "__main__":
    main()
