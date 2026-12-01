---
id: RUST-BUG-199
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/393
title: Preserve bootstrap-only Kad nodes.dat semantics
status: DONE
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
created: 2026-11-26
source: Stock eMule and amule-org aMule nodes.dat review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/393. This document retains the engineering evidence.

# RUST-BUG-199 - Preserve bootstrap-only Kad nodes.dat semantics

## Closure

Version 3, edition 1 `nodes.dat` now requires a nonzero count and exactly
25 bytes per contact. Rust keeps up to 50 nearest eligible distinct UDP
endpoints as process-local bootstrap targets. Import leaves the routing
table and SQLite snapshot unchanged. A successful bootstrap exchange can
learn a responder through normal Kad routing. Ordinary imports still
accept complete record prefixes.

The fix landed in [PR #408](https://github.com/emulebb/emulebb-rust/pull/408) at [`8125c858`](https://github.com/emulebb/emulebb-rust/commit/8125c858) and shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

- Rust regressions cover exact framing, zero contact count, truncation,
  trailing bytes, duplicate endpoints, the 50-endpoint bound, learning a
  responder through a UDP exchange, and reopening unchanged SQLite
  routing state. The [protocol parity catalog](https://github.com/emulebb/emulebb-build-tests/blob/main/manifests/protocol-parity-catalog.json) binds the separate checks under
  `nodes-dat-persistence`. [Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655)
- Source comparison applied the exact, truncated, trailing, and duplicate
  fixture shapes to both pinned readers. Stock eMule and official aMule
  require an exact nonempty frame before processing any records and hold
  bootstrap seeds outside the routing table. Both can retain duplicate
  eligible records at an endpoint. Rust keeps one probe target per
  endpoint. This was a source comparison using the Rust fixture shapes.
  [Stock eMule reader](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/kademlia/routing/RoutingZone.cpp) ·
  [Official aMule reader](https://github.com/amule-org/amule/blob/c5989ec4a/src/kademlia/routing/RoutingZone.cpp)
- [RUST-BUG-187](RUST-BUG-187.md) records configured-candidate rotation.
  Broader daemon restart qualification remains under
  [RUST-CI-055](../../active/items/RUST-CI-055.md).

[Issue #393 closure](https://github.com/emulebb/emulebb-rust/issues/393#issuecomment-7307775658)
