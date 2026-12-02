---
id: RUST-BUG-218
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/449
title: Enforce the live IP filter and shared bans at Kad UDP ingress
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and Rust parity review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/449. This local document owns the durable engineering specification and evidence.

# RUST-BUG-218 - Enforce the live IP filter and shared bans at Kad UDP ingress

The Kad receive loop must apply the live IP filter and shared bans to the actual sender before decrypt, correlation, metadata learning, or dispatch on the shared UDP socket. Continue to apply the same policy independently to referred addresses in decoded replies. [Reference](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/ClientUDPSocket.cpp#L76)

## Acceptance

With a correlated request pending, block its sender and inject a valid encrypted reply. Pending state and learned identity, version and key must stay unchanged. Unblock the sender and accept a fresh reply. Cover operator filter reload and shared IP ban changes. Relates to #221 and #445.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native stock and current official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust [`b810b4eb`](https://github.com/emulebb/emulebb-rust/commit/b810b4eb771f93c049e2632d229d93d880862889)
applies one live IP policy before shared UDP receive processing and at referral
admission. The gateway checks the existing operator IP filter and shared IP
bans. IP-filter reload builds a sorted interval index so this receive path uses
a binary lookup, while range counts and the threshold semantics are preserved.

Managed Windows passed 101 Kad transport tests, 166 DHT tests, seven IP-filter
tests and the Core policy test. The transport witness preserves a pending
request and peer metadata while its source is blocked, then accepts a fresh
reply after unblocking. The Core test covers live filter reload and ban and
unban. Native stock and aMule qualification remains open.
