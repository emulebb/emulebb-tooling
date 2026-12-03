---
id: RUST-CI-033
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/267
title: Preserve native build scripts in Dependabot fuzz updates
status: DONE
priority: Major
category: ci
labels: [rust, ci, dependencies, fuzz, native]
milestone: rust-v0.1.0-beta.3
created: 2026-11-09
source: Dependabot fuzz update run 42649427662 and verified offline Cargo reproduction
---

# RUST-CI-033 - Preserve native build scripts in Dependabot fuzz updates

## Closure

Both native sys manifests explicitly declare their existing `build.rs`.
The declarations let Cargo resolve the isolated `fuzz` workspace when
Dependabot reconstructs the native path dependencies with their `links`
values and source stubs. The existing production scripts and native library
identities are preserved. [Merged PR #303](https://github.com/emulebb/emulebb-rust/pull/303)

## Evidence

- The regressions reproduced implicit build-script discovery failure, then
  resolved Cargo metadata and lockfiles for both explicit declarations.
  The actual fuzz manifest resolved with Cargo metadata in offline locked
  mode. The fix landed at `15020b76` after required checks passed.
  [Failed updater run](https://github.com/emulebb/emulebb-rust/actions/runs/42649427662)
- A post-merge hosted `/fuzz` run succeeded on main `0840e900` and produced
  the 11-dependency update. [Recovered updater](https://github.com/emulebb/emulebb-rust/actions/runs/43804103898)
  · [Generated PR #338](https://github.com/emulebb/emulebb-rust/pull/338)
- A second hosted `/fuzz` run succeeded on main `ab3ba9ae` and produced
  a two-dependency update. [Later updater run](https://github.com/emulebb/emulebb-rust/actions/runs/46530182813)
  · [Generated PR #424](https://github.com/emulebb/emulebb-rust/pull/424)

The dependency updates have their own review and qualification.
[Issue #267 closure](https://github.com/emulebb/emulebb-rust/issues/267#issuecomment-7310874904)

The [original specification](https://github.com/emulebb/emulebb-tooling/blob/904b0343483d60b1b6ed8e2a88c8d15c505e1cd0/docs/products/emulebb-rust/active/items/RUST-CI-033.md)
retains the original reproduction and acceptance criteria.
