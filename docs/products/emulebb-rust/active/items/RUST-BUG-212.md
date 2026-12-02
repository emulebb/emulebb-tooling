---
id: RUST-BUG-212
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/442
title: Keep canonical eD2K server identity across TCP transports
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/442. This local document owns the durable engineering specification and evidence.

# RUST-BUG-212 - Keep canonical eD2K server identity across TCP transports

Associate login feedback, server metadata, and learned TCP crypt capability with the configured server rather than its physical connection port.

## Acceptance

Prove one directory entry with distinct clear and obfuscated ports, a reconnect using the learned capability, and the applicable source request form.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
