---
id: RUST-BUG-246
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/482
title: Confirm Kad UDP recovery with two distinct testers
status: OPEN
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/482. This local document owns the durable engineering specification and evidence.

# RUST-BUG-246 - Confirm Kad UDP recovery with two distinct testers

After an established UDP-firewalled verdict, Rust can switch to open on one successful test. Follow current aMule for confirming recovery before replacing a working Buddy route.

## Acceptance

- Require two distinct successful testers within the active round for firewalled-to-open recovery. Keep the existing verdict and Buddy while evidence is provisional. Preserve initial reachability discovery behavior and existing port preference.
- Cover repeat, expired, off-round and disagreeing replies, a completed second confirmation, and the resulting callback and source publication state. [aMule #2514](https://github.com/amule-org/amule/pull/2514)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.
