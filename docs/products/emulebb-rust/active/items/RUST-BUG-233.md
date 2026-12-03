---
id: RUST-BUG-233
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/464
title: Ignore unsupported eD2K EXT2 request identifiers without closing peer TCP
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule 0.72a and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/464. This local document owns the durable engineering specification and evidence.

# RUST-BUG-233 - Ignore unsupported eD2K EXT2 request identifiers without closing peer TCP

A well-framed EXT2 request with an unsupported mandatory file identifier can close a Rust peer session. Stock ignores that request and continues reading.

[Rust request handler](https://github.com/emulebb/emulebb-rust/blob/146f6260/crates/emulebb-ed2k/src/ed2k_tcp/listener/session/shared_file.rs#L151) · Stock eMule 0.72a `ac3d52e`, `ListenSocket.cpp:854`.

## Acceptance

Follow a well-framed request with unsupported descriptor flags or absent mandatory MD4 with a valid request on the same socket. Preserve existing framing and truncation errors and the treatment of invalid EXT2 answers and modern hashset requests.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and official aMule qualification.
This parallel Client item is outside the Beta 3 release gate.
