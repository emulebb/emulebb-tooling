---
id: RUST-BUG-219
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/450
title: Advertise verified public endpoints consistently in Kad
status: IN_PROGRESS
priority: Major
category: bug
labels: [rust, parallel-non-gating]
milestone: ""
created: 2026-12-02
source: Stock eMule 0.72a and Rust parity review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/450. This local document owns the durable engineering specification and evidence.

# RUST-BUG-219 - Advertise verified public endpoints consistently in Kad

Kad HELLO and source publications can advertise the bound UDP port after an external-only check verifies a different public port. Stock omits the explicit UDP port tag in that state and lets receivers use the observed datagram source. HELLO and FINDBUDDY also still use the bound TCP port where bootstrap replies already use the public TCP endpoint. [Reference](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/kademlia/net/KademliaUDPListener.cpp#L103)

## Acceptance

Exercise distinct bound and public ports, both HELLO directions, source publication, and FINDBUDDY. Use current external UDP proof, cover expiry and internal-port operation, and include a stock receiver for translated routing and callbacks. Keep one endpoint authority. Related to #434 and #444.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native stock and current official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `7d79b6f3` uses the existing mapped TCP endpoint authority for Kad
HELLO requests and replies, source publication, and FINDBUDDY requests
and replies. HELLO and source publication omit `SOURCEUPORT` when a
fresh Kad UDP check for the current address and socket generation confirms
a distinct external port. Internal-port operation and expired proof keep
the explicit internal port.

The managed Windows run passed 185 selected Core tests and six local
Kad swarm cases. The protocol fixture checks distinct bound and mapped
TCP ports, both HELLO directions, UDP proof expiry, and a TCP dial to the
address advertised in a FINDBUDDY reply. The source-store fixture
preserves the observed sender port in lookup and SQLite when the tag is
absent. A native stock receiver exercising translated routing and
callbacks remains pending under #31.

### Quiet NAT mapping refresh

Compare a quiet peer whose public UDP mapping changes or expires without a
socket restart. Verify that a fresh observation belongs to the current
address and socket generation, and that expiry withdraws stale publication.
Use the same proven endpoint under [the negotiated rendezvous owner](RUST-CI-057.md).
Buddy port publication refresh remains under [#481](RUST-BUG-245.md).
[aMule mapping refresh](https://github.com/amule-org/amule/pull/2749) ·
[aMule rendezvous consumer](https://github.com/amule-org/amule/pull/2700)

## Current UDP binding and wire advertisements

Rust `d78a4baf` uses current address and binding proof for public Kad status,
Kad HELLO reachability flags, and direct source publication. Queued direct
publication rechecks the admitted binding before dispatch.

Rust `d6bf80dc` samples the endpoint before the listener's peer HELLO and
EMUINFO and the Kad firewall-helper handshakes. The UDP port comes from
current peer proof, then a live gateway grant, then the bound port. Kad
HELLO keeps the bound port during the interval before DHT synchronizes a
new live address. A fresh translated-port proof still omits
`SOURCEUPORT` in both directions.

Windows Builder passed 52 Kad publication and 11 Kad HELLO checks for
`d78a4baf`. The peer revision passed 32 eD2K HELLO, 15 callback, 18 listener
startup, and the focused Core firewall and Kad protocol checks. The
ordinary outbound and buddy HELLO sites remain part of this item, and
native translated-port stock and official aMule evidence remains under
[#31](RUST-CI-006.md).

### Peer TCP UDP advertising

Rust `54e184f7` samples the peer UDP advertisement at each supported
HELLO or legacy INFO send. The outbound and accepted peer paths, browse,
prepared probes, and Kad Buddy use the same live IPv4 reachability
selection. The existing current peer proof, gateway mapping and bound
listener supply the port in order.

Focused Windows checks cover a disconnected browse across a live IPv4
change, an expired gateway lease, peer startup, and accepted listeners.
The staged stock and official aMule campaign remains open.

### Source publication dispatch

Rust `3d503ad8` uses one current firewall observation for the route verdict
and UDP port when constructing source publication tags. The translated-port
case keeps the same public binding and open verdict while omitting the stale
internal `SOURCEUPORT`. Twelve focused Windows Core cases passed, including
stale-binding and relay coverage.
