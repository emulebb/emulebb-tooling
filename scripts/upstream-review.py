#!/usr/bin/env python3
"""Review public client and server changes without modifying reference checkouts."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
OFFICIAL = {"amule": "amule-org/amule", "ed2k-server": "andrey23127/ed2k-server"}
CODE_ONLY = {
    "njmule": "njMule/njMule",
    "ember": "untaimed18/Ember-P2P",
    "emule-qt": "ModderMule/emule-qt",
    "enode-go": "ModderMule/eNode-go",
    "libtorrent": "arvidn/libtorrent",
}
SOURCES = OFFICIAL | CODE_ONLY
READ_ERRORS = (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.TimeoutExpired)
SCHEMA = "emulebb.upstream-review/1"
DECISIONS = ("adopt", "investigate", "defer", "reject")
PROTOCOL = re.compile(
    r"\b(?:ed2k|kad(?:emlia)?|interop\w*|negotiat\w*|protocol\w*|opcodes?|packets?|wire|capabilit\w*|"
    r"source exchange|sx2|hello(?:answer)?|offerfiles\w*|largefiles|obfuscat\w*|udp|tcp|utp|quic|"
    r"ipv[46]|nat(?:t|[- ]t| traversal)?|rendezvous|buddy|callbacks?|reconnect\w*|server login|"
    r"upnp|igdv?2?|pcp|nat[- ]?pmp|hairpin\w*|cgnat|highid|lowid|recheckfirewall|port mappings?)\b", re.I)
RELATED = re.compile(r"\b(?:search|sources?|servers?|peers?|transfers?|uploads?|downloads?|queue|hashing)\b", re.I)


def direct(path: Path) -> Path:
    """Reject redirected roots and intermediate links before reading or writing evidence."""
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError(f"Expected a direct absolute path: {path}")
    return path


def output_root() -> Path:
    """Check both inherited roots before opening any state."""
    source = direct(Path(os.environ.get("EMULEBB_WORKSPACE_ROOT", "")))
    output = direct(Path(os.environ.get("EMULEBB_WORKSPACE_OUTPUT_ROOT", "")))
    if (not ROOT.is_relative_to(source) or not output.is_dir() or output.is_relative_to(source)
            or source.is_relative_to(output)):
        raise ValueError("Expected this Tooling checkout under the workspace and a separate output root")
    return output


def revision(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("Expected an exact Git commit")
    return value


def api(repo: str, path: str, scratch: Path):
    """Read public metadata through the operator's CLI. Never store headers or raw responses."""
    env = dict(os.environ, TEMP=str(scratch), TMP=str(scratch), TMPDIR=str(scratch))
    result = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET",
                             f"repos/{repo}{path}"], capture_output=True, env=env, timeout=60)
    if result.returncode:
        raise RuntimeError(f"GitHub metadata unavailable for {repo}{path}. Check gh authentication and rate limits.")
    return json.loads(result.stdout)


def pages(read, endpoint: str, since: str = ""):
    """Page through all open items or the updated portion of a descending closed list."""
    page = 1
    while True:
        separator = "&" if "?" in endpoint else "?"
        rows = read(f"{endpoint}{separator}per_page=100&page={page}")
        if not isinstance(rows, list):
            raise ValueError("Expected a GitHub list response")
        for row in rows:
            if since and row["updated_at"] < since:
                return
            yield row
        if len(rows) < 100:
            return
        page += 1


def staged(output: Path, name: str, tip: str, *, linux: bool = False, only: str | None = None) -> dict:
    """Check Builder's paired aMule or managed server receipt and exact staged bytes."""
    if name not in OFFICIAL:
        raise ValueError("Only official references have staged binaries")
    server = name == "ed2k-server"
    root = output / "tools" / ("amule-linux" if linux else name)
    if only:
        if not linux or server or only not in ("quic", "utp"):
            raise ValueError("Invalid transport-specific reference")
        root /= f"{only}-only"
    receipt = root / ("build-receipt.json" if server else "bin/amule-build.json")
    result = {"receipt": receipt.relative_to(output).as_posix(), "status": "invalid"}
    expected_url = f"https://github.com/{SOURCES[name]}.git"
    try:
        if not direct(receipt).exists():
            return {**result, "status": "missing"}
        data = json.loads(receipt.read_text(encoding="utf-8"))
        if server:
            source = revision(data["sourceRevision"])
            revision(data["builderRevision"])
            if (data["schema"] != "emulebb.ed2k-server-managed-build/1"
                    or data["sourceUrl"] != expected_url or data["upstreamUrl"] != expected_url
                    or data["upstreamTip"] != source or data["target"] != "x86_64-unknown-linux-gnu"
                    or data["binary"] != "bin/ed2k-server"):
                return result
            hashes = {"ed2k-server": data["sha256"]}
        else:
            source = revision(data["revision"])
            if (data["schema"] != "emulebb.amule-build/1" or data["source_url"] != expected_url
                    or data.get("singleTransport") != only
                    or data["target"] != ("x86_64-unknown-linux-musl" if linux else "x86_64-pc-windows-gnu")):
                return result
            names = ["amuled", "amulecmd"] if linux else ["amuled.exe", "amulecmd.exe"]
            if not linux and ("amule.exe" in data["binaries"] or (root / "bin/amule.exe").exists()):
                names.append("amule.exe")
            hashes = {item: data["binaries"][item] for item in names}
        for binary, digest in hashes.items():
            with direct(root / "bin" / binary).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    return result
        return {**result, "status": "current" if tip == source else "stale", "revision": source,
                "target": data["target"], "sha256": hashes}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return result


def snapshot(name: str, output: Path, read, previous: dict, since: str) -> tuple[dict, dict]:
    """Compare immutable revisions and collect proposals separately from released changes."""
    repo = SOURCES[name]
    base = f"https://github.com/{repo}"
    metadata = read("")
    if metadata["full_name"] != repo or metadata["private"] is not False:
        raise ValueError(f"Expected public upstream {repo}")
    branch = metadata["default_branch"]
    code_only = name in CODE_ONLY
    heads = {} if code_only else {row["name"]: revision(row["commit"]["sha"]) for row in pages(read, "/branches")}
    ref = quote(branch if code_only else heads[branch], safe="")
    history = read(f"/commits?sha={ref}&per_page=20")
    if not isinstance(history, list) or not 1 <= len(history) <= 20:
        raise ValueError("Expected recent default branch commits")
    recent = []
    for row in history:
        sha = revision(row["sha"])
        message = row["commit"]["message"]
        if not isinstance(message, str):
            raise ValueError("Expected commit text")
        recent.append({"revision": sha, "title": message.partition("\n")[0][:180], "url": f"{base}/commit/{sha}"})
    tip = recent[0]["revision"]
    if not code_only and tip != heads[branch]:
        raise ValueError("Default branch and requested commit differ")
    stages = [] if code_only else [staged(output, name, tip)]
    if name == "amule" and os.path.lexists(output / "tools/amule-linux"):
        stages.append(staged(output, name, tip, linux=True))
        for only in ("quic", "utp"):
            if os.path.lexists(output / f"tools/amule-linux/{only}-only"):
                stages.append(staged(output, name, tip, linux=True, only=only))
    candidates = {}

    def add(key, **fields):
        fingerprint = hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()[:16]
        candidates[f"{name}:{key}"] = {**fields, "observation": fingerprint}

    add("default", status="default", revision=tip, url=f"{base}/commit/{tip}")
    for ref, head in heads.items():
        if ref != branch:
            add(f"branch:{ref}", status="branch", revision=head, url=f"{base}/compare/{tip}...{head}")
    # WHY: GitHub can publish only prereleases or no releases. Never promote a tag to stable.
    release = None
    for row in (() if code_only else pages(read, "/releases")):
        if row["draft"]:
            continue
        tag = quote(row["tag_name"], safe="")
        head = revision(read(f"/commits/refs%2Ftags%2F{tag}")["sha"])
        kind = "prerelease" if row["prerelease"] else "release"
        add(f"{kind}:{tag}", status=kind, revision=head, url=f"{base}/releases/tag/{tag}")
        if not row["prerelease"]:
            release = {"tag": row["tag_name"], "revision": head, "published": row["published_at"]}
            break
    comparisons = {}
    bases = {"release": release and release["revision"], "previous": previous.get("tip"),
             "reviewed": previous.get("reviewed")}
    for stage in stages:
        if "revision" in stage:
            bases[stage["receipt"]] = stage["revision"]
    for label, start in bases.items():
        if start:
            comparisons.setdefault(revision(start), {"from": [], "url": f"{base}/compare/{start}...{tip}"})["from"].append(label)
    for start, entry in comparisons.items():
        if start == tip:
            entry.update(status="identical", ahead=0, behind=0)
        elif code_only:
            entry.update(status="link-only")
        else:
            result = read(f"/compare/{start}...{tip}?per_page=1")
            entry.update(status=result["status"], ahead=result["ahead_by"], behind=result["behind_by"])
    for kind in ("pulls", "issues"):
        for state in ("open", "closed"):
            endpoint = f"/{kind}?state={state}&sort=updated&direction=desc"
            # Code references sample one recent page per state. Keep full official coverage.
            feed = pages(read, endpoint, since if state == "closed" else "")
            for row in islice(feed, 100 if code_only else None):
                if kind == "issues" and "pull_request" in row:
                    continue
                number = int(row["number"])
                details = {"title": row["title"], "updated": row["updated_at"], "status": row["state"]}
                if kind == "pulls":
                    details.update(revision=revision(row["head"]["sha"]), head=row["head"]["label"],
                                   draft=row["draft"], url=f"{base}/pull/{number}")
                    if row["merged_at"]:
                        details.update(status="merged", merge=row["merge_commit_sha"])
                else:
                    details.update(url=f"{base}/issues/{number}")
                add(f"{kind}:{number}", **details)
    return ({"repository": repo, "branch": branch, "tip": tip, "release": release, "stages": stages,
             "role": "code-only" if code_only else "official", "recentCommits": recent,
             "reviewed": previous.get("reviewed"), "comparisons": comparisons}, candidates)


def refresh(state: dict, output: Path, scratch: Path, now: datetime) -> None:
    """Publish official sources together. Keep the last good code references on a partial refresh."""
    observed = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    cutoff = (now - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    sources, candidates = {}, {}
    for name, repo in SOURCES.items():
        previous = state.get("sources", {}).get(name, {})
        since = min(cutoff, previous.get("observedAt", state.get("observedAt")) or cutoff)
        try:
            source, rows = snapshot(name, output, lambda path: api(repo, path, scratch), previous, since)
            sources[name] = {**source, "observedAt": observed}
            candidates.update(rows)
        except READ_ERRORS as exc:
            if name in OFFICIAL:
                raise
            # WHY: A partial refresh must never present retained evidence as a new observation.
            sources[name] = {"repository": repo, "role": "code-only", "stages": [], "observedAt": None,
                             "tip": None, **previous, "refreshError": type(exc).__name__}
            candidates.update((key, row) for key, row in state.get("candidates", {}).items()
                              if key.startswith(f"{name}:"))
    # Preserve unreviewed closed proposals when they age out of the rolling feed.
    for key in state.get("pending", []):
        prior = state["candidates"][key]
        if prior["status"] in {"closed", "merged"}:
            candidates.setdefault(key, prior)
    state.update(sources=sources, candidates=candidates, observedAt=observed)


def triage(state: dict, limit: int, offset: int = 0, source: str | None = None) -> dict:
    """Rank pending changes without filtering out unrecognized or unrelated topics."""
    rows = []
    for key in state["pending"]:
        if source and key.split(":")[0] != source:
            continue
        row = state["candidates"][key]
        text = " ".join((key.partition(":")[2], row.get("title") or "", row.get("head") or "")).replace("_", " ")
        if row["status"] in {"default", "release", "prerelease"}:
            priority = "baseline"
        elif PROTOCOL.search(text):
            priority = "protocol"
        elif RELATED.search(text):
            priority = "related"
        else:
            priority = "other"
        rows.append({"candidate": key, "priority": priority, **row})
    # WHY: a stable tie-breaker preserves paging across atomic JSON rewrites.
    rows.sort(key=lambda row: row["candidate"])
    rows.sort(key=lambda row: row.get("updated", ""), reverse=True)
    rows.sort(key=lambda row: (("baseline", "protocol", "related", "other").index(row["priority"]),
                               row["status"] == "closed"))
    selected = state["sources"].get(source, {})
    stale = {key: state["sources"].get(key, {}).get("observedAt") for key in CODE_ONLY
             if key not in state["sources"] or "refreshError" in state["sources"][key]}
    report = {"observedAt": stale.get(source, state["observedAt"]), "staleSources": stale,
              "pending": len(rows), "offset": offset, "items": rows[offset:offset + limit]}
    if source:
        report.update(role=selected.get("role"), recentCommits=selected.get("recentCommits", []))
    return report


def decide(state: dict, args, now: datetime) -> None:
    """Bind one human decision to the exact reviewed observation, including a PR's head."""
    if state.get("sources", {}).get(args.decide.partition(":")[0], {}).get("refreshError"):
        raise ValueError("Stale reference. Refresh the source before recording a decision.")
    candidate = state.get("candidates", {}).get(args.decide)
    if not candidate or candidate["observation"] != args.observation:
        raise ValueError("Unknown or changed candidate. Review the latest observation first.")
    if args.decision not in DECISIONS or not args.reason.strip() or not args.proof.strip():
        raise ValueError("A decision, reason and required or completed proof are mandatory")
    if args.issue or args.decision == "adopt":
        if not re.fullmatch(r"https://github.com/emulebb/(emulebb-rust|emulebb-build-tests)/issues/[1-9]\d*", args.issue):
            raise ValueError("Adoption requires the owning Rust or harness issue URL")
    state["decisions"].append({"candidate": args.decide, "evidence": candidate, "decision": args.decision,
                               "reason": args.reason, "proof": args.proof, "issue": args.issue,
                               "at": now.isoformat()})
    if args.decide.endswith(":default") and candidate["status"] == "default":
        state["sources"][args.decide.split(":")[0]]["reviewed"] = candidate["revision"]


def publish(staged: Path, target: Path) -> None:
    """Keep the operator's report permissions across elevated and scheduled updates."""
    if target.exists():
        if target.stat().st_nlink != 1:
            raise ValueError("Shared review report")
        if os.name == "nt":
            # A file moved out of a private elevated TemporaryDirectory inherits
            # an administrator-only ACL. ReplaceFileW retains the destination ACL.
            import ctypes
            from ctypes import wintypes
            replace = ctypes.WinDLL("kernel32", use_last_error=True).ReplaceFileW
            replace.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.LPCWSTR,
                                wintypes.DWORD, wintypes.LPVOID, wintypes.LPVOID]
            replace.restype = wintypes.BOOL
            if not replace(str(target), str(staged), None, 0, None, None):
                raise ctypes.WinError(ctypes.get_last_error())
            return
    staged.replace(target)


@contextmanager
def writer_guard(target: Path):
    """Serialize refresh and decision writers, including across process termination."""
    lock = target.with_suffix(".lock")
    # WHY: a killed writer cannot run finally. Let the kernel release ownership
    # and preserve unexpected lock files left by an earlier implementation.
    if os.name == "nt":
        with open(lock, "xb", opener=lambda path, flags: os.open(path, flags | os.O_TEMPORARY)):
            yield
        return
    import fcntl
    fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if os.path.lexists(lock):
            raise FileExistsError(lock)
        yield
    finally:
        os.close(fd)


def update(output: Path, args, now: datetime) -> Path:
    """Serialize writers and atomically replace a complete report on the output volume."""
    target = direct(output / "reports/upstream-review/review.json")
    scratch = direct(output / "tmp")
    target.parent.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(exist_ok=True)
    with writer_guard(target):
        with TemporaryDirectory(prefix="upstream-review-", dir=scratch) as temp:
            state = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {"schema": SCHEMA, "decisions": []}
            if state["schema"] != SCHEMA or not isinstance(state["decisions"], list):
                raise ValueError("Unrecognized review state")
            if args.decide:
                decide(state, args, now)
            else:
                refresh(state, output, Path(temp), now)
            decided = {(row["candidate"], row["evidence"]["observation"]) for row in state["decisions"]}
            state["pending"] = [key for key, row in state["candidates"].items() if (key, row["observation"]) not in decided]
            staged_report = Path(temp) / "review.json"
            staged_report.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            publish(staged_report, direct(target))
            for name, source in state["sources"].items():
                statuses = ", ".join(f"{row['receipt']} {row['status']}" for row in source["stages"])
                if source.get("refreshError"):
                    print(f"WARNING {name} stale code-only reference ({source['refreshError']}), "
                          f"last observation {source['observedAt'] or 'unavailable'}", file=sys.stderr)
                else:
                    print(f"{name} {source['tip']}  {statuses or 'code-only'}")
            print(f"{len(state['pending'])} observations pending review in {target}")
            return target


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--triage", type=int, metavar="LIMIT", help="Read a ranked page from the existing report")
    parser.add_argument("--source", choices=tuple(SOURCES))
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--decide", metavar="CANDIDATE")
    parser.add_argument("--observation")
    parser.add_argument("--decision", choices=DECISIONS)
    for field in ("reason", "proof", "issue"):
        parser.add_argument("--" + field, default="")
    args = parser.parse_args(argv)
    if not args.decide and any((args.observation, args.decision, args.reason, args.proof, args.issue)):
        parser.error("Decision fields require --decide")
    if args.triage is None and (args.source or args.offset):
        parser.error("--source and --offset require --triage")
    try:
        output = output_root()
        if args.triage is not None:
            if args.decide or not 1 <= args.triage <= 100 or args.offset < 0:
                parser.error("Triage is read-only. Use a limit of 1 to 100 and a non-negative offset.")
            target = direct(output / "reports/upstream-review/review.json")
            state = json.loads(target.read_text(encoding="utf-8"))
            print(json.dumps(triage(state, args.triage, args.offset, args.source), indent=2))
        else:
            update(output, args, datetime.now(timezone.utc))
    except READ_ERRORS as exc:
        print(f"Upstream review failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
