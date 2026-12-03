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
- [x] Report queued, existing, locally recorded and stale outcomes per result. Keep redownload an explicit single-result action.
