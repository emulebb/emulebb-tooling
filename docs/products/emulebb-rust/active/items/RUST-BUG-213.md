---
id: RUST-BUG-213
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/443
title: Honor disabled obfuscation on eD2K server UDP
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/443. This local document owns the durable engineering specification and evidence.

# RUST-BUG-213 - Honor disabled obfuscation on eD2K server UDP

The configured preference must govern server UDP sends even when a same-address server key is cached.

## Acceptance

Prove ordinary status, keyword, and source sends stay clear after restart with a cached key. Verify keyed behavior when enabled and preserve peer and Kad policies.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
