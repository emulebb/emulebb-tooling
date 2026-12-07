---
id: RUST-BUG-246
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/482
title: Confirm Kad UDP recovery with two distinct testers
status: IN_PROGRESS
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: ""
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/482. This local document owns the durable engineering specification and evidence.

# RUST-BUG-246 - Confirm Kad UDP recovery with two distinct testers

Reopening an established UDP-firewalled route requires replies from two
distinct armed testers in the same round. One positive reply is provisional.
The Buddy and source publisher continue to use the current verdict while
confirmation is pending. [Official aMule source](https://github.com/amule-org/amule/blob/f95b28756d01c0b592c4bc15759da1642eb7eb20/src/kademlia/kademlia/UDPFirewallTester.cpp#L173)

## Acceptance

- Require two distinct successful testers within the active round for firewalled-to-open recovery. Keep the existing verdict and Buddy while evidence is provisional. Preserve initial reachability discovery behavior and existing port preference.
- Cover repeat, expired, off-round and disagreeing replies, a completed second confirmation, and the resulting callback and source publication state. [aMule #2514](https://github.com/amule-org/amule/pull/2514)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.

## Round admission

The driver and inbound receive path share one monotonic deadline. A second
packet from the same tester can establish an internal-port preference and
still counts as one tester. A single positive plus a completed negative
confirms the closed result. Silence gives an inconclusive check. A process
with no earlier closed verdict can establish initial reachability from one
successful tester.

## Branch evidence

Rust `f2e6861b` passed 27 eD2K state-machine tests and 57 Core
checks on Windows. They cover duplicate, late and unarmed replies,
the port preference, diagnostic expiry and Kad protocol behavior.
Independent staged-daemon parity remains under #31 and #164.
