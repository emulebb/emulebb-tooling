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
