---
id: RUST-FEAT-160
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/429
title: Explain corroborated filename disagreement in search
status: DONE
priority: Minor
category: feature
labels: [rust, enhancement]
milestone: client-usability
created: 2026-12-01
source: eMuleBB MFC and Ember search review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/429. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-160 - Explain corroborated filename disagreement in search

## Summary

Report materially different filename groups in the result details when distinct reporters corroborate each group. Show representative names and retain every result and download action.

## Acceptance Criteria

- [x] Use the first bounded observations page per selection and preserve the advisory across pagination.
- [x] Require two distinct reporting addresses per group and disregard ambiguous reporters.
- [x] Test formatting, aliases, locale tags, cross-script results, repeated reporters and unrelated names. Describe the result as filename disagreement.

## Closure

[PR #486](https://github.com/emulebb/emulebb-rust/pull/486) merged with the
same Git tree as the hosted test merge `66b39fb8`. The details advisory uses
the first 50 observations, requires independent corroboration in each group
and keeps search results and download actions available. The passing WebUI
suite covers ambiguous reporters, positive corroboration and pagination.
[Hosted WebUI receipt](https://github.com/emulebb/emulebb-rust/actions/runs/47262419350/job/144825334485)
