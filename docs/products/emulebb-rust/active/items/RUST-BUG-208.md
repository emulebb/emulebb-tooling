---
id: RUST-BUG-208
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/438
title: Use the helper receiver key for Kad TCP firewall checks
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/438. This local document owns the durable engineering specification and evidence.

# RUST-BUG-208 - Use the helper receiver key for Kad TCP firewall checks

Keep locally derived sender proof separate from the receiver key learned from the remote helper.

## Acceptance

Qualify an obfuscated request through the production driver against an independent helper, then correlate its accepted TCP callback. Keep unsupported and unkeyed helper handling bounded.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
