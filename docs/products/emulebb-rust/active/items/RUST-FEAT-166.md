---
id: RUST-FEAT-166
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/485
title: Qualify negotiated Kad Buddy Pointers
status: OPEN
priority: Minor
category: feature
labels: [enhancement, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/485. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-166 - Qualify negotiated Kad Buddy Pointers

After Beta 3 and the baseline routes in #377 and #389, evaluate official aMule's keyed Buddy Pointer protocol over IPv4 Kad. It can resolve a route for a type-7 source without usable IPv6 or an advertised working Buddy endpoint.

## Acceptance

- Prove publisher and consumer interoperability in both Rust/aMule permutations through an independent keyed storer. Cover absent, expired and rotated pointers, and preserve classic source and callback fallback.
- Bound lookup, negative caching and source publication under churn. Verify that pointer-only work leaves keyword and notes cadence independent. Measure additional verified transfer reachability and cost at 100,000 files before enabling the feature.
- Keep the IPv6-only type-7 source and ordinary Buddy-forwarded rendezvous distinct in the evidence. [aMule #2582](https://github.com/amule-org/amule/pull/2582)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.
