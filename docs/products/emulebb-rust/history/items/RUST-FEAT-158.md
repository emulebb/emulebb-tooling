---
id: RUST-FEAT-158
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/427
title: Surface local file and download evidence in search
status: DONE
priority: Major
category: feature
labels: [rust, enhancement]
milestone: client-usability
created: 2026-12-01
source: eMuleAI search review and operator scope
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/427. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-158 - Surface local file and download evidence in search

## Summary

Expose local evidence before a download is added. A result can have an unfinished job, a verified local copy, a shareable copy, or a successful delivery in history. Verified delivery and explicit removal before delivery each write a terminal job outcome in the accepting transaction. The outcome survives job cleanup and permits normal re-adding.

## Intended Shape

Project the evidence in the existing search result list and detail responses. Look up exact content through indexed reads for the admitted page and use the same identity checks as download admission. Successful delivery comes from job outcomes. Verified content history continues to own persistent integrity evidence. The WebUI shows Previously cancelled on the row when cancellation is the only local evidence displayed. Result details retain the last cancellation when a result is queued again.

## Acceptance Criteria

- [x] Verify fresh-profile creation, both orderings of verified delivery and removal, repeated removal, cleanup, reopen and re-adding.
- [x] Verify independent labels for verified copies, sharing, unfinished jobs and completed history, including an unshared verified copy and conflicting claims.
- [x] Keep point lookups bounded at 100,000 files. Validate actual search result responses against OpenAPI.

## Validation

Rust `d05f7203` with Tooling `ecf212fe` passed the registered Windows daemon and REST/OpenAPI campaign. The metadata and REST suites passed, as did desktop and mobile WebUI tests. The live receipt is `reports/rust-rest-openapi-ci/20261201T040521Z/report.json` under the workspace output root.

## Closure

[PR #486](https://github.com/emulebb/emulebb-rust/pull/486) merged with the
same Git tree as the hosted test merge `66b39fb8`. Hosted tests exercised both
terminal outcome orderings, independent local evidence and bounded indexed
lookup in the SQLite 100,000-entry fixture. The seeded daemon receipt separately
verified successful search page and detail responses. The mixed-load campaign
and full desktop and phone workflow retain their own acceptance.
[Rust tests](https://github.com/emulebb/emulebb-rust/actions/runs/47262419350/job/144825334755) ·
[WebUI tests](https://github.com/emulebb/emulebb-rust/actions/runs/47262419350/job/144825334485) ·
[REST receipt](https://github.com/emulebb/emulebb-rust/actions/runs/47262419350/artifacts/15808134851)
