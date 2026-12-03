---
id: RUST-BUG-232
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/463
title: Keep peer TCP sessions open after an invalid packed frame
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule 0.72a and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/463. This local document owns the durable engineering specification and evidence.

# RUST-BUG-232 - Keep peer TCP sessions open after an invalid packed frame

Stock eMule discards a complete bounded packed peer frame when decompression fails. Rust propagates the decode error and ends the stream. The Rust server lane already skips this class of frame.

[Rust peer transport](https://github.com/emulebb/emulebb-rust/blob/146f6260/crates/emulebb-ed2k/src/ed2k_tcp/transport.rs#L500) · Stock eMule 0.72a `ac3d52e`, `ListenSocket.cpp:1743`.

## Acceptance

On established clear and obfuscated peer streams, an invalid bounded packed frame followed by a valid frame leaves the stream synchronized and processes the valid frame. Preserve fatal framing and truncation errors and the separate behavior of compressed file parts.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and official aMule qualification.
This parallel Client item is outside the Beta 3 release gate.
