---
id: RUST-BUG-228
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/459
title: Apply the sharing gate to standalone legacy AICH root requests
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/459. This local document owns the durable engineering specification and evidence.

# RUST-BUG-228 - Apply the sharing gate to standalone legacy AICH root requests

A legacy AICH root request can look up a pending multipart link job before the file
is share-ready. Stock looks up the hash in shared files.

## Acceptance

Prove silence for an unshared link job, success for a completed shared file, and the
actual partial-share boundary. Preserve solicited recovery scope. Related to #250
and #374.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
