---
id: RUST-BUG-198
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/392
title: Preserve Kad keyword load deferrals across restarts
status: IN_PROGRESS
priority: Major
category: bug
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/392. This local document owns the durable engineering specification and evidence.

# RUST-BUG-198 - Preserve Kad keyword load deferrals across restarts

Stock eMule `ac3d52e` (`Search.cpp:158`, `Indexed.cpp:104,846,923`)
and amule-org aMule `c5989ec4a` (`Search.cpp:262`, `Indexed.cpp:215,425,1259`)
save and restore the keyword target ID and wall-clock expiry after a
high-load keyword store response. Before this change, Rust restored per-file
publication timestamps and kept keyword-wide deadlines in memory. A newly
shared file could publish a deferred keyword early after a restart.

Persist and restore bounded, unexpired deadlines keyed by the canonical Kad
keyword target. In a deterministic clock and restart fixture, a load-100
response must defer the keyword for seven days, including for a newly shared
file. An unrelated target can publish while the deadline is active. Verify
expiry permits publication and expired entries stay expired after restart.

This is a parallel Client follow-up outside the Beta 3 release gate.
[RUST-CI-056](RUST-CI-056.md) covers reusing recent Kad contacts for lookups.

## Implementation and restart evidence

Schema 132 uses one indexed deadline per canonical 16-byte Kad keyword target.
The previous load threshold still applies. A completed store uses valid load-bearing replies, including replies to only
part of a multi-packet store. The average must exceed 20. The duration scales in whole
seconds up to seven days at load 100. Local gating uses a monotonic clock and
restores the remaining duration from the persisted Unix-second deadline. At
the deadline, the target is eligible again. Expired rows are pruned on startup
and periodically during the publish loop.

The 302,404-target bound covers seven days at one keyword start per two seconds,
the boundary start, and three earlier in-flight publishes. Admission keeps
the longer live deadline for an existing target. At capacity, the shortest
deadline yields first, with canonical target bytes breaking ties. SQLite owns
the durable deadlines in one table with an expiry index. A cached in-memory
SQLite count at the full bound took 0.092 ms at p50 and 0.115 ms at p95 in
150 reads on the development host. The store checks the count on new target
admission. A failed write still leaves the in-process deadline active.

The [restart fixture](https://github.com/emulebb/emulebb-rust/blob/c19d3c8599425e37581d289a14445b927bc90899/crates/emulebb-core/src/tests/kad_publish_runtime.rs)
covers a load-100 partial store reply and the resulting deferral for the original file and a newly shared file at the
same canonical target. An unrelated target stays eligible. The test checks
the exact expiry boundary and a second reopen after pruning. The metadata
tests cover the schema constraints, capacity eviction, and retaining a later
deadline.

The deterministic restart and expiry fixture passed on Windows at Rust
`936b5bcb` on 2026-12-07.

The official reference at implementation time was
[aMule 51e6b789](https://github.com/amule-org/amule/blob/51e6b789810b23d3b3c2f6df3f7577ca21aad895/src/kademlia/kademlia/Indexed.cpp).
