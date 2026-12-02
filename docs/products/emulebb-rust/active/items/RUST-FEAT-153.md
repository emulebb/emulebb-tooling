---
id: RUST-FEAT-153
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/385
title: Qualify Kad-buddy callback for queued LowID upload promotion
status: OPEN
priority: Minor
category: feature
labels: [rust, parallel-non-gating]
milestone: post-beta-compatibility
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
