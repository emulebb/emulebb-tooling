---
id: RUST-CI-057
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/389
title: Assess negotiated eD2K LowID rendezvous
status: OPEN
priority: Minor
category: ci
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/389. This local document owns the durable engineering specification and evidence.

# RUST-CI-057 - Assess negotiated eD2K LowID rendezvous

## Current Client diagnostics

The WebUI shows granted port mappings separately from inbound reachability.
A gateway-reported shared or private IPv4 address supports a likely carrier NAT
or possible upstream NAT hint. Overrides and conflicting gateway observations
leave the verdict unknown. Evaluate the gateway independently of VPN egress
observations. Translated ports remain valid grants, and the current REST status
leaves inbound reachability for those mappings unverified.

## Planned first reference-fixture slice

Start this slice when the operator selects it. Use two official aMule
development daemons and the managed Rust eD2K server to validate same-server
LowID rendezvous over QUIC. This qualifies the Harness reference fixture.
Kad Buddy is the next fixture slice.

- Add `test ed2k-quic-rendezvous` to Builder, backed by a persisted Harness
  scenario. Reuse the Linux/WSL Docker runner, aMule profile and EC control,
  hash verification, and owned shutdown helpers. Verify that the server
  build receipt contains upstream `26829c75580f6fdad9b2010f48780bb4cc55c6f2`.
- Resolve and pin official aMule master at qualification time. The
  [December 6 review baseline](https://github.com/amule-org/amule/tree/f95b28756d01c0b592c4bc15759da1642eb7eb20)
  includes the first-HELLO correction. Retain each existing receipt's pin.
  Build `amuled` and `amulecmd` from that revision with
  QUIC and NAT traversal explicitly enabled and uTP explicitly disabled.
  Record the build flags and executable digests. Use a separate Linux
  fixture stage under the workspace output root.
- Give each daemon a fresh profile behind a separate router container in an
  isolated IPv4 lab. Configure one server and one synthetic file per case.
  Enable same-server NAT traversal and discover the seeded file through the
  server. Disable Kad, IPv6, UPnP, and public network discovery for this slice.
- For ordinary NAT, require two LowID logins, the same-server introduction in
  `/api/natt`, an accepted aMule QUIC stream for the pair, and a matching
  digest for the completed payload. Router evidence must rule out
  peer-to-peer TCP as the payload path.
- For destination-dependent NAT, require two LowID logins, the same-server
  introduction, and different UDP mappings toward the server and peer. Use
  a bounded deadline with no completed QUIC session or verified download.
  Confirm both clients remain responsive and remove the run's containers
  and networks at teardown.
- Fail either case if prerequisites, rendezvous evidence, or path evidence
  are missing. Retain exact revisions, binary digests, NAT configuration,
  LowID and route evidence, elapsed time, transfer outcome, and cleanup
  result in the workspace output receipt. Link the receipts here as aMule
  reference-fixture evidence.
- Use quick Python checks for profile flags, evidence classification, and
  cleanup ownership during the day. Run fixture builds and both real cases
  overnight through Ubuntu WSL Docker under the Builder lock. Keep this slice
  on the current workstream when selected.

## First QUIC milestone and carrier rollout

Start after Beta 3 certification and stock route preservation
[RUST-BUG-189](RUST-BUG-189.md). Build the first same-server IPv4 slice with
QUIC. Qualify the same-server route first, then Kad Buddy, direct Kad type-6,
and cross-server rendezvous independently.
Use QUIC v1 with Rustls and `quinn-proto` over the bound UDP path. Carry the
existing eD2K session on the QUIC stream. Preserve ordinary TCP and prefer an
existing healthy session before starting another rendezvous.

Only negotiated LowID routes are eligible. Check the expected peer before
attaching the stream and retain the native eD2K identity checks. Accept the
supported reply stream shapes. Keep a single usable session when dials cross.
Prefer the outer eD2K obfuscation layer. Allow one bounded TLS-only attempt
within the route deadline when local and peer policy permit it. Keep key
announcements wrapped and reject conflicting identity evidence.

After the QUIC-only milestone, add separate uTP-only and combined-carrier
cases before automatic traversal on any route. Prefer QUIC when both
carriers are available, exercise uTP
fallback, and bound the attempt when neither carrier can complete the route.
Require verified payloads, ordinary NAT and destination-dependent NAT cases,
and ordinary stock TCP operation. Both carriers use the same route admission,
binding, VPN Guard, filters, bans, and capacity controls.

Include the official aMule mixed-carrier crossed-dial and forwarded NAT
callback cases. Require one usable session after simultaneous QUIC and uTP
dials. Prove a verified transfer on the forwarded callback path and preserve
the applicable admission and fallback evidence.
[aMule fixture reference](https://github.com/amule-org/amule/commit/f22b34819fade19227837760e1d809022a28e299)

For uTP, cover connection ID zero across a same-IP UDP port move and outgoing
seed wrap at 65535. Test teardown with active NAT timers. For the cold
cross-server path, qualify a valid server route and key without an active
login. Treat transport endpoint hints as route evidence and use SecureIdent
for its own peer verification. [Buddy Pointers](RUST-FEAT-166.md) and
native IPv6 UDP traversal have separate acceptance.
[uTP port remap](https://github.com/amule-org/amule/pull/2718) ·
[uTP seed wrap](https://github.com/amule-org/amule/pull/2719) ·
[Shutdown](https://github.com/amule-org/amule/pull/2721) ·
[Cold cross-server route](https://github.com/amule-org/amule/pull/2626)

Each route defaults to automatic after its carrier and fallback proof passes.
Use the single typed setting `network.p2p.lowIdTraversalEnabled` through the
existing settings and REST/OpenAPI contract. Disabling stops new attempts and
cancels pending rendezvous. Established transfers can finish. Attempt state
is in memory.

### Same-server stream admission

Reject an unrelated QUIC Initial silently before allocating connection or
address-proof state or issuing a Retry. A recent same-server rendezvous permits
the named remote IP through this gate even when the NAT remaps its UDP source
port. Verify the authorization expires and that the expected eD2K HELLO
identity still controls attachment. Keep peer and IP admission limits active.

Qualify any wider admission rules for legacy cross-server callbacks or direct
Kad type-6 sources with the routes that need them.
[aMule QUIC admission](https://github.com/amule-org/amule/pull/2711)
[IPv6 peer discovery](RUST-FEAT-149.md) has its own acceptance.

## Reference and evidence

- Stock eMule `ac3d52e` is the TCP baseline.
  [Official aMule `c961da09`](https://github.com/amule-org/amule/tree/c961da09999de086eb9b4ae7163f5c75a2b96a0c)
  supports QUIC-only NAT-T. Its CI tests crossed dials, Kad Buddy requests, and
  clean hole-punch failure in that configuration.
  [QUIC-only support](https://github.com/amule-org/amule/pull/2697) · [Crossed dials](https://github.com/amule-org/amule/pull/2686) · [Stream reuse](https://github.com/amule-org/amule/pull/2688)
- [eMule Qt `922520a0`](https://github.com/ModderMule/emule-qt/tree/922520a0d7d46922bdfcb311600de0e41864bb2d)
  provides a two-router cone NAT success case and a randomized mapping case
  for bounded failure. Add a double-NAT case in the existing Harness.
  [NAT test rig](https://github.com/ModderMule/emule-qt/blob/922520a0d7d46922bdfcb311600de0e41864bb2d/docker/natt/natnet.py)
- Use the managed eD2K server containing upstream `26829c75` as the current
  reference. Resolve and record the exact upstream and fixture revisions for
  each qualification run.

Require hash-verified delivery in both directions with aMule and eMule Qt on
both routes. Use eMuleAI as an additional witness. Verify second-file reuse,
stock TCP behavior, cross-dial cleanup, the disable setting, strict and
permissive wrapping, identity mismatch, and tunnel-down egress protection.
Record connection success, time to first byte, throughput, whole-daemon CPU,
and peak RSS on Windows and Linux. Use focused Windows checks during the day,
hosted CI for broader builds, and the overnight window for NAT rigs and
constrained profiles. Retain fixtures and receipts under
[RUST-CI-031](RUST-CI-031.md) and [RUST-CI-006](RUST-CI-006.md).


## Reference evidence and route order

Current aMule reports QUIC payload delivery from its firewalled peer to
eMuleAI and eMule Qt through a Kad buddy. Use that as reference evidence for
the first QUIC slice. The independent same-server fixture must prove its
introduction and payload path before the Rust/aMule runs. Use the Qt router's
destination-dependent mapping case and separately verify the buddy path.

## Current aMule control-packet obfuscation

The original fixture candidate `3ccbcf24` predates protection for punches,
endpoint hints, and capability negotiation. Use the updated pin above to
qualify those control packets along with the QUIC stream. Cover both
traffic directions, split TCP/UDP egress, verified route key availability,
strict policy, bounded policy-permitted fallback, and a separately proven
stock TCP path. Record the outer eD2K protection independently of QUIC TLS.
Same-server rendezvous and Kad Buddy each need their own verified payload
receipt.

In the QUIC fixture, constrain the path to a 1,280-byte IP MTU and measure
the complete wrapped UDP payload. Current aMule leaves room for its envelope
and obfuscation by capping the QUIC payload at 1,222 bytes. Exercise both
accepted stream layouts, double NAT, and destination-dependent mapping.
For the later cross-server increment, keep the first viable source queued
while the server UDP status is pending, then exercise bounded legacy fallback.
[aMule MTU fix](https://github.com/amule-org/amule/pull/2668) ·
[aMule cold discovery fix](https://github.com/amule-org/amule/pull/2637)

## QUIC rendezvous generation at reconnect

Add the same-hash reconnect case to the later QUIC-only proof. A replaced LowID or
cached rendezvous association must not revive the retired session. Keep the staged
reference path, later Rust substitution and buddy path, and bounded failure under
destination-dependent NAT.

## QUIC port rebinding

After the initial same-server fixture passes, change the UDP source port at
the same IP during a live Rust/aMule transfer. Run both client directions and
require continuous progress and the matching payload digest. Record whether a
connection or rendezvous was recreated and whether eD2K datagram obfuscation
continued. Keep bounded address validation, binding and VPN Guard checks
active. A public IP change needs independent proof.
[aMule rebinding reference](https://github.com/amule-org/amule/commit/9b4e9d14c063a59899b06876aeede3c877a0c7ef)

## First HELLO on an outbound NAT-T dial

Official aMule merged this correction after the 3.2.0 release. The reference
checkout contains it at `f95b28756d01c0b592c4bc15759da1642eb7eb20`. Include
the first peer HELLO on an outbound dial in the next crossed-dial comparison.
Record which session owns it and verify payload delivery with the selected
native binaries. [Upstream aMule change](https://github.com/amule-org/amule/pull/2755)

### Strict obfuscation and later carriers

Qualify the pending cross-server route, protected keepalive and eligible
Kad Buddy as separate states under required obfuscation. Prove a bounded
retry after a failed round and preserve the ordinary stock TCP fallback
under its existing policy. In the later uTP slice, verify session-local
reset handling and continued verified transfer on a sibling stream.
Keep same-server QUIC as the first selected fixture.
[Pending cross-server route](https://github.com/amule-org/amule/pull/2732) ·
[Protected keepalive](https://github.com/amule-org/amule/pull/2724) ·
[Buddy eligibility](https://github.com/amule-org/amule/pull/2729) ·
[Retries](https://github.com/amule-org/amule/pull/2727) ·
[uTP reset](https://github.com/amule-org/amule/pull/2739)

## Directional stream and carrier proof

MOD-01 identifies a source-level mismatch at the pinned revisions. Official
aMule uses the dialer's single bidirectional stream for the proof exchange.
njMule opens one stream and waits for another opened by the peer. Shared
identifiers and framing do not establish a completed mixed transfer. Keep
the comparator result bound to its stream role and exact revisions.
[njMule stream setup](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/src/quic/quic_link.rs#L195-L223) ·
[aMule stream direction](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/src/QuicNgtcp2Adapter.cpp#L571-L585) ·
[aMule proof exchange](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/src/QuicNgtcp2Adapter.cpp#L638-L721)

Use the same-server fixture first. In both Rust roles verify the selected
carrier and direction, eD2K HELLO, and verified bytes. Keep the later Buddy,
direct and cross-server routes separate. MOD-02 adds isolated uTP reorder,
burst-loss and lost-tail witnesses once authorized by the existing gate.
Track recovered progress, bounded fallback and strict-obfuscation policy as
independent outcomes. [Comparator uTP test](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/tests/utp_socket_test.rs#L38-L59)

## Negotiated route witnesses

Record route, carrier, introduction role and verified transfer separately.
Ember's private QUIC and Rucio's native libp2p transport are outside the
shared negotiated eD2K contract. Compare their compatible classic behavior
in the classic tests.

| Path | Official aMule | Other clients at reviewed pins | Rust disposition and first proof |
|---|---|---|---|
| IPv6 peer TCP from server discovery | IPv4 server session carries negotiated IPv6 login, dial-back verdict and eligible IPv6 source records. Independent from IPv6 transport to the server. | eMuleQt is a protocol participant. njMule has peer IPv6 and a local verified IPv6 transfer test. Server-mediated IPv6 eligibility was not established for njMule. | #377 first. Pin a server with probe/refusal support, qualify publisher and requester, verify payload on IPv6, and prove ordinary IPv4 service after route withdrawal. [Server IPv6 contract](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/docs/IPv6_Server_Sources.md) · [njMule peer transfer](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/tests/peer_transfer_test.rs#L282) |
| IPv6 target callback and Kad discovery | Server callback is negotiated. Kad publishing and receiving use `ip6` over IPv4 Kad. Verify a reachable endpoint separately from advertised data. | njMule shares the `ip6` tag. eMuleQt also has an IPv6 UDP hint design with additional route conditions. | #377 later route increments. Exercise independent storer, stale verdict and re-verified endpoint, callback reattachment and classic fallback. Keep native IPv6 Kad/server carriage outside this decision. [aMule tag](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/src/include/tags/FileTags.h#L162) · [njMule tag](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/src/kad/kad_node.rs#L2338) |
| Same-server LowID | Managed server introduces the LowID pair. aMule gates transport and endpoint use on selected route, server evidence and policy. | eMuleQt documents specific server families. eMuleAI has an additional eServer Buddy mode, outside this intake. njMule's inspected request path delegates to a Kad Buddy. | #389 first reference fixture, then Rust participation when gated. Require two real LowID logins, same-server introduction, carrier evidence, verified bytes and a bounded failure arm. [LowID owner](https://github.com/emulebb/emulebb-rust/issues/389) · [aMule same-server](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/docs/NAT_T_Protocol.md#ed2k-server-lowid-hole-punch) |
| Kad Buddy QUIC | aMule documents successful transfers **from aMule** to eMuleAI 1.6.0 and eMuleQt 0.7.41 requesters. This is comparator-reported historical live evidence. | eMuleQt can handle same-stream and separate-stream proof replies. njMule shares the envelope and ALPN yet expects a peer-opened stream, a source-level mismatch with current aMule. | #389 second route. Qualify both directions with aMule. Treat njMule as a diagnostic comparator with a distinct stream expectation. [aMule reported live pairs](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/docs/NAT_T_Protocol.md#scope-and-interoperability-status) · [eMuleQt stream notes](https://github.com/ModderMule/emule-qt/blob/9668a50114a552f72f269c9c2ec6b4e18920f30d/docs/protocol/natt-quic.md#L121) |
| Kad Buddy uTP and carrier selection | The same documentation reports eMuleAI requesting an aMule transfer over uTP. Current aMule also has keyed frame and strict-obfuscation policy. | eMuleQt explicitly drops uTP. njMule has uTP transport and loss/reorder tests. Its generic NAT-T receiver ignores capability replies and key frames. No mixed njMule–aMule receipt was located. | #389. Separate uTP-only, QUIC-only and opt-in combined trials. Test fallback, endpoint refresh and one live winning session. Run strict-obfuscation as a separate policy lane. [aMule key policy](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/docs/NAT_T_Protocol.md#key-frame-quic-and-utp-datagram-obfuscation) · [njMule transport dispatch](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/src/peer/nat_traversal.rs#L170) |
| Direct Kad type-6 | aMule documents initiator and listener cases and describes direct mixed tests as outstanding. | eMuleQt documents direct UDP intent. Documentation describes differing eMuleAI requester behavior. njMule direct type-6 introduction was not established in the reviewed traversal path. | #389 after Buddy. No server or Buddy path in the fixture. Prove each role and show that the successful transfer actually used direct rendezvous. [aMule direct route](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/docs/NAT_T_Protocol.md#direct-nat-t-path-kad-type-6) · [Qt introducers](https://github.com/ModderMule/emule-qt/blob/9668a50114a552f72f269c9c2ec6b4e18920f30d/docs/protocol/natt-rendezvous.md#introducers) |
| Cross-server LowID | aMule documents a different introduction contract and server-version dependency. | eMuleQt describes foreign callback negotiation. No comparable njMule server route was found. | #389 after earlier routes. In each direction prove independent server identities, selected route and bytes. Keep same-server acceptance distinct. [aMule cross-server](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/docs/NAT_T_Protocol.md#cross-server-nat-callback-ed2k-server-0986) |
| Tagged SX2 | aMule supports classic fixed records plus negotiated tagged records, identity/options, and expanded LowID routes. | Qt has fixed/tagged compatibility fixtures. njMule tagged v1 decodes basic server/IPv6 tags and leaves user hash/options unset. This covers a useful partial reader. | #391. Exercise contiguous mixed records, safe handling of unknown or absent tags, classic downgrade, and no invented route or user identity. [aMule tagged layout](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/src/ExtSourceExchange.h#L45) · [njMule partial reader](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/src/protocol/ed2k/source_exchange.rs#L126) |
| Kad Buddy Pointers | aMule has pointer lookup/cache and separate native daemon tests for type-7 publication and resolution. | No independent njMule pointer receipt or equivalent role established. | #485 after #377/#389 basics. Use an independent storer, expire or rotate evidence, and preserve classic discovery and callbacks. [aMule type-7 witness](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/unittests/tests/KadBuddyPointerType7IntegrationTest.py) · [aMule resolve witness](https://github.com/amule-org/amule/blob/42652d4c4fafd71b34356cdc8fadef94d6521608/unittests/tests/KadBuddyPointerResolveIntegrationTest.py) |
