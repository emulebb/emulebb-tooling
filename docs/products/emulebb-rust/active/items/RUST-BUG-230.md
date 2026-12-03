---
id: RUST-BUG-230
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/462
title: Decode exact Kad keyword result sizes from eight-byte BSOB tags
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule 0.72a and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/462. This local document owns the durable engineering specification and evidence.

# RUST-BUG-230 - Decode exact Kad keyword result sizes from eight-byte BSOB tags

Stock eMule v0.72a accepts an eight-byte TAG_FILESIZE BSOB in a keyword result. Rust at 759eb175 leaves the valid result unsized in this case, which can exclude it under a byte-size filter.

## Acceptance

Send a correlated result with an exact size above 4 GiB and verify the result and filters use that byte count. Seven- and nine-byte values must not be interpreted as exact sizes. Existing integer and split-word forms retain coverage. Use the existing REST size representation.

Related to #29. Use [RUST-CI-031](RUST-CI-031.md) for deterministic
coverage and [RUST-CI-006](RUST-CI-006.md) for current stock and official
aMule qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `e0a88f75` decodes eight-byte Kad keyword result BSOB sizes as
little-endian unsigned values and carries them through the existing
`sizeBytes` field. Seven- and nine-byte BSOB tags supply no size.

All 167 managed Windows Kad DHT tests and 11 focused Core search-query
tests passed. The traversal fixture correlates the reply with its queried
contact and verifies all three tag lengths. The Core fixture checks exact
serialization above 4 GiB, inclusive equality, and both out-of-range
boundaries. Native stock and official aMule qualification remains open.
