---
id: RUST-CI-057
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/389
title: Assess negotiated eD2K LowID rendezvous
status: OPEN
priority: Minor
category: ci
labels: [rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/389. This local document owns the durable engineering specification and evidence.

# RUST-CI-057 - Assess negotiated eD2K LowID rendezvous

Compare ordinary server callback, Kad buddy, and direct reask with the
optional same-server and cross-server IPv4 rendezvous for LowID pairs.
Measure peer reachability, fallback, and transport complexity before an
implementation decision.

Stock eMule `ac3d52e` is the baseline. amule-org aMule `776897cf`
gates coordination behind experimental `ENABLE_NAT_TRAVERSAL` and requires
uTP. eD2K-server `26829c75` exposes same-server and cross-server support.

Prove that simultaneous dials leave one usable stream and preserve a
verified transfer. Request a second file from the same peer and verify that
the established stream carries it without a fresh rendezvous.
[Crossed dials](https://github.com/amule-org/amule/pull/2686) · [Stream reuse](https://github.com/amule-org/amule/pull/2688)

This post-Beta 3 assessment follows stock route preservation
[RUST-BUG-189](RUST-BUG-189.md). Its acceptance is independent of
[IPv6 peer discovery](RUST-FEAT-149.md). Record revision-pinned fixtures
and the interoperability matrix under [RUST-CI-031](RUST-CI-031.md)
and [RUST-CI-006](RUST-CI-006.md).
