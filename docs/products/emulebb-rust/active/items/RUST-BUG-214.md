---
id: RUST-BUG-214
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/444
title: Honor Kad HELLO verification and reply envelopes
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/444. This local document owns the durable engineering specification and evidence.

# RUST-BUG-214 - Honor Kad HELLO verification and reply envelopes

Introduce explicit reply routing when the live packet provides port and key evidence. Preserve validation and negotiated version gates.

## Acceptance

Cover HELLO and ACK, the advertised return port, verified-contact promotion, legacy and current versions, and each stock reply family using current packet evidence.

## Branch verification

Rust `daa987da` routes Kad replies with the admitted packet's sender key.
HELLO_RES uses the advertised return port and the requester's node ID from
v6 onward, with a receiver-key fallback for a zero ID. HELLO_RES_ACK uses
the current sender key and the advertised return port. A receiver-key proof
promotes the admitted contact and a verified contact keeps its status when
refreshed. The v7 PING challenge uses the current key and the older lookup
challenge uses the clear envelope. Deferred keyed replies observe key-epoch
changes.

Managed Windows passed 100 Kad transport tests, 163 DHT tests, 178 focused
Core tests, and six local Kad swarm cases. The tests verify the live-key
envelope, port override, legacy reply shape, and retained verification.
Native stock and official aMule qualification and complete cross-client
reply-family receipts remain pending.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.

## HELLO version and ACK boundary

Exercise v0/v1 HELLO suppression and a v2 clear reply. Stock clears the ACK request
bit on a maintenance HELLO_REQ and uses it on the eligible HELLO_RES leg. Require
these exact leg and version combinations. Track outbound request envelope selection
separately in #456.

## Existing contact admission

Stock promotes an existing referral after an accepted HELLO proves its address.
Cover same-address promotion, an address change with and without fresh proof,
and preservation of verification on an accepted same-address refresh.

Use the current packet sender key to authorize a routing update. A missing or
mismatched key under the current binding, an older version, or an inadmissible
legacy endpoint change must leave the routing entry and the outbound transport
identity, version and key unchanged. An accepted v2–v5 refresh with identical
endpoint and version updates liveness. Distinguish a rejected update from an
accepted refresh when deciding whether to request or act on verification.

Cover both HELLO directions, including an advertised UDP return port different
from the datagram source port. #445 retains bootstrap and referral admission.

Rust `aed5e00d` applies accepted address proof to existing routing entries.
The same IP retains prior proof and can gain it through HELLO. A changed IP
uses the proof carried by the update. Managed Windows passed all 64 routing
tests and 10 focused DHT routing tests. Current-packet sender-key admission,
legacy refresh rules and native interoperability remain open.
