---
id: RUST-BUG-226
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/457
title: Activate an eD2K login while another server awaits DNS
status: IN_PROGRESS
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

## Branch verification

Rust `759eb175` polls pending DNS alongside the active login attempts. The
lookup occupies an attempt slot. A completed login can win while the
other lookup is pending, and selecting it drops the losing future before
activation. Plan changes, explicit reconnects and shutdown also retire
the pending lookup. The Safe Connect and directed selection limits are
covered by the existing regression.

All 307 managed Windows eD2K server tests passed. The new fixture withholds
a second DNS result, waits until that lookup has started, then allows the
first server to log in over a local socket. It observes the activated
server and confirms the losing lookup was dropped. Native stock and aMule
qualification remains open.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
