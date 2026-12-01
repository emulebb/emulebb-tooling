---
id: RUST-BUG-203
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/404
title: Exclude the connected hostname server from global eD2K keyword search
status: DONE
priority: Major
category: bug
labels: [rust, bug, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-11-27
source: Stock and aMule comparison for Beta 3 readiness
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/404. This local document owns the durable engineering specification and evidence.

# RUST-BUG-203 - Exclude the connected hostname server from global eD2K keyword search

## Closure

Global eD2K keyword search resolves a configured server before comparing
it with the active TCP endpoint. The connected server receives its normal
local TCP search. Other servers retain paced UDP search.

The fix landed in [PR #401](https://github.com/emulebb/emulebb-rust/pull/401) at [`72cfcd94`](https://github.com/emulebb/emulebb-rust/commit/72cfcd94). The strengthened
two-receiver loopback regression landed in
[PR #411](https://github.com/emulebb/emulebb-rust/pull/411) at
[`7d9f655a`](https://github.com/emulebb/emulebb-rust/commit/7d9f655a). Both shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

The release-source regression confirms the resolved hostname endpoint
receives no UDP search while the other configured server receives its
UDP search. [RUST-CI-031](../../active/items/RUST-CI-031.md) owns
deterministic protocol qualification. [Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655) ·
[Stock eMule reference](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/SearchResultsWnd.cpp#L252)

[Issue #404 closure](https://github.com/emulebb/emulebb-rust/issues/404#issuecomment-7307743477)
