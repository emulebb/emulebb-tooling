---
id: RUST-BUG-209
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/439
title: Require verification before crediting a pinned eD2K identity
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/439. This local document owns the durable engineering specification and evidence.

# RUST-BUG-209 - Require verification before crediting a pinned eD2K identity

Apply the persisted identity binding to accrual in both transfer directions.

## Acceptance

Verify key continuity across restart, the first successful verdict, and neutral handling before verification. Preserve genuine unpinned legacy peers and independent payload accounting.

Retain verified and unverified tallies separately until the batch commits.
Apply the persisted key binding within the same SQLite credit transaction.
This includes legacy deltas parked before a separate connection pins the key.
Keep unidentified sessions at the neutral queue score and preserve
independent per-file accounting. An absent eD2K user hash earns no credit.
An unpinned legacy peer that advertises no SecureIdent can accrue transfer
totals while keeping the neutral queue multiplier. Stock eMule can use that
legacy peer's totals for scoring. Keep Rust's verified-identity rule for queue
bonuses and verify the accrual and scoring outcomes separately.

Windows Builder passed 18 runtime credit tests and four metadata tests.
The restart fixture preserves the binding, rejects legacy deltas for the
pinned peer, credits the verified and unpinned peers, and applies file
accounting in the same transaction.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
