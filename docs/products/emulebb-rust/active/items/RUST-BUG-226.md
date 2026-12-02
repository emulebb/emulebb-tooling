---
id: RUST-BUG-226
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/457
title: Activate an eD2K login while another server awaits DNS
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/457. This local document owns the durable engineering specification and evidence.

# RUST-BUG-226 - Activate an eD2K login while another server awaits DNS

The automatic parallel selector can await a second hostname before activating an
already logged-in first attempt.

## Acceptance

Use a controlled delayed resolver and immediate login. Activate the winner promptly,
retire the competing lookup and preserve selection changes and Safe Connect slot
limits. Related to #382.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
