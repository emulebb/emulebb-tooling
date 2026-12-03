---
id: RUST-BUG-234
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/465
title: Use stock eD2K peer credit units for compressed transfers
status: OPEN
priority: Minor
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule 0.72a and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/465. This local document owns the durable engineering specification and evidence.

# RUST-BUG-234 - Use stock eD2K peer credit units for compressed transfers

Stock credits transferred file data, including the transferred size of compressed data. Rust's compressed credit paths use logical file bytes, which can change the credit ratio and queue position.

[Rust download accounting](https://github.com/emulebb/emulebb-rust/blob/146f6260/crates/emulebb-ed2k/src/ed2k_tcp/download/blocks.rs#L135) · Stock eMule 0.72a `ac3d52e`, `DownloadClient.cpp:972` and `UploadClient.cpp:425`.

## Acceptance

Compare both directions with clear and compressed encodings of the same accepted data. Apply stock credit units while preserving verified progress, logical library totals and the pinned identity policy in #439. Keep transport headers outside credited file data.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and official aMule qualification.
This parallel Client item is outside the Beta 3 release gate.
