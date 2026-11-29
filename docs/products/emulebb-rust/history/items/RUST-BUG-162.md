---
id: RUST-BUG-162
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/246
title: Bound profile archive fields before allocating import buffers
status: DONE
priority: Minor
category: bug
labels: [rust, persistence, imports, robustness]
milestone: post-beta-polish
created: 2026-11-07
source: Operator-approved stock profile import branch review, finding 6
---

# RUST-BUG-162 - Bound profile archive fields before allocating import buffers

## Closure

Completed in Rust main `cdc6410c`. The engineering specification and earlier
evidence remain in the [archived revision](https://github.com/emulebb/emulebb-tooling/blob/605548caff29d8f89d74e161a9dc673440d6b985/docs/products/emulebb-rust/active/items/RUST-BUG-162.md).

[Issue #246](https://github.com/emulebb/emulebb-rust/issues/246) · [Rust PR #408](https://github.com/emulebb/emulebb-rust/pull/408)
