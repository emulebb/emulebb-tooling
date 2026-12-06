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
milestone: client-usability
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
selection, fixed IDs under reordering, and shared intent. The production
WebUI queue guard keys by hash. A second selected result with the same hash
but different size or AICH can be reported as already queued before the
daemon evaluates that result's claims. Exercise the production queue path
and preserve native admission and per-result outcomes. Keep broad desktop
and phone qualification after the unattended seeding checkpoint.
[Merged queue guard](https://github.com/emulebb/emulebb-rust/blob/66932609fbe75b4f4cfb78c3f9e0d6ef8d60e06e/webui/src/app.tsx#L267)
