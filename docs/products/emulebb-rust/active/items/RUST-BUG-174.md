---
id: RUST-BUG-174
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/276
title: Require authenticated or corroborated public-IP evidence for VPN Guard
status: IN_PROGRESS
priority: Major
category: bug
labels: [rust, audit]
milestone: post-beta-follow-ups
created: 2026-11-09
source: Operator-authorized audit reconciliation and Windows/Linux Beta 3 prioritization
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/276. This local document owns the durable engineering specification and evidence.

# RUST-BUG-174 - Require authenticated or corroborated public-IP evidence for VPN Guard

## Summary

Plain HTTP is unauthenticated. The startup guard now requires an allowlisted
address from each bound STUN and HTTP probe when public IPv4 CIDRs are configured.
The two addresses may differ when the tunnel uses different TCP and UDP exits.
An unattempted or unavailable leg keeps the guard closed. Native VPN remains
experimental.

## Release Placement

Parallel follow-up; this item does not block Beta 3.

Priority: Major. Delivery lane: vpn-experimental.

## Original Audit Findings

The original audit was based on source inspection.

- `repos/emulebb-rust/crates/emulebb-ed2k/src/public_ip_probe.rs:120`
- `repos/emulebb-rust/crates/emulebb-ed2k/src/public_ip_probe.rs:153`
- `repos/emulebb-rust/crates/emulebb-core/src/vpn_guard.rs:83`
- `repos/emulebb-rust/crates/emulebb-core/src/vpn_guard.rs:118`

## Audit Provenance

- `emulebb-rust-prompt_audit_findings_reachability.md` section 2.1 / 4.1

## Acceptance Criteria

- [x] A forged HTTP answer alone cannot establish a verified configured egress verdict.
- [x] Use authenticated pinned-interface HTTP evidence or corroboration with an independent successful leg; preserve explicit failure classification.
- [ ] Exercise STUN failure plus forged HTTP, disagreeing successes and real allowed evidence without weakening interface binding.

## Dependencies And Coordination

- Parent reserves shared contracts and file ownership before assignment.

## Networking startup checkpoint

The daemon waits for the CIDR verdict before automatic P2P startup. Manual
starts use the same decision. The monitor checks the binding independently of
the external probes and discards a result from an older binding or probe.
Focused Windows tests exercise pending, failure and recovery, both directions
of probe disagreement, and stale completions.
[Startup and verification](https://github.com/emulebb/emulebb-rust/commit/02f5d3604cab18ce1420dad89eae6d3888a01b59)

Guard revocation cancels pending NAT startup and retires installed peer-only
runtimes while the local daemon stays running. The Windows regression holds the
runtime lock across route loss and verifies that the old UDP socket can no
longer send. Routing state remains available for the final snapshot.
[Shared runtime revocation](https://github.com/emulebb/emulebb-rust/commit/97883478a6f26b9390c04e8fcc090dd43ef1de0f)

A selected adapter can be missing at startup while REST stays available. The
hosted regression checks the same HTTP health instance after the exact selected
route returns and proves that a manual disconnect still takes precedence.
[Selected binding recovery](https://github.com/emulebb/emulebb-rust/commit/3275f0a7a2d96764e5b16efaa1751170290452eb)

Standalone Global keyword search now takes the admitted route and a revocation
token together, even when no shared runtime is installed. Desktop REST
continues serving while a missing default route recovers. First-run discovery
runs after local readiness and respects a manual disconnect.
[Standalone Global search](https://github.com/emulebb/emulebb-rust/commit/5071a81c52ca8752365f371d79586b1d98d34a52)
[Default route recovery](https://github.com/emulebb/emulebb-rust/commit/b874d5dd0b17133f5c8fc389e452f49c271e5047)

Selected routes use bound DNS for eD2K server operations, Kad bootstrap, STUN
and VPN Guard probes. Windows can use DNS from the admitted adapter when
explicit servers are absent. On other platforms supply non-loopback IPv4 resolver
endpoints in `network.hostnameLookup.dnsServers` for selected-route hostname
lookups. This list applies independently of the optional peer reverse lookup.
The Windows fixture proves UDP and its TCP retry use the configured resolver.
[Bound forward DNS](https://github.com/emulebb/emulebb-rust/commit/3b0c91aab100ce88f78a054c81cbbda64862bd06)

Trusted first-run discovery and operator URL imports pin each request and
redirect to the admitted interface. Installing first-run servers publishes
them to the active connection plan and preserves operator edits made during a
fetch. Windows fixtures cover bound redirects, TLS rejection, response limits,
route cancellation, and the first-run publication race.
[Bound discovery](https://github.com/emulebb/emulebb-rust/commit/4351ed6d507247b21565a8f92b33059238feca5d)

An explicit selection remains monitored with VPN Guard off. Loss revokes the
old route while local REST continues serving. The hosted Windows regression
covers adapter loss after initial admission in both guard modes.
[Selected-route monitoring](https://github.com/emulebb/emulebb-rust/commit/af85e703d2dd6a0e97d92debc13ae91996b009fd)

### Renewed tunnel address

On the [December 6 Raspberry Pi](RUST-FEAT-157.md#raspberry-pi-with-gluetun-on-2026-12-06),
Gluetun recovered from a provider reset while eMuleBB stayed waiting to rebind.
Source review found that the monitor turned the first observed address into an
implicit fixed address, even for a profile that selected only the interface.
Rust `b71ecedf` retains the exact native adapter key and resolves an
unambiguous current IPv4 on it. A configured IPv4 remains an explicit
constraint. A same-name adapter with a different native key is rejected.

Three focused Windows tests passed. They cover a renewed address and route
index, rejection of a different adapter, continued enforcement of an explicit
address, the running REST instance, and the manual disconnect fence. The
fixture covers route admission. Restoring retired peer sessions and port
leases on the real provider path still needs qualification.

### Runtime recovery after route admission

Rust `eb4089a9` retires the old sockets and waits for their NAT owner to
finish before creating a replacement. It checks the current binding and VPN
verdict before restarting. It preserves the eD2K selection mode and restores
only the requested lanes. Stopping the eD2K server during the outage leaves
Kad independent. Stopping both lanes before publication discards the
replacement. Server-list edits made during startup are included in the plan
before the replacement dials.

Fourteen focused Windows tests passed. The local recovery fixture exercises
a replacement NAT owner, restoration of both protocols, a server-list edit,
an eD2K stop while the revoked generation is still retiring, and a Kad stop
while a Kad-only replacement is preparing. Gateway leases and recovery on
the physical Hide.me tunnel remain open.

Live router and tunnel qualification still needs an exact-source staged
daemon and the approved operator-local test inputs. The fixtures above cover
the identified transitions without proving real gateway or tunnel behavior.

### Route loss before the first automatic attachment

Rust `9dfbfb39` allows one automatic retry when the first attachment loses
its admitted route. The retry waits for readmission and for any unpublished NAT
candidate to retire. The original stop generation, a Kad-only stop, shutdown,
and a server selection made by the operator still govern the attempt.
[Rust change](https://github.com/emulebb/emulebb-rust/commit/9dfbfb39aa01053eda1a49bcd2248e3e3a8d906b)

On 2026-12-07, 11 Windows Core startup checks and two daemon checks passed.
They exercised a cancelled pending NAT start during fast route loss and
readmission, local retry, operator takeover, and stop fencing. The physical
Hide.me recovery and port-lease retest remains open.

### Route loss during initial discovery

Rust `43d6e66c` gives server and Kad initialization one retry after route
readmission. A revoked permit closes the original HTTP connection even
when the same binding returns. The retry checks each domain's pending
state and runs only the work still needed. The daemon uses the same
shutdown and operator-disconnect fences as automatic peer startup.

Five Windows Core fetch checks, seven daemon discovery checks, and two
daemon startup checks passed. The fixtures use loopback transport or
embedded discovery records.
[Rust change](https://github.com/emulebb/emulebb-rust/commit/43d6e66c8ac6d424d3781582053a3d53f11668fa)

### Repeated route loss during daemon startup

Rust `3bd490e5` keeps automatic discovery and peer startup pending
across repeated route loss. Discovery revisits only the domains that
remain pending. The original shutdown, disconnect and Kad stop controls
still govern the retry. Peer attachment waits for native retirement
before any replacement starts.

Rust `d2cc6707` gives route retries a one-second interval. Automatic
startup treats a vanished admitted adapter as a route interruption
even when the inventory has yet to refresh. The daemon keeps Kad
requested and waits for the configured route to return.

Six focused Windows fixtures passed. They cover repeated discovery and
attachment loss, retry pacing, the stale adapter inventory, the stop
fences, and a concurrent operator runtime. Real Hide.me tunnel and
port-lease recovery still need the staged Raspberry Pi retest.


## Validation

Add a meaningful regression for the affected behavior. Run scoped required checks and Linux/Windows validation appropriate to the change. Record exact source revisions and evidence; do not claim audit inspection as runtime proof.

### Controlled Gluetun recovery gate

Rust `658655cc` rejects ambiguous retained adapter identities and provisions
fresh shared-namespace profiles with Gluetun's firewall as the kill switch.
VPN Guard can still be set to `block` before the daemon starts. Existing
profiles keep their saved settings. Four focused Windows binding tests and
16 Linux x64 container-profile tests passed. The local Debian package and
OCI retry produced fresh manifests at Rust `ee054002`.

Harness `663911f7` exercises changed tunnel addresses and interface indices,
authenticated REST, peer recovery, gateway-confirmed TCP and UDP NAT-PMP,
and a manual disconnect during a separate outage. Builder `50ea9067` requires
both guard modes on each native architecture and rejects the earlier
HTTPS-only receipt. It checks both address and interface index continuity
between resets. The focused Harness and Builder suites passed 32 and 35
cases respectively.

On 2026-12-07, the local native Linux x64 Debian image from Rust `ee054002`
passed with VPN Guard `off` and `block`. Each mode passed two resets of the
same Gluetun process. The synthetic `tun0` address advanced from
`10.77.0.240` to `10.77.0.241` to `10.77.0.242` and its interface index
advanced from 3 to 4 to 5. Each reset preserved authenticated REST and the
daemon process, restored eD2K High ID and Kad connectivity, and renewed both
NAT-PMP leases. The physical-interface capture recorded zero outbound
peer or discovery DNS packets. Each mode also passed a third reset with
manual disconnect, plus Kad cold restore and contact-clear preservation.
The disposable Compose resources were removed after each mode.

The local OCI index digest was
`sha256:1f0e1a80662d8f24518c1ec7165cb40e585363aa1d935cc2a5f6f04d32c248a5`.
The hosted exact-image gate on Linux x64 and ARM64, separately admitted
provider evidence, and physical deployment remain open. The Raspberry Pi
stays on its current installation.

### HTTP response admission

Rust `ba90df0f` requires a successful HTTP/1.x response and a complete
header boundary before taking an IPv4 address from the body. The bound TCP
leg still participates in independent STUN corroboration. Nine focused
Windows checks passed, including malformed framing, redirects, error
statuses and an address present only in the headers.
