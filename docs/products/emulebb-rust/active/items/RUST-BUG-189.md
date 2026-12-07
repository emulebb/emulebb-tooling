---
id: RUST-BUG-189
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/372
title: Preserve eD2K SX2 hybrid IDs and callback routes
status: IN_PROGRESS
priority: Major
category: bug
labels: [rust, beta3-blocker]
milestone: rust-v0.1.0-beta.3
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/372. This local document owns the durable engineering specification and evidence.

# RUST-BUG-189 - Preserve eD2K SX2 hybrid IDs and callback routes

Preserve versioned HighID and LowID wire identity and the source server tuple through intake and response. Prove a valid hybrid .0 endpoint, callback eligibility, and SX2 v2/v4 framing.

Deduplicate directly reachable peers by endpoint and LowIDs by server
endpoint plus client ID. Carry the route through durable reads and
preparation. LowIDs use existing callback admission and never become direct
dials. Classic stock eMule and aMule replies omit genuine LowIDs.
Preserve the known server tuple of offered HighIDs, useful-part selection,
and requester exclusion in egress. Use the distinct v4 hybrid encoding
for a directly reachable address ending in .0.

After a metadata-only probe hands off its live socket, send deferred SX2
inside the negotiated legacy multipacket for peers without file identifiers.
aMule 3.0.1 reads the three-byte SX2 prefix but checks the original standalone
payload against the SX1 length, so it disconnects before the hashset exchange.
Stock eMule and current aMule accept the embedded request. Current aMule also
accepts the standalone request after amule-org commit `b99d8c2d1`.
Verify the standard and extended legacy envelopes and retained standalone
behavior without restarting the connection or repeating filename and status
requests.

[RUST-BUG-197](https://github.com/emulebb/emulebb-tooling/blob/main/docs/products/emulebb-rust/history/items/RUST-BUG-197.md) tracks source replies from the upload
queue for complete library shares. [RUST-CI-058](RUST-CI-058.md) tracks
the negotiated tagged source extension.

Verify the implementation against stock eMule `ac3d52e` and amule-org aMule `c5989ec4a`. Use stock eMule for supported wire behavior where the peers differ.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic fixtures and
[RUST-CI-006](RUST-CI-006.md) to retain same-revision interoperability
evidence when the feature is in the release scope.

## IPv4 callback refusals

Current eD2K servers can return a classic callback refusal with the
requested LowID and a reason. Correlate that refusal to the pending request
on the same server connection. An empty refusal can expire a single
unambiguous request. Unknown layouts and ambiguous empty refusals leave
other requests on their regular deadlines.

Rust [`878efae8`](https://github.com/emulebb/emulebb-rust/commit/878efae8)
implements this on the current workstream. The Windows workspace run on
`02d77e93` passed the isolated TCP and background refusal regressions for
matching, unrelated, duplicate, and ambiguous responses. The
[native successful connect-back results](https://github.com/emulebb/emulebb-rust/issues/372#issuecomment-7193307974)
cover the earlier SX2 routing path. The refusal fix is pending delivery.

The Windows Core regression
`named_server_callback_refusal_advances_only_the_matching_download`
opens two real same-server requests. A named `0x36` refusal releases the
matching request and Core dispatches its fallback within four seconds
against a 12-second callback budget. The other request still accepts the
matching LowID peer HELLO and prepares the original 1,024-byte download.
The fixture uses a scripted loopback server so it exercises the request,
refusal, and peer preparation without a native server build.


## Shared-address SX2 acceptance

Exclude the requesting client by its admitted identity and route. Preserve a second eligible source at the same IPv4 address with a distinct TCP port and identity. Verify both the complete-share upload candidates and recorded routes, with the existing parts, ban, framing, and LowID rules.

## Legacy INFO after HELLO

Prove that legacy INFO and INFOANSWER preserve SX2 negotiated in HELLO.
The correction leaves the approved SX1 omission and classic SX2 route rules
intact.

## Legacy INFO capability merge

The download INFO path clears the SX2 flag negotiated in HELLO. The listener also
clears an omitted UDP version, retains a replaced port, and handles INFOANSWER
differently. Exercise both directions and opcodes with omitted, changed,
explicit-zero and unsupported-protocol fields. Verify the downstream SX2 and reask
actually selected.

## Current checkpoint

The managed Phase 2 source includes the retained refusal correlation,
same-address source retention and legacy INFO negotiation changes. The
first missing proof is the native causal receipt connecting admitted SX2
results, the matching callback notification and HELLO, and verified bytes
for the original file. Reuse the named-server refusal and rejected-answer
fixtures under [PX-03 and #31](RUST-CI-006.md).

### Established peer UDP reask

Rust `701b488b` recognizes a nonzero, numeric LowID-range HELLO ID as HighID
for the established peer reask only when it is the exact wire-order IPv4
observed on the TCP connection. This covers valid IPv4 addresses ending
in .0. Five focused Windows eD2K checks passed, including the direct
reask and the genuinely LowID peer that stays on TCP without a buddy ID.
The staged stock and aMule route proofs remain under #31.

### Banned sources in partial-file replies

Rust `1a944db2` applies IP and user-hash bans to partial SX2 candidates
before they count toward the reply limit. A live peer identity takes
precedence over an older stored hint for the same endpoint. The ban
leaves the durable source rows available for inspection.

Twelve Windows shared-file protocol tests passed. The new fixture
decodes an SX2 reply and checks that only the eligible peer remains.
