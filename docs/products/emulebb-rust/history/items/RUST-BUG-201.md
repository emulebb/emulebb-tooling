---
id: RUST-BUG-201
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/402
title: Use inbound Kad TCP evidence for direct callback eligibility
status: DONE
priority: Major
category: bug
labels: [rust, bug, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-11-27
source: Stock and aMule comparison for Beta 3 readiness
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/402. This local document owns the durable engineering specification and evidence.

# RUST-BUG-201 - Use inbound Kad TCP evidence for direct callback eligibility

## Closure

Only an accepted inbound TCP socket establishes Kad TCP reachability.
Established connections retain their origin when roles change. Direct
UDP callback ingress follows the live Kad TCP verdict while Kad runs.
HELLO advertisement also requires verified open Kad UDP.

The ingress and HELLO authority landed in
[PR #401](https://github.com/emulebb/emulebb-rust/pull/401) at
[`d3dfb962`](https://github.com/emulebb/emulebb-rust/commit/d3dfb962). Independent inbound TCP proof landed in [PR #408](https://github.com/emulebb/emulebb-rust/pull/408)
at [`3d57917d`](https://github.com/emulebb/emulebb-rust/commit/3d57917d). Both shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

The release-source tests cover stopped Kad, accepted inbound proof,
rejected daemon-dialed proof, and both directions of eD2K/Kad disagreement.
The HELLO tests cover unverified and closed UDP. Deterministic protocol
qualification remains under [RUST-CI-031](../../active/items/RUST-CI-031.md).
[Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655) · [aMule reference](https://github.com/amule-org/amule/pull/2634)

[Issue #402 closure](https://github.com/emulebb/emulebb-rust/issues/402#issuecomment-7307763282)
