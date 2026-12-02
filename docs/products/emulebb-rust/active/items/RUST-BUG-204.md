---
id: RUST-BUG-204
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/434
title: Advertise the peer TCP port in Kad bootstrap replies
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/434. This local document owns the durable engineering specification and evidence.

# RUST-BUG-204 - Advertise the peer TCP port in Kad bootstrap replies

Rust populates the responder TCP field with the Kad UDP bind port. Stock eMule 0.72a sends its peer TCP port and stores the field from incoming replies.

## Acceptance

Use the current peer TCP advertisement policy. Prove the wire field with distinct TCP and UDP ports, then with translated TCP mapping. Correct the swarm fixture so it independently checks the published port.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic parity coverage and
[RUST-CI-006](RUST-CI-006.md) for candidate interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
