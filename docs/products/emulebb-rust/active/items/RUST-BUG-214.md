---
id: RUST-BUG-214
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/444
title: Honor Kad HELLO verification and reply envelopes
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/444. This local document owns the durable engineering specification and evidence.

# RUST-BUG-214 - Honor Kad HELLO verification and reply envelopes

Introduce explicit reply routing when the live packet provides port and key evidence. Preserve validation and negotiated version gates.

## Acceptance

Cover HELLO and ACK, the advertised return port, verified-contact promotion, legacy and current versions, and each stock reply family using current packet evidence.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
