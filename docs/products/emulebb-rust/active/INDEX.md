# emulebb-rust Active Backlog

This index lists only open emulebb-rust work. GitHub Project fields and issue
milestones own workflow state and roadmap placement; each linked Markdown item
owns the durable engineering spec, constraints, acceptance criteria, and
retained evidence.

## Current Operator Hold And Work Priority (2026-11-15)

The canonical [Release Scope](../RELEASE-SCOPE.md#current-operator-hold-and-work-priority-2026-11-13)
owns holds, delivery order and optional expansion boundaries. Balanced
reliability leads; Scoop is the first accepted new distribution lane; Linux
services are review-only. The [PM policy](../../../reference/PM-COORDINATION-POLICY.md)
owns the standing parallel-branch and integration-batch routine. The signed
Android 12+ APK and both native Android shell archives are already
published in [nightly `0.1.0-beta.2.nightly.20261115.g23e685b8`, from source
`23e685b87bb76db21489c9b1cc725dd0da4241c1`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261115.g23e685b8).
The release and its source-bound Android evidence are recorded under the
existing `RUST-FEAT-056` item. This publication does not lift the
Beta 3 promotion hold or expand Android support beyond the evidence recorded
there. The [closed-items index](../history/items/INDEX.md) owns durable records.
Keep existing bootstrap and writable profile ownership rules unchanged.
GitHub issues and Project #3 own status,
priority and phase placement.

## Current Authority

- Product scope and compatibility boundaries: [`RELEASE-SCOPE`](../RELEASE-SCOPE.md)
- Current architecture: [`architecture`](../design/architecture.md)
- Forward suite architecture: [`integrated-suite`](../design/integrated-suite.md)
- Forward REST contract: [`api/README`](../api/README.md)
- Code quality and test placement: [`CODE-QUALITY`](../reference/CODE-QUALITY.md)
- Backlog lifecycle: [`BACKLOG-PROCESS`](../../../reference/BACKLOG-PROCESS.md)
- Closed item records: [`history/items`](../history/items/INDEX.md)
- GitHub source and issues: <https://github.com/emulebb/emulebb-rust>

The current production phase is Client. Its mandatory core gate blocks Indexer,
then Indexer blocks Arr. Explicit optional distribution/environment expansion
retains its owning phase but does not join that phase-advancement gate solely
by being open. Required CI, the complete selected nightly inventory and
publication checks remain mandatory. Priority alone never exempts core work;
[Release Scope](../RELEASE-SCOPE.md#client-gate) owns the exact boundary.

Apply the [product priorities](../RELEASE-SCOPE.md#product-priorities) when
admitting or refining an item. Record the outcome and its evidence in the
owning item.

Stock/community eMule owns wire behavior. Maintained eMuleBB MFC owns only
explicitly identified non-wire operational limits and disk/network I/O
outcomes. Official aMule is the reference for extensions it implements within
their approved scope. Rust owns the
internal async design. The machine-readable omission and extension registries
in `repos/emulebb-rust/policy` remain authoritative for approved differences.

[Historical variant inventory #478](https://github.com/emulebb/emulebb-rust/issues/478)
owns the separate sender and receiver dispositions. [Kad legacy firewall
fallback #468](https://github.com/emulebb/emulebb-rust/issues/468) owns the
older-only requester path.

[Kad source address provenance #480](https://github.com/emulebb/emulebb-rust/issues/480) leads this protocol
intake and precedes autonomous source indexing. [Multiple Buddy serving
#308](https://github.com/emulebb/emulebb-rust/issues/308) owns bounded relay
capacity. [Buddy Pointers #485](https://github.com/emulebb/emulebb-rust/issues/485) follow IPv6 discovery and
the baseline LowID rendezvous routes after Beta 3.

## ID Policy

Rust item IDs use `RUST-<CLASS>-<NNN>` with `BUG`, `FEAT`, `REF`, or `CI`.
Allocate against both active and historical item directories; IDs are never
reused. Parked ideas are not backlog items until explicitly activated. The
pre-product migration item `CI-054` retains its stable ID as the only legacy
exception; new Rust items always use the `RUST-*` form.

## Beta 3 Release Placement

The following grouping distinguishes the Windows/Linux beta increment from
parallel work. Mandatory core Client work remains in the separate phase gate;
explicit distribution/environment expansion retains its owning phase without
independently blocking that gate. GitHub owns current status, priority and
milestone placement; the index is the navigation surface.

RUST-CI-035 delivered the platform-profile split. The selected workflow's actual
inventory and required checks remain enforced; this intake changes neither.

## Windows/Linux Beta 3 Gate

| ID | Class | Title |
|---|---|---|
| [CI-054](items/CI-054.md) | Evidence | Add native Windows Rust/MFC protocol-parity diagnostics campaign |
| [RUST-BUG-166](items/RUST-BUG-166.md) | Bug | Admit AICH recovery answers only for matching outstanding requests |
| [RUST-BUG-242](items/RUST-BUG-242.md) | Bug | Give inbound Kad search opcodes independent rate budgets |
| [RUST-BUG-243](items/RUST-BUG-243.md) | Bug | Match stock Kad contact refresh lifetimes by grade |
| [RUST-CI-006](items/RUST-CI-006.md) | Evidence | Refresh current-head stock parity evidence and reconcile docs |
| [RUST-CI-009](items/RUST-CI-009.md) | Evidence | Certify a Beta 3 candidate without publishing |

## Parallel Client Work — Non-gating for Beta 3

[Project #3](https://github.com/orgs/emulebb/projects/3) tracks priority and status.
RUST-CI-046 owns coordinated public messaging. Its remaining
release checkpoint is verification across the website, organization profile,
and Rust repository page after integration.

| ID | Class | Title |
|---|---|---|
| [RUST-CI-032](items/RUST-CI-032.md) | Evidence | Add dependency-aware early Rust checks without weakening pre-push coverage |
| [RUST-CI-046](items/RUST-CI-046.md) | Evidence | Complete coordinated public presence and release download guidance |
| [RUST-CI-049](items/RUST-CI-049.md) | Evidence | Review the Linux daemon service and ownership contract |
| [RUST-CI-051](items/RUST-CI-051.md) | Evidence | Make runtime dependencies explicit and portable packages self-contained |
| [RUST-CI-052](items/RUST-CI-052.md) | Evidence | Qualify the Rust foundation under sustained mixed load |
| [RUST-CI-054](items/RUST-CI-054.md) | Evidence | Qualify final-block takeover latency and aMule interoperation |
| [RUST-CI-055](items/RUST-CI-055.md) | Evidence | Qualify Kad checkpoint cadence and import-only lifecycle |
| [RUST-FEAT-147](items/RUST-FEAT-147.md) | Feature | Distribute verified Windows daemon packages through Scoop |
| [RUST-BUG-169](items/RUST-BUG-169.md) | Bug | Honor negotiated secure-ident V2 support and LowID challenge addressing |
| [RUST-BUG-172](items/RUST-BUG-172.md) | Bug | Omit unavailable MD4 sections from modern hashset answers |
| [RUST-BUG-173](items/RUST-BUG-173.md) | Bug | Reject file sizes outside representable ED2K hashset geometry |
| [RUST-BUG-174](items/RUST-BUG-174.md) | Bug | Require authenticated or corroborated public-IP evidence for VPN Guard |
| [RUST-BUG-177](items/RUST-BUG-177.md) | Bug | Bound remote control-plane admission and authentication abuse |
| [RUST-BUG-180](items/RUST-BUG-180.md) | Bug | Bound Kad tracker population under source churn |
| [RUST-BUG-182](items/RUST-BUG-182.md) | Bug | Honor ID3 flags before publishing derived text |
| [RUST-BUG-183](items/RUST-BUG-183.md) | Bug | Verify and upstream the PCP socket-initialization allocation leak |
| [RUST-CI-008](items/RUST-CI-008.md) | Evidence | Prove Unicode and long-path large-library behavior across platforms |
| [RUST-CI-028](items/RUST-CI-028.md) | Evidence | Make Windows manifest embedding target-aware |
| [RUST-CI-030](items/RUST-CI-030.md) | Evidence | Verify Rust FFI layouts against vendored C headers |
| [RUST-CI-031](items/RUST-CI-031.md) | Evidence | Consolidate deterministic eD2K and Kad protocol-parity testing |
| [RUST-CI-036](items/RUST-CI-036.md) | Evidence | Add issue and PR evidence templates |
| [RUST-CI-037](items/RUST-CI-037.md) | Evidence | Produce a read-only issue and release-readiness digest |
| [RUST-CI-038](items/RUST-CI-038.md) | Evidence | Report bundled SQLite version in build evidence |
| [RUST-CI-039](items/RUST-CI-039.md) | Evidence | Measure initial source discovery including hostname-added servers |
| [RUST-CI-040](items/RUST-CI-040.md) | Evidence | Verify download limits charge payload rather than control overhead |
| [RUST-CI-041](items/RUST-CI-041.md) | Evidence | Verify per-address limits when upload slots are immediately available |
| [RUST-FEAT-025](items/RUST-FEAT-025.md) | Feature | Validate conformant duplicate-block rejection diagnostics |
| [RUST-FEAT-039](items/RUST-FEAT-039.md) | Feature | Size ED2K request depth from measured RTT and bandwidth |
| [RUST-FEAT-040](items/RUST-FEAT-040.md) | Feature | Carry ED2K and Kad search metadata end to end |
| [RUST-FEAT-048](items/RUST-FEAT-048.md) | Feature | Use sparse part files without weakening capacity reservations |
| [RUST-FEAT-056](items/RUST-FEAT-056.md) | Feature | Deliver supported Android and Fire OS APKs with device harnesses |
| [RUST-FEAT-058](items/RUST-FEAT-058.md) | Feature | Certify NAS deployments across supported appliance systems |
| [RUST-FEAT-059](items/RUST-FEAT-059.md) | Feature | Support FreeBSD on x64 and ARM64 |
| [RUST-FEAT-060](items/RUST-FEAT-060.md) | Feature | Support ChromeOS through Android and Crostini lanes |
| [RUST-FEAT-061](items/RUST-FEAT-061.md) | Feature | Support illumos, NetBSD, and OpenBSD as portable Unix targets |
| [RUST-FEAT-063](items/RUST-FEAT-063.md) | Feature | Carry semantic profile state into a fresh current-schema profile |
| [RUST-FEAT-064](items/RUST-FEAT-064.md) | Feature | Address unusual native paths through lossless API locators |
| [RUST-FEAT-065](items/RUST-FEAT-065.md) | Feature | Expose AICH trust integrity and recovery health to operators |
| [RUST-FEAT-066](items/RUST-FEAT-066.md) | Feature | Weight Kad user estimates by observed firewall and version ratios |
| [RUST-FEAT-067](items/RUST-FEAT-067.md) | Feature | Define supported search text syntax and rating criteria |
| [RUST-FEAT-068](items/RUST-FEAT-068.md) | Feature | Make non-Windows legacy encoding policy explicit |
| [RUST-BUG-189](items/RUST-BUG-189.md) | Bug | Preserve eD2K SX2 hybrid IDs and callback routes |
| [RUST-FEAT-148](items/RUST-FEAT-148.md) | Feature | Serve and browse eD2K peer shared-file lists |
| [RUST-FEAT-149](items/RUST-FEAT-149.md) | Feature | Add opt-in IPv6 peer TCP through eD2K server discovery |
| [RUST-FEAT-150](items/RUST-FEAT-150.md) | Feature | Learn eligible eD2K requesters as passive sources |
| [RUST-FEAT-151](items/RUST-FEAT-151.md) | Feature | Apply bounded Smart ID to automatic eD2K selection |
| [RUST-FEAT-152](items/RUST-FEAT-152.md) | Feature | Use validated MD4 part hashes from eD2K file links |
| [RUST-FEAT-153](items/RUST-FEAT-153.md) | Feature | Qualify Kad-buddy callback for queued LowID upload promotion |
| [RUST-FEAT-154](items/RUST-FEAT-154.md) | Feature | Support stock and aMule eD2K link source hints |
| [RUST-FEAT-155](items/RUST-FEAT-155.md) | Feature | Retain bounded alternate eD2K routes for one known peer |
| [RUST-FEAT-156](items/RUST-FEAT-156.md) | Feature | Evaluate verified release discovery and opt-in updates |
| [RUST-FEAT-157](items/RUST-FEAT-157.md) | Feature | Prepare optional platform packages through GitHub builds |
| [RUST-FEAT-159](items/RUST-FEAT-159.md) | Feature | Queue selected search results together |
| [RUST-FEAT-161](items/RUST-FEAT-161.md) | Feature | Accept eD2K links with unknown size |
| [RUST-CI-056](items/RUST-CI-056.md) | Evidence | Measure aMule-inspired Kad republish seed reuse |
| [RUST-CI-057](items/RUST-CI-057.md) | Evidence | Assess negotiated eD2K LowID rendezvous |
| [RUST-CI-058](items/RUST-CI-058.md) | Evidence | Assess negotiated extended eD2K source exchange |
| [RUST-CI-059](items/RUST-CI-059.md) | Evidence | Offload pre-PR Rust builds and validation to GitHub Actions |
| [RUST-BUG-198](items/RUST-BUG-198.md) | Bug | Preserve Kad keyword load deferrals across restarts |
| [RUST-BUG-204](items/RUST-BUG-204.md) | Bug | Advertise the peer TCP port in Kad bootstrap replies |
| [RUST-BUG-205](items/RUST-BUG-205.md) | Bug | Scope restrictive Kad search work to the requested keyword |
| [RUST-BUG-206](items/RUST-BUG-206.md) | Bug | Exclude stale contacts from Kad routing replies |
| [RUST-BUG-207](items/RUST-BUG-207.md) | Bug | Retain pre-login metadata from the winning eD2K connection |
| [RUST-BUG-208](items/RUST-BUG-208.md) | Bug | Use the helper receiver key for Kad TCP firewall checks |
| [RUST-BUG-209](items/RUST-BUG-209.md) | Bug | Require verification before crediting a pinned eD2K identity |
| [RUST-BUG-210](items/RUST-BUG-210.md) | Bug | Honor negotiated eD2K UDP reask version and obfuscation |
| [RUST-BUG-211](items/RUST-BUG-211.md) | Bug | Use stock tags and UTF-8 names for eD2K server offers |
| [RUST-BUG-212](items/RUST-BUG-212.md) | Bug | Keep canonical eD2K server identity across TCP transports |
| [RUST-BUG-213](items/RUST-BUG-213.md) | Bug | Honor disabled obfuscation on eD2K server UDP |
| [RUST-BUG-214](items/RUST-BUG-214.md) | Bug | Honor Kad HELLO verification and reply envelopes |
| [RUST-BUG-215](items/RUST-BUG-215.md) | Bug | Validate Kad bootstrap responders and referred contacts |
| [RUST-BUG-216](items/RUST-BUG-216.md) | Bug | Preserve stock buddy ID order in eD2K UDP reasks |
| [RUST-BUG-217](items/RUST-BUG-217.md) | Bug | Refuse mismatched extended filename part counts without disconnecting |
| [RUST-BUG-218](items/RUST-BUG-218.md) | Bug | Enforce the live IP filter and shared bans at Kad UDP ingress |
| [RUST-BUG-219](items/RUST-BUG-219.md) | Bug | Advertise verified public endpoints consistently in Kad |
| [RUST-BUG-220](items/RUST-BUG-220.md) | Bug | Honor disabled obfuscation on inbound eD2K peer TCP |
| [RUST-BUG-221](items/RUST-BUG-221.md) | Bug | Retain eD2K credits after successful reauthentication |
| [RUST-BUG-222](items/RUST-BUG-222.md) | Bug | Keep distinct eD2K peers behind shared NAT from banning each other |
| [RUST-BUG-223](items/RUST-BUG-223.md) | Bug | Preserve an established eD2K server session on zero IDCHANGE |
| [RUST-BUG-224](items/RUST-BUG-224.md) | Bug | Use stock part geometry in version-4 eD2K UDP reasks |
| [RUST-BUG-225](items/RUST-BUG-225.md) | Bug | Select Kad request encryption from the route and negotiated version |
| [RUST-BUG-226](items/RUST-BUG-226.md) | Bug | Activate an eD2K login while another server awaits DNS |
| [RUST-BUG-227](items/RUST-BUG-227.md) | Bug | Settle Kad keyword publication using complete acknowledgement evidence |
| [RUST-BUG-228](items/RUST-BUG-228.md) | Bug | Apply the sharing gate to standalone legacy AICH root requests |
| [RUST-BUG-229](items/RUST-BUG-229.md) | Bug | Exhaust encrypted eD2K servers before automatic plaintext fallback |
| [RUST-BUG-230](items/RUST-BUG-230.md) | Bug | Decode exact Kad keyword result sizes from eight-byte BSOB tags |
| [RUST-BUG-231](items/RUST-BUG-231.md) | Bug | Require the selected Kad primary filename token in keyword results |
| [RUST-BUG-232](items/RUST-BUG-232.md) | Bug | Keep peer TCP sessions open after an invalid packed frame |
| [RUST-BUG-233](items/RUST-BUG-233.md) | Bug | Ignore unsupported eD2K EXT2 request identifiers without closing peer TCP |
| [RUST-BUG-234](items/RUST-BUG-234.md) | Bug | Use stock eD2K peer credit units for compressed transfers |
| [RUST-BUG-244](items/RUST-BUG-244.md) | Bug | Preserve observed Kad source addresses |
| [RUST-BUG-245](items/RUST-BUG-245.md) | Bug | Refresh Kad source advertisements after a verified Buddy route change |
| [RUST-BUG-246](items/RUST-BUG-246.md) | Bug | Confirm Kad UDP recovery with two distinct testers |
| [RUST-BUG-247](items/RUST-BUG-247.md) | Bug | Answer Kad UDP firewall probes consistently on established peer TCP |
| [RUST-BUG-239](items/RUST-BUG-239.md) | Bug | Preserve eD2K server UDP poll cadence across reconnects |
| [RUST-BUG-248](items/RUST-BUG-248.md) | Bug | Decode incoming eD2K server metadata consistently |
| [RUST-BUG-249](items/RUST-BUG-249.md) | Bug | Deliver peer file comments at stock upload startup |
| [RUST-FEAT-166](items/RUST-FEAT-166.md) | Feature | Qualify negotiated Kad Buddy Pointers |
| [RUST-FEAT-167](items/RUST-FEAT-167.md) | Feature | Complete Overview and sharing operations in the phone WebUI |
| [RUST-FEAT-168](items/RUST-FEAT-168.md) | Feature | Complete network and administrative operations in the phone WebUI |
| [RUST-FEAT-169](items/RUST-FEAT-169.md) | Feature | Show connection route and discovery source in Downloads |
| [RUST-FEAT-162](items/RUST-FEAT-162.md) | Feature | Assess paced eviction of full-queue eD2K sources |
| [RUST-REF-005](items/RUST-REF-005.md) | Refactor | Decompose oversized Rust modules by responsibility |
| [RUST-REF-006](items/RUST-REF-006.md) | Refactor | Consolidate Rust NAT and runtime safety internals |
| [RUST-REF-007](items/RUST-REF-007.md) | Refactor | Review Rust upload hot-path performance candidates |
| [RUST-REF-008](items/RUST-REF-008.md) | Refactor | Reduce large-library metadata and scan I/O amplification |
| [RUST-REF-009](items/RUST-REF-009.md) | Refactor | Use native storage domains for cross-platform library scheduling |
| [RUST-REF-010](items/RUST-REF-010.md) | Refactor | Bound watcher reconciliation I/O for large shared libraries |
| [RUST-REF-011](items/RUST-REF-011.md) | Refactor | Consolidate duplicated ED2K opcode and capability constants |
| [RUST-REF-018](items/RUST-REF-018.md) | Refactor | Keep shared-root filesystem work outside async state locks |
| [RUST-REF-019](items/RUST-REF-019.md) | Refactor | Offload remaining transfer and large-library CPU bursts |
| [RUST-REF-020](items/RUST-REF-020.md) | Refactor | Reuse validated incoming AICH recovery proofs within bounded ownership |
| [RUST-REF-021](items/RUST-REF-021.md) | Refactor | Reduce delivery verification reads without weakening publication authority |
| [RUST-REF-022](items/RUST-REF-022.md) | Refactor | Restrict incomplete download rechecks to verified payload ranges |
| [RUST-REF-023](items/RUST-REF-023.md) | Refactor | Move fork-only PCP ownership and route integration into consumers |
| [RUST-REF-024](items/RUST-REF-024.md) | Refactor | Replace unchecked AICH geometry narrowing with bounded conversions |
| [RUST-REF-025](items/RUST-REF-025.md) | Refactor | Replace Chrono with time |
| [RUST-REF-026](items/RUST-REF-026.md) | Refactor | Consolidate accepted content identity and download lifecycle storage |
| [RUST-REF-027](items/RUST-REF-027.md) | Refactor | Unify native contract tokens and persisted state |

## Indexer Gate

Production implementation remains blocked by the mandatory core Client gate
defined in Release Scope. Explicit optional expansion keeps its owning phase
without independently blocking that gate.

| ID | Class | Title |
|---|---|---|
| [RUST-FEAT-002](items/RUST-FEAT-002.md) | Feature | Indexer — autonomous Kad/eD2K observation index |

## Arr Gate

Production implementation remains blocked by the complete Indexer gate.

| ID | Class | Title |
|---|---|---|
| [RUST-FEAT-004](items/RUST-FEAT-004.md) | Feature | Arr integration — Torznab and qBittorrent compatibility adapters |
