---
id: RUST-FEAT-149
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/377
title: Add opt-in IPv6 peer TCP through eD2K server discovery
status: OPEN
priority: Major
category: feature
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/377. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-149 - Add opt-in IPv6 peer TCP through eD2K server discovery

Start after Beta 3 certification. Keep IPv6 peer TCP opt-in and preserve the
stock IPv4 fallback. Discover IPv6 endpoints over IPv4 eD2K server sessions and,
in a separate increment, over IPv4 Kad. Native IPv6 server and Kad transports
are separate work.

## Reference revisions

Use maintained amule-org aMule
[`776897cfd90f742b80a9569c9cc49a34542b6280`](https://github.com/amule-org/amule/tree/776897cfd90f742b80a9569c9cc49a34542b6280)
and eD2K-server
[`26829c75580f6fdad9b2010f48780bb4cc55c6f2`](https://github.com/andrey23127/ed2k-server/tree/26829c75580f6fdad9b2010f48780bb4cc55c6f2).
Build from the pinned sources and retain the executable digests with the test
receipts. Use stock eMule for the IPv4 compatibility comparison.

## eD2K server discovery

When server endpoint persistence is revisited, store auxiliary ports as typed,
server-owned child rows with a unique server/port key and a valid port range.
Preserve the primary endpoint and the meaning of auxiliary port order if the
source protocol assigns one.

Follow negotiated source records, address update `0x63`, and the server
dial-back verdict on the existing IPv4 connection. Require a real LowID
source discovered through the IPv6 sentinel, a direct IPv6 TCP HELLO, and a
hash-verified file with competing discovery paths disabled.

Ship Rust-native IPv6 advertisement status in this discovery slice. Expose it
through the network status API and WebUI. Distinguish binding that prevents
IPv6, waiting for reachability proof, verified advertisement, and withdrawal.
Exercise each reason using the same source of truth that controls whether
the address is advertised.
[aMule status reference](https://github.com/amule-org/amule/commit/f93bb07048ef6f50238cd3f0c1b742bf3c8218f8)

Use deterministic tests for default-off and legacy frames, mixed clear and
obfuscated source records, self-source rejection, failed reachability proof,
renumbering, withdrawal, in-flight reply parsing, and reconnect reset. Verify
IPv4 transfer and the stock HighID callback path after an IPv6 address is
withdrawn. [aMule server protocol](https://github.com/amule-org/amule/blob/776897cfd90f742b80a9569c9cc49a34542b6280/docs/IPv6_Server_Sources.md)

## Same-server IPv6 callback

Current aMule implements both requester and source roles. After common source
discovery passes, prove a verified transfer with Rust in each callback role.
Exercise missing opt-in, named refusal, timeout, and withdrawal. Confirm that
IPv6 connections honor selected-interface binding and fail closed when the
selected VPN route is unavailable.
[aMule callback implementation](https://github.com/amule-org/amule/pull/2620)

## Kad discovery

Publish a keyed source type 7 with `ip6` when verified IPv6 is the sole usable
route. Send the publication and lookup over IPv4 Kad through a separate pinned
aMule storer. Require the storer to preserve `ip6` and the downloader to complete
direct IPv6 TCP HELLO and a hash-verified transfer with competing discovery
disabled. Exercise each client as an IPv6 source across the two discovery
fixtures.

Cover wrong keys, missing or unusable `ip6`, renumbering, verified route
withdrawal, and IPv4 fallback in deterministic tests. Verify dual-stack peer
deduplication, IPv6 filters and bans, and a status change driven by the same
advertisement decision. Check that NAT traversal hint bits leave IPv6
TCP selection and encryption handling intact.
[Buddy Pointers](RUST-FEAT-166.md) and alternate transports have separate acceptance.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic fixtures and
[RUST-CI-006](RUST-CI-006.md) to retain same-revision interoperability
evidence when the feature is in the release scope.


## Explicit bind and route ownership

Cover official aMule `3fcc36edb`'s IPv4-only bind regression. An explicit IPv4-only bind suppresses IPv6 route selection, dialing, and advertisement. Interface or VPN route withdrawal stops new IPv6 dials and withdraws stale advertised reachability. Keep the Rust feature opt-in. Reconcile the IPv6 omission entry when the negotiated peer feature ships.

## Reference convergence

Official aMule remains the reference for negotiated IPv6 peer TCP and
IPv4 Kad discovery. Pin its exact source and build flags for both roles.
Keep native IPv6 UDP obfuscation and server transport independently gated on
matching wire evidence. Preserve selected-interface binding, peer address
withdrawal, and stock IPv4 fallback.

Record the number of usable sources and verified IPv6 peer transfers gained
with discovery enabled. Check the same fixture with the feature disabled and
with an IPv4-only stock peer.

Exercise a server-probed IPv6 candidate, its advertised address, and
sentinel parsing as three distinct state transitions. Require the server
reachability verdict before callback, preserve decoding of queued sentinel
replies after withdrawal, and clear parsing eligibility on reconnect. Test
strict-obfuscation dial-back, a failed probe followed by a pinhole opening,
and callback opt-in reset. Require the Kad type-7 round trip to preserve the
32-hex-digit `ip6` tag through an independent storer.

## Server probe generation at reconnect

In the IPv4-server IPv6 discovery stage, include a same-hash reconnect with a
delayed probe verdict from the old endpoint generation, and prove the old result
cannot publish the replacement address. In the callback stage include retired LowID
rejection. Use upstream eD2K-server 26829c75 or a later source-pinned revision.

## IPv6 negative source isolation

When IPv6 peer TCP ships, exercise two native IPv6 sources sharing hybrid ID
zero. A file-not-found from one source must leave the other source and a
newly verified route eligible. Key the negative route by canonical endpoint
and normalize IPv4-mapped addresses consistently. Compare official aMule
[#1787](https://github.com/amule-org/amule/pull/1787).

## Pinhole loss and recovery

In the existing opt-in IPv6 peer TCP sequence, exercise loss of the router
pinhole, withdrawal of the advertised address, and recovery only after a
fresh proof for the current generation. Expose the reason for advertisement
or withdrawal in diagnostics. Retain the IPv4 fallback throughout.
[aMule pinhole retest](https://github.com/amule-org/amule/pull/2722) ·
[aMule diagnostics](https://github.com/amule-org/amule/pull/2717)
