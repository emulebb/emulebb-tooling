---
id: RUST-BUG-207
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/437
title: Retain pre-login metadata from the winning eD2K connection
status: IN_PROGRESS
priority: Minor
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/437. This local document owns the durable engineering specification and evidence.

# RUST-BUG-207 - Retain pre-login metadata from the winning eD2K connection

Parallel login drops server identity and welcome messages before ID assignment, including packets from the eventual winner. Stock processes them while connecting.

## Acceptance

Retain bounded metadata privately and publish only the winner's observations. Test two contenders with distinct pre-login metadata, neither retransmitting after selection. Keep publication and callbacks activation-gated.

Apply earlier identity fields without consuming the first post-login
`offerfiles-v1` advertisement. Keep negotiation, early diagnostics, and
losing-attempt state isolated.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic parity coverage and
[RUST-CI-006](RUST-CI-006.md) for candidate interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
