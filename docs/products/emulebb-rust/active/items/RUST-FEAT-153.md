---
id: RUST-FEAT-153
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/385
title: Qualify Kad-buddy callback for queued LowID upload promotion
status: IN_PROGRESS
priority: Minor
category: feature
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/385. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-153 - Qualify Kad-buddy callback for queued LowID upload promotion

Compare current aMule's callback route with stock and Rust. Measure whether a valid buddy-only peer can claim its queued turn without blocking other peers after a failed callback.

This is a parallel Client follow-up. Record the exact stock eMule and
amule-org aMule revisions and retain the relevant fixtures with
[RUST-CI-031](RUST-CI-031.md).


## Buddy eligibility after inconclusive UDP checks

Use a controlled clock to compare stock's six-minute fallback for a connected TCP-firewalled node whose UDP check has never been verified. Exercise unanswered rounds, buddy acquisition, and source publication. Keep unverified public UDP reachability unknown.

Rust `693267c0` starts a six-minute eligibility window when a connected
LowID node has no fresh UDP verdict for its current address and Kad
binding. Verified closed UDP remains immediately eligible. Verified open
UDP closes eligibility, and an address or binding change starts a fresh
window. A published relay route requires a live buddy. The public UDP
verdict still reflects actual verification.

Windows Builder passed 29 eD2K firewall, 21 Core buddy, one reconnect, and 50 Core Kad publication checks. The
controlled-clock checks cover the six-minute boundary, TCP recovery,
Kad disconnection, stale verdicts and rebinding. The live queued callback
still needs native proof. Stock starts its fallback clock when UDP
testing starts. Official aMule treats unknown UDP as eligible and applies
separate search scheduling. [Stock UDP tester](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/kademlia/kademlia/UDPFirewallTester.cpp#L51) · [Official aMule policy](https://github.com/amule-org/amule/blob/139409b56ca739d69fab4cf947736431d733ec0d/src/KadCallbackPolicy.h#L44)

## Buddy candidate retry continuity

Compare a bounded cooldown for a candidate whose actual TCP connection failed
against Rust’s existing same-round alternatives. Verify another candidate can
connect, that local cancellation does not penalize a candidate, and that successful
links keep normal upkeep. Use official aMule #2238 as the comparator.

## Buddy UDP port transitions

Keep the verified buddy address and UDP port together when deciding whether
to republish. A successful publication for IP and port A followed by the same
IP at port B must promptly advertise B under the existing budget. An
unchanged endpoint must not trigger a duplicate. Compare official aMule
[#1831](https://github.com/amule-org/amule/pull/1831).

### Buddy connection refusal

Rust `0f577326` adds a bounded one-hour cache when the actual TCP connect
to a prospective buddy returns connection refused. The cooldown is
scoped to the active route and destination IPv4. FINDBUDDY can still
follow routing referrals from that peer while suppressing it as a
phase-two buddy candidate.

Focused Windows tests cover typed loopback refusal, backoff eligibility,
and FIND BUDDY candidate replacement. The native stock and aMule
callback campaign remains open.
