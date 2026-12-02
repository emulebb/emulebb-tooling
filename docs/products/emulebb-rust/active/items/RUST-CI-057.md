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

## Current Client diagnostics

The WebUI shows granted port mappings separately from inbound reachability.
A gateway-reported shared or private IPv4 address supports a likely carrier NAT
or possible upstream NAT hint. Overrides and conflicting gateway observations
leave the verdict unknown. Evaluate the gateway independently of VPN egress
observations. Translated ports remain valid grants, and the current REST status
leaves inbound reachability for those mappings unverified.

## QUIC-only milestone

Start after Beta 3 certification and stock route preservation
[RUST-BUG-189](RUST-BUG-189.md). Implement same-server rendezvous first, then
Kad Buddy, and qualify both before enabling the feature by default.
Use QUIC v1 with Rustls and `quinn-proto` over the bound UDP path. Carry the
existing eD2K session on the QUIC stream. Preserve ordinary TCP and prefer an
existing healthy session before starting another rendezvous.

Only negotiated LowID routes are eligible. Check the expected peer before
attaching the stream and retain the native eD2K identity checks. Accept the
supported reply stream shapes. Keep a single usable session when dials cross.
Prefer the outer eD2K obfuscation layer. Allow one bounded TLS-only attempt
within the route deadline when local and peer policy permit it. Keep key
announcements wrapped and reject conflicting identity evidence.

The milestone adds one typed Network setting, `network.quicNatTraversalEnabled`,
through the existing settings and REST/OpenAPI contract. Default to enabled
after qualification. Disabling stops new attempts and cancels pending
rendezvous, while established transfers can finish. Attempt state is in memory.
Cross-server rendezvous and direct Kad type-6 traversal are later increments.
[IPv6 peer discovery](RUST-FEAT-149.md) has its own acceptance.

## Reference and evidence

- Stock eMule `ac3d52e` is the TCP baseline.
  [Official aMule `c961da09`](https://github.com/amule-org/amule/tree/c961da09999de086eb9b4ae7163f5c75a2b96a0c)
  supports QUIC-only NAT-T. Its CI tests crossed dials, Kad Buddy requests, and
  clean hole-punch failure in that configuration.
  [QUIC-only support](https://github.com/amule-org/amule/pull/2697) · [Crossed dials](https://github.com/amule-org/amule/pull/2686) · [Stream reuse](https://github.com/amule-org/amule/pull/2688)
- [eMule Qt `922520a0`](https://github.com/ModderMule/emule-qt/tree/922520a0d7d46922bdfcb311600de0e41864bb2d)
  provides a two-router cone NAT success case and a randomized mapping case
  for bounded failure. Add a double-NAT case in the existing Harness.
  [NAT test rig](https://github.com/ModderMule/emule-qt/blob/922520a0d7d46922bdfcb311600de0e41864bb2d/docker/natt/natnet.py)
- Use the managed eD2K server containing upstream `26829c75` as the current
  reference. Resolve and record the exact upstream and fixture revisions for
  each qualification run.

Require hash-verified delivery in both directions with aMule and eMule Qt on
both routes. Use eMuleAI as an additional witness. Verify second-file reuse,
stock TCP behavior, cross-dial cleanup, the disable setting, strict and
permissive wrapping, identity mismatch, and tunnel-down egress protection.
Record connection success, time to first byte, throughput, whole-daemon CPU,
and peak RSS on Windows and Linux. Use focused Windows checks during the day,
hosted CI for broader builds, and the overnight window for NAT rigs and
constrained profiles. Retain fixtures and receipts under
[RUST-CI-031](RUST-CI-031.md) and [RUST-CI-006](RUST-CI-006.md).
