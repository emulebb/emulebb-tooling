---
id: RUST-BUG-227
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/458
title: Settle Kad keyword publication using complete acknowledgement evidence
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/458. This local document owns the durable engineering specification and evidence.

# RUST-BUG-227 - Settle Kad keyword publication using complete acknowledgement evidence

ACKs from incomplete multi-packet sends can combine into a positive aggregate and
advance every file timestamp even when no contact acknowledged a complete sequence.

## Acceptance

Keep packet/load diagnostics and separate completion from partial aggregate ACKs.
Compare an incomplete mixed-contact batch and a complete sequence. The wire ACK
identifies the keyword target, so this must not claim per-file storage. Related to
#388 and #395.

## Branch verification

Rust `978553f2` requires one contact to acknowledge each request in the
keyword batch before advancing file success timestamps and published totals.
The normalized ACK count, per-packet load samples, and persisted attempt
cadence remain available. Acknowledgement identifies the keyword target.

The managed Windows Kad DHT suite and 79 filtered Core tests passed. The
DHT fixture checks that partial ACKs from different contacts cannot combine
into completion. The Core fixture checks that partial evidence preserves the
previous success timestamp and a complete sequence advances it. Native stock
and official aMule qualification remains open.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
