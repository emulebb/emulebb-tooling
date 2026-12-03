---
id: RUST-BUG-206
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/436
title: Exclude stale contacts from Kad routing replies
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/436. This local document owns the durable engineering specification and evidence.

# RUST-BUG-206 - Exclude stale contacts from Kad routing replies

The incoming Kad lookup path tests a creation-age grade that never exceeds two. Stock tests the maintained liveness grade, which increases as probes go unanswered.

## Acceptance

Prove that a verified grade-2 contact appears, a verified grade-3 contact is withheld, and a validated refresh restores eligibility. Keep the behavior of other traversal consumers unless the same stock rule applies.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic parity coverage and
[RUST-CI-006](RUST-CI-006.md) for candidate interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
