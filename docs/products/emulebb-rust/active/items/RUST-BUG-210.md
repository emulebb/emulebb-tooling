---
id: RUST-BUG-210
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/440
title: Honor negotiated eD2K UDP reask version and obfuscation
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/440. This local document owns the durable engineering specification and evidence.

# RUST-BUG-210 - Honor negotiated eD2K UDP reask version and obfuscation

A UDP port does not establish a reask version and the previous TCP transport does not determine UDP encryption.

## Acceptance

Cover versions 1–4, unsupported-version TCP fallback, and a clear TCP startup that negotiates a valid keyed UDP reask.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
