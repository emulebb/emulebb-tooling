---
id: RUST-BUG-224
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/455
title: Use stock part geometry in version-4 eD2K UDP reasks
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/455. This local document owns the durable engineering specification and evidence.

# RUST-BUG-224 - Use stock part geometry in version-4 eD2K UDP reasks

Rust advertises the physical piece count while stock declares an extra virtual part
at exact ED2K part boundaries.

## Acceptance

Cover direct and buddy-relayed reasks at exact two- and eight-part boundaries.
Verify stock bitmap widths and align nonzero complete-source counts and ACK ranks.
Related to #440 and #447.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
