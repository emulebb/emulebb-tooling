---
id: RUST-FEAT-159
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/428
title: Queue selected search results together
status: OPEN
priority: Minor
category: feature
labels: [rust, enhancement]
milestone: ""
created: 2026-12-01
source: eMuleAI search review and operator scope
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/428. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-159 - Queue selected search results together

## Summary

Let the operator queue an explicit selection in desktop search. Submit exact search and result IDs through the existing download endpoint so each result retains its provenance and source hints.

## Acceptance Criteria

- [x] Respect a bounded selection, a single category and start intent, and the existing current-page action.
- [x] Preserve the selection across result reorder. Keep the submitted IDs fixed until the batch finishes.
- [ ] Report queued, existing, locally recorded, stale and failed outcomes per exact result. Keep redownload an explicit single-result action.

## Current checkpoint

[PR #486](https://github.com/emulebb/emulebb-rust/pull/486) landed the bounded
selection, fixed IDs under reordering, and shared intent. Its original queue
guard keyed by hash and could suppress a same-hash result with a conflicting
size or AICH before daemon admission.

Rust `4f909a41` tracks queue state by exact session and result IDs on desktop
and mobile. Six focused SearchView tests passed with mocked REST responses.
They exercise the production queue tracker, including same-hash admission,
conflicting claims, an existing download, a stale result, locally recorded
content, and an exact-ID retry after a lost response. TypeScript checks
passed. Desktop and phone qualification with the daemon remains open.

### Native Search claim admission

Rust `82343598` carries the selected result's advertised AICH root
through the SQLite admission transaction. It checks the root against
accepted content and the active job, while only an explicit operator
file link can supply the initial job root at admission. The same
compatibility check gates the active download ID shown in Search.

The Windows router fixture checks equal-size conflicts, a matching
duplicate that returns the existing ID, and a new Search download whose
AICH root and provenance remain unset. The OpenAPI route check passed
with Tooling `48887f00` pinned in Rust `5afe073f`.

### Current Search state

Rust `cd1fe06c` tracks unsettled exact-result submissions in the browser.
The daemon's current `local.downloadId` controls row availability on
desktop and mobile. Batch receipts retain their individual outcomes.
A remote removal can make the same result actionable again.

Rust `7ca2c0de` removes cached data for a Search whose header returns
HTTP 404, even if a parallel result read completed. A delayed deletion
updates only the deleted session. A bulk clear requests fresh server
state and preserves a newly created session. TypeScript and all 144
WebUI unit tests passed, including the focused App and Search cases.

## Desktop and phone Search workflow

Exercise session start, stop and removal, local and filename evidence, sorting,
paging, and explicit single or bounded multi-result queueing with category and
paused intent. Cover an expired cursor, row reordering, and mixed outcomes. If
a response is lost, re-read or retry the same session and result IDs, show
queued, already present or failed per item, and keep only actionable failures
selected. Preserve result provenance and the session during recovery.
