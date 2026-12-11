---
id: RUST-BUG-244
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/480
title: Preserve observed Kad source addresses
status: IN_PROGRESS
priority: Major
category: bug
labels: []
milestone: ""
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/480. This local document owns the durable engineering specification and evidence.

# RUST-BUG-244 - Preserve observed Kad source addresses

The Rust source cache can return both the IPv4 address observed on a Kad publish packet and an address declared by the publisher. The source result parser can accept a later copy as the route. Correct this before autonomous indexing in #2 relies on source observations. This is the first protocol audit intake item. #469 owns placeholder eD2K user hashes separately.

### Related source-type decision

The audit's WORK-0013 proposal concerns IPv4 transfer-route admission.
Reproduce supported, missing and reserved source-type behavior while
preserving tolerant observations. Retain the observed-address and port
checks above. Use the [deterministic catalog](RUST-CI-031.md) for the matrix
and keep negotiated IPv6 under [#377](https://github.com/emulebb/emulebb-rust/issues/377).
Use that reproduction to decide whether the transition shares this owner
or needs a linked issue.

## Acceptance

- Derive stored source IPv4 from the observed publisher endpoint. Emit exactly one canonical address and do not carry declared SOURCEIP through cache replay.
- Reject ambiguous duplicate source addresses at result ingest. Validate source singleton tags and checked source and Buddy port widths. Exercise normal direct and Buddy routes, malformed values, and existing cached records.
- Register deterministic witnesses in #164 and independent Kad serving and receiving witnesses in #31. [aMule #2543](https://github.com/amule-org/amule/pull/2543) · [aMule #2542](https://github.com/amule-org/amule/pull/2542)

## Placement

Rank first in the protocol audit intake. Complete before the autonomous Indexer relies on Kad source observations.

## Implementation checkpoint

The source store drops declared SOURCEIP during publication and emits only the
observed IPv4 address in a source result. The receiver rejects duplicate source
addresses and validates port widths before selecting a route. The focused
Windows Kad store and DHT source-result runs passed 63 and 5 tests respectively,
including replay and Buddy routing. Independent native interoperability remains
part of [RUST-CI-006](RUST-CI-006.md).

Rust `66e59299` serves one Buddy hash tag in live and restored results.
The projection keeps the first string up to 64 characters, as current
official aMule does. The Windows fixture covers wrong-type and overlong
tags, a later duplicate, and the existing first-literal source type.
[aMule source](https://github.com/amule-org/amule/blob/52fd370a64306f330b403468e0c1199a27068643/src/kademlia/net/KademliaUDPListener.cpp#L1370)

Rust `d8c9dd65` uses the shared 128-bit hex parser for Buddy IDs before
route selection. Five focused Windows DHT cases passed, including a
malformed Buddy ID followed by a valid mixed-case ID.

### Source type evidence

Rust `6b0419f2` keeps missing, type 2, and reserved source types in the DHT
observation model while excluding them from transfer routing and durable
download sources. The recognized IPv4 direct, Buddy and option-gated UDP
callback types still use their existing admission path.

Twelve Core source checks and one passive SQLite readback passed on Windows.
The readback decodes raw DHT observations before confirming that only the
supported source becomes a stored download route. A staged peer replay
remains separate.

## Retain a usable same-endpoint observation

KAD2-01 is the integrated source-type and observed-address gate. KAD2-02
tracks ordering at the producer and consumer boundary. Rust `59a82e1c`
forwards parseable source observations within the raw stream cap. Active
downloads and passive replay filter for usable routes before merging each
endpoint. Deterministic regressions cover both arrival orders, a distinct
usable endpoint, and passive SQLite provenance. [Reviewed paths and counterpart evidence](RUST-CI-031.md#protocol-review-qualification)

First use an unusable record followed by an actionable record for the same
endpoint. Reverse the order, include an independently usable endpoint, and
include a case where neither same-endpoint record is usable. Preserve bounded
work, observed-versus-advertised address authority and the existing IPv4
source-type behavior. Require a route that can serve verified data for
cross-client qualification. [#164](https://github.com/emulebb/emulebb-rust/issues/164) · [#31](https://github.com/emulebb/emulebb-rust/issues/31)
