---
id: RUST-CI-056
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/388
title: Measure aMule-inspired Kad republish seed reuse
status: OPEN
priority: Minor
category: ci
labels: [rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/388. This local document owns the durable engineering specification and evidence.

# RUST-CI-056 - Measure aMule-inspired Kad republish seed reuse

Measure lookup traffic, acknowledgements, and stale fallback with a bounded prior-acknowledger cache. Use stock traffic and reply shapes with current aMule as the optimization comparator.

For a 100,000-file library, keep the traffic budget equal between baseline
and prior-acknowledger reuse. Report first-publication delay, republish
deadline lateness, and lookup load. Use this evidence to decide whether
first-publication starvation warrants a scheduler change.

Keep one persisted republish timestamp per hash for source and notes, and one
per hash and nonempty keyword for keyword publication. Validate the same key
shape in Rust and SQLite before measuring republish behavior. Cover restart
loading so a malformed schedule row cannot override the intended timestamp.

This is a parallel Client follow-up. Record the exact stock eMule and
amule-org aMule revisions and retain the relevant fixtures with
[RUST-CI-031](RUST-CI-031.md).

## Deterministic measurement

The stock reference is [eMule c547b7cf](https://github.com/emulebb/emulebb/blob/c547b7cf2b6b59d971600111e425330ec8d2944d/srchybrid/SharedFileList.cpp#L1298).
The optimization reference is [official aMule 51e6b789](https://github.com/amule-org/amule/blob/51e6b789810b23d3b3c2f6df3f7577ca21aad895/src/KadCallbackPolicy.h#L86).
Its first-publication turn follows nine successful older starts. Its separately
[retained contacts](https://github.com/amule-org/amule/blob/51e6b789810b23d3b3c2f6df3f7577ca21aad895/src/kademlia/kademlia/Search.cpp#L802)
are recent traversal responders, with at most 20 contacts for 30 hours and
eviction after a seeded run yields fewer than eight acknowledgements.

The [Rust scheduler fixture](https://github.com/emulebb/emulebb-rust/blob/56d8a28500160b8ddcc3ae91b5ea37d39e11771b/crates/emulebb-core/src/tests/kad_publish_candidates/scheduler_experiment.rs)
runs independent 48-second source-only windows. Each starts with 99,900
existing files, then adds 50 at 8 seconds and 50 at 32 seconds. Each arm has
24 ticks, two scripted blocked ticks, at most one start and 256 inspections per
eligible tick, and a six-second scripted acknowledgement. The baseline calls
the native rotating selector. The experimental queue prefers the oldest due
republish and reserves each tenth start for the first-publication queue while
new files are waiting.

| Window | Selector | Old starts | Old due at end | Started-old lateness p50 / p95 |
|---|---|---:|---:|---:|
| Warm backlog | Current | 22 | 99,878 | 2,005 / 3,525 s |
| Warm backlog | Reserved lane | 20 | 99,880 | 3,622 / 3,644 s |
| Due rollover and cursor wrap | Current | 22 | 99,878 | 14 / 38 s |
| Due rollover and cursor wrap | Reserved lane | 20 | 99,880 | 30 / 52 s |

The current selector made no first starts in either window. The reserved lane
started two files from the first cohort after 12 and 34 seconds. They received
their scripted acknowledgements after 18 and 40 seconds. At the end, 48 files
from that first cohort and all 50 from the second remained without a first
start or acknowledgement. The baseline inspected 5,632 ranked candidates and
the reserved queue inspected 22 queue heads, excluding catalog preparation and
ranking work. The started-old lateness samples describe the selected files.
The older selection in the reserved arm explains the higher ages in that
sample. At one start per two seconds the theoretical five-hour capacity is
9,000 starts. These short windows provide no five-hour coverage estimate.

The [Rust packet fixture](https://github.com/emulebb/emulebb-rust/blob/56d8a28500160b8ddcc3ae91b5ea37d39e11771b/crates/emulebb-kad-dht/src/publish/tests/republish_seed_experiment.rs)
separately runs the native lookup and source STORE fanout over scripted REQ,
RES, STORE, and ACK datagrams. Both arms use fanout eight, a 1.5-second lookup
window per attempt, a fixture rate of 128 packets per second, and an 84-datagram
ceiling across the seeded attempt and its ordinary retry. The test-only seed
list takes up to eight previous successful STORE acknowledgers with a 30-hour
expiry. It retries through the ordinary routing table after fewer than eight
distinct acknowledgements.

| Topology and seed state | Lookup requests | STORE datagrams | Distinct acknowledgers |
|---|---:|---:|---:|
| Stable, ordinary lookup | 18 | 8 | 8 |
| Stable, fresh seeds | 18 | 8 | 8 |
| Changed peers, ordinary lookup | 18 | 8 | 8 |
| Changed peers, still-current stale seeds then retry | 21 | 8 | 8 |
| Changed peers, expired seeds | 18 | 8 | 8 |

The seed list saved no packets in the stable topology. The stale attempt sent
three lookup requests before falling back and recovered all eight stores. Both
selection changes remain experimental. The paired windows expose the new-file
versus scheduled-republish trade-off. A production seed decision requires
evidence across more routing topologies and the production traffic budget.

## Related lookup pacing measurement

[Issue #395](https://github.com/emulebb/emulebb-rust/issues/395) measures a
separate dimension of the same Kad traffic budget. Rust commit
[`39b2e66a`](https://github.com/emulebb/emulebb-rust/blob/39b2e66ace3fd0b5cdda51b4bbf4a5a9fb6eb36c/crates/emulebb-kad-net/src/rpc/tests/lookup_pacing.rs)
compares three policies over the same lookup workload, using native RPC
and encoded datagrams with `MockTransport`. The script models the shared
receive credit just after a HELLO in
[frozen eMule](https://github.com/emulebb/emulebb/blob/c547b7cf2b6b59d971600111e425330ec8d2944d/srchybrid/kademlia/net/PacketTracking.cpp#L100).
[Official aMule](https://github.com/amule-org/amule/blob/0d215efa647ebf1f945188ac05b1dfc6b6e8f06b/src/kademlia/net/KademliaUDPListener.cpp#L2038)
uses seven lookup sends per destination IP per rolling minute.

| Lookup policy | REQ datagrams | Correlated replies | Timeouts | Local deferrals | Unique targets reached |
|---|---:|---:|---:|---:|---:|
| Unpaced | 12 | 10 | 2 | 0 | 9 |
| Six per IP per minute | 9 | 9 | 0 | 3 | 9 |
| Seven per IP per minute | 10 | 9 | 1 | 2 | 9 |

For both caps, changing UDP port, node ID, or work class does not bypass the
fixture's IP budget. Both caps defer the crowded address at 59,999 ms, allow
the independent IP to reply, and admit the crowded address at 60,000 ms.
The Windows Builder test passed. The workload isolates lookup admission from
the native packets-per-second limits. Production pacing still requires
traversal, cancellation, and STORE-train qualification.


## Separate scheduling decisions

Treat first-publication fairness and reuse of earlier contacts as distinct decisions. Keep the initial preference for a bounded new-file turn experiment and retain the neutral stable-topology and stale-fallback seed results. Under #395 exercise production pacing with actual lookup and STORE datagrams before choosing a cap.

Measure capacity separately from candidate order and seed reuse. Compare
fixed Rust caps with capped publication slots and per-tick starts sized
from the shared library. Keep the same per-destination pacing and search
headroom in both arms. At 100,000 files record deadline coverage, time to
first publication, lookup latency, and per-destination traffic.
[aMule library-sized publishing](https://github.com/amule-org/amule/pull/2650)
