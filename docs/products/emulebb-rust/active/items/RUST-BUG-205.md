---
id: RUST-BUG-205
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/435
title: Scope restrictive Kad search work to the requested keyword
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/435. This local document owns the durable engineering specification and evidence.

# RUST-BUG-205 - Scope restrictive Kad search work to the requested keyword

The restrictive keyword scan spends its candidate budget on unrelated keys. Stock first selects the requested keyword bucket.

## Acceptance

Use bounded target-keyed lookup and retain query work caps, trust ordering, pagination, and expiry. Include one matching entry beyond 4,096 unrelated entries and a large same-key workload.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic parity coverage and
[RUST-CI-006](RUST-CI-006.md) for candidate interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
