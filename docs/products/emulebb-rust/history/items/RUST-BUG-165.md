---
id: RUST-BUG-165
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/249
title: Require trusted AICH and MD4 agreement during download verification
status: DONE
priority: Major
category: bug
labels: [rust, aich, integrity, parity, downloads]
milestone: rust-v0.1.0-beta.3
created: 2026-11-07
source: Operator-approved AICH and physical-drive I/O review
---

# RUST-BUG-165 - Require trusted AICH and MD4 agreement during download verification

## Closure

Part verification, salvage, recheck and completion require mandatory eD2K
MD4 and agreement with available trusted AICH evidence. A known part-level
disagreement preserves unaffected verified parts. A trusted master conflict
without part-level localization retains a bounded conflict state. Optional
untrusted evidence leaves the MD4 decision intact. One sequential payload
pass computes both digests during final verification.

The verification fix landed in [PR #401](https://github.com/emulebb/emulebb-rust/pull/401)
and shipped in the [November 30 nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).
Release-source tests exercised trusted conflicts, optional-cache failure
and restart, and the read count. [Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655)

## Additional evidence

- Interrupting between the SQLite recovery-cache commit and completion
  publication preserves the cache and the pending completion state on
  reopen. Resume completes the transfer with the retained recovery data.
- Reference goldens for 4,300,144,645 bytes verify the final part beyond
  the 32-bit boundary. The fixture checks agreement and independent
  MD4 and AICH disagreements using bounded final-part data.
- Both regressions passed on Windows and native Linux x64 musl at Rust
  `de57f5af`. [Regression commit](https://github.com/emulebb/emulebb-rust/commit/7e9739e9)

[Issue #249 closure](https://github.com/emulebb/emulebb-rust/issues/249#issuecomment-7309452347)

The [original specification](https://github.com/emulebb/emulebb-tooling/blob/904b0343483d60b1b6ed8e2a88c8d15c505e1cd0/docs/products/emulebb-rust/active/items/RUST-BUG-165.md)
retains the original design and acceptance criteria.
