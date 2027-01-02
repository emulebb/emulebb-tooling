# emulebb-rust Release Scope

This document is the canonical human-facing product boundary for
`emulebb-rust`. It defines the client that exists today, the ordered suite
phases that may follow it, the compatibility authority for each kind of
behavior, and the gate that prevents later phases from diluting unfinished
client work.

eMuleBB Rust is the **universal eMule daemon**. It is built for
resource-efficient eD2K and Kad sharing, large libraries, and unattended
operation. Manage the headless daemon through its embedded WebUI or
authenticated REST API. Deploy the same daemon on qualified small ARM systems,
desktops, and servers. The Client ships with IPv4 eD2K and Kad.

The integrated suite is delivered in three hard-gated phases:

1. **Client** - finish and prove the eD2K/Kad client, API, WebUI, persistence,
   packaging, and supported routing modes.
2. **Indexer** - add an autonomous persistent eD2K/Kad observation index only
   after the Client gate closes.
3. **Arr** - add Torznab and the Arr-required qBittorrent compatibility subset
   only after the Indexer gate closes.

Production implementation of a later phase must not begin while the preceding
gate is open. Forward design and deterministic fixtures may be prepared only
when they do not add dormant production paths or distract from the active gate.

## Product priorities

- Admit work that improves sharing and transfer reliability, library scale
  and resource use, deployment on a declared target, the Indexer or Arr
  contracts, or security and reproducible qualification. State the outcome
  and how it will be measured in the owning backlog item.
- Keep one daemon, profile, SQLite database, and first-party control contract.
  Qualify upgrades from supported profiles and keep database structure,
  settings, and REST/OpenAPI naming consistent as they evolve.
- Tie engineering claims to evidence from exact builds. Use stock and aMule
  interoperability, security checks, API conformance, restart tests, and
  sustained load receipts. Keep the one-CPU, no-swap 50,000-file / 512 MiB
  and 100,000-file / 1 GiB container targets distinct from physical-device
  evidence. See the [qualification tiers](design/PUBLIC-FOUNDATION.md#required-proof).

## Current release boundary

Choose the latest numbered Stable release for regular use. Dated Nightly
prereleases remain available for testing. The Client phase remains the current
engineering focus. [GitHub Releases](https://github.com/emulebb/emulebb-rust/releases)

The [0.1.2 milestone](https://github.com/emulebb/emulebb-rust/milestone/8)
tracks Client fixes, upgrades from 0.1.1 and package qualification. Check the
[platform contract](#platform-contract) for the minimum inventory and the
[release workflow](https://github.com/emulebb/emulebb-rust/actions/workflows/release.yml)
for evidence from each candidate. The published release lists the packages
that passed qualification.

The [0.1.2 documentation checklist](https://github.com/emulebb/emulebb-rust/issues/721)
also covers changes integrated before milestone assignment. Reconcile the
previous Stable tag, earlier development history, merged changes, active
providers and release candidate. The [operator guides](README.md) explain
the user-visible behavior. Check [storage and recovery](reference/GUIDE-RECOVERY.md)
for upgrades, [networking](reference/GUIDE-NETWORKING.md) for route and
callback limits, and [scalability](reference/GUIDE-SCALABILITY.md) for the
workloads behind the published numbers.

For a large library, measure the number of distinct files that receive a
Kad source acknowledgement in five hours. Record how late refreshes run
and how many known hashes and keywords a separate client can find. Keep
controlled-clock estimates separate from those lookups. Compare constrained
and fast hosts, including foreground searches and transfers while the
daemon serves firewalled peers.
[Publication](https://github.com/emulebb/emulebb-rust/issues/720) ·
[Buddy capacity](https://github.com/emulebb/emulebb-rust/issues/703) ·
[Operator diagnostics](api/GUIDE-API-CONSUMERS.md#check-kad-publication-and-buddy-service)

Stable 0.1.0 was the first numbered release and established the supported
profile upgrade baseline. It included Windows 10 x86 and deferred OpenBSD ARM64.
[Stable 0.1.0](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0) ·
[Qualification run](https://github.com/emulebb/emulebb-rust/actions/runs/49967573561)

[Stable 0.1.1](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.1) improves eD2K and Kad
connections, upload queues and recovery of interrupted downloads. The dark
WebUI uses the same resource URLs on phones and desktops. OpenBSD 8.0 now
has native packages for both x64 and ARM64. The P2P data plane uses IPv4.
[Package publication](https://github.com/emulebb/emulebb-rust/actions/runs/51157752944/job/158360894732) ·
[0.1.1 milestone](https://github.com/emulebb/emulebb-rust/milestone/7)

### IPv4 client roadmap

The [transport plan](https://github.com/emulebb/emulebb-rust/issues/389)
sets the feature order. These are goals without release dates. Patch
releases focus on maintenance. The 0.1.2 client uses TCP for IPv4 peer
sessions. Its [rendezvous service](https://github.com/emulebb/emulebb-rust/issues/626)
can introduce two other peers. It adds no new local peer transport.

| Target | Planned work |
| --- | --- |
| [0.2.0](https://github.com/emulebb/emulebb-rust/milestone/9) | Improve legacy TCP callbacks, source selection, extended source exchange and Buddy discovery. |
| [0.3.0](https://github.com/emulebb/emulebb-rust/milestone/10) | Add peer transport controls, then µTP and negotiated IPv4 rendezvous. Share one eD2K session and test on small hosts. |
| [0.4.0](https://github.com/emulebb/emulebb-rust/milestone/11) | Add configurable IPv4 QUIC after µTP using the same eD2K session. Measure footprint, useful connections and fallback to TCP. |
| [0.5.0](https://github.com/emulebb/emulebb-rust/milestone/12) | Prototype opt-in IPv4 TCP simultaneous open. Test each experimental route with supporting peers. |

Revisit [IPv6 peer TCP](https://github.com/emulebb/emulebb-rust/issues/377)
after these four targets. IPv6 has no scheduled release. Recheck upstream
behavior at each step. Qualify interoperability, binding, VPN Guard,
resource limits and stock TCP fallback before enabling a new route.

## Historical Beta 3 hold and work priority (2026-11-13) { #current-operator-hold-and-work-priority-2026-11-13 }

**Beta 3 promotion was on hold at this checkpoint.** The operator separately authorized the
lean Android APK, JNI, continuous foreground service and signing work under
[RUST-FEAT-056](https://github.com/emulebb/emulebb-rust/issues/226), including additive APK publication
through existing nightlies. Published APK qualification covers emulators.
Broader physical-device qualification is tracked under the Android feature.
Play Store publication is outside scope.
The client-fix and delivery
batch in [PR #329](https://github.com/emulebb/emulebb-rust/pull/329) was published
as a [Nightly from source `6429b952`](https://github.com/emulebb/emulebb-rust/commit/6429b952eac6f19ee9bf084d3a84d5649dfba0c2).
The original Nightly download has expired.
Its complete public-byte, provenance and OCI inventory passed verification.
The later README-only [PR #330](https://github.com/emulebb/emulebb-rust/pull/330)
also proved trusted documentation-only CI on both its real PR and actual main
push `bc0f319d`; it did not produce new binaries. Balanced reliability leads
the next product implementation wave, including
the shared bounded-persistence contract under [#155](https://github.com/emulebb/emulebb-rust/issues/155).
Existing configuration, schema and client-correctness owners retain their
responsibilities; the checkpoint is evidence, not a recurring precondition for
every new branch.

The Beta 3 hold prohibited candidate selection, certification, and promotion
under [#142](https://github.com/emulebb/emulebb-rust/issues/142). Separately authorized unpublished
packaging candidates and CI-gated Nightly prereleases followed their own gates.
The [post-beta follow-ups milestone](https://github.com/emulebb/emulebb-rust/milestone/6)
retains its original issue history.

## Behavior authority

Use this precedence instead of a general promise to reproduce another client:

1. **Stock/community eMule** owns eD2K and Kad wire formats, advertised
   capabilities, network identity, interoperability state machines, and other
   externally observable stock protocol behavior.
2. **Maintained eMuleBB MFC** owns only explicitly identified non-wire
   operational defaults and ceilings plus disk and network I/O outcomes. It
   does not own Rust API, UI, settings, controller, persistence, or thread
   structure.
3. **Rust-native design** owns concurrency, memory use, batching, observability,
   internal algorithms, and async I/O where those choices preserve the first
   two authorities' required outcomes.
4. **Official aMule** leads compatibility and direction for shared extensions
   and provides optimization candidates. Each extension has a defined scope
   and qualification case. The [Protocol Policy](reference/PROTOCOL-POLICY.md#reference-clients)
   defines how to track live upstream work and weigh secondary references.

Stock wire behavior wins whenever authorities conflict. A new wire extension
requires an explicit registry entry, negotiation and downgrade rules, and a
tracked evidence disposition. See the [IPv4 client roadmap](#ipv4-client-roadmap).

The default-on `offerfiles-v1` extension is
governed by the completed RUST-CI-005 evidence matrix; any negotiation,
downgrade, stock-compatibility, or scale-evidence regression reopens the Client
gate.

## Current phase: Client

The Client is the shipped daemon, WebUI, and its deployment packages. Live
eD2K and Kad testing includes a persistent-profile campaign and exact-candidate
Windows and Linux campaigns. Current-source stock parity and release
qualification each require their own evidence.
[Live-profile campaign](https://github.com/emulebb/emulebb-rust/issues/20) ·
[Current-source parity](https://github.com/emulebb/emulebb-rust/issues/31)

### Supported surface

- **eD2K (IPv4):** server login/ident (HighID and LowID), search, source
  discovery, download and upload through the block/part protocol, hashset and
  AICH request/answer, ICH salvage, secure identification, credits, upload
  queues, UDP source reask, and server-mediated LowID callback.
- **Kad (IPv4):** bootstrap, routing-table maintenance, lookup, keyword/source/
  notes search and publish, firewall checks, LowID buddy operation, relayed
  callbacks, and the protocol-required local keyword/source/notes index.
- **Transfers and delivery:** durable piece storage, verification, resume,
  completion rehash, continued seeding, and materialization by name into the
  selected category path or configured `incomingDir`.
- **Sharing:** recursively monitored shared-folder roots. Single-file sharing
  and non-recursive roots are not supported product surfaces.
  Stock/MFC profile imports preserve and trust known eD2K/AICH hashes;
  unambiguous file metadata matches are reused without an initial rehash.
- **Control plane:** the Rust-forward `/api/v1` contract, authenticated HTTP
  operation, and the embedded SPA operations console. The MFC REST contract is
  not a compatibility constraint.
- **Persistence:** one SQLite database for identity, peers, credits, servers,
  categories, settings, searches, transfers, known/shared files, and the local
  Kad protocol index.
- **Safety:** IP and user-hash bans, IP filtering, admission controls, Kad flood
  limits, packet validation, transfer attribution, VPN diagnostics, and
  fail-visible durable-state checks.
- **Routing:** explicit direct mode and the proven Docker-over-Gluetun network-
  namespace deployment. Direct mode makes no anonymity promise. Native VPN
  binding remains experimental until its own fail-closed leak evidence exists.

The embedded WebUI is an operations console, not a recreation of the MFC GUI.
It covers health, configuration, network state, searches, transfers, sharing,
logs, diagnostics, and—when their phases ship—index and adapter state.

### Universal deployment and distribution

Native and OCI delivery consume one daemon, adjacent WebUI, authenticated
control contract and profile-ownership model. Keep writable profiles, payloads
and secrets outside versioned application installations. A package manager or
service wrapper must not become another settings authority or API bridge.
The shared deployment, configuration and database contracts landed in [Rust PR #349](https://github.com/emulebb/emulebb-rust/pull/349).

Native DEB rehearsals covered Ubuntu 24.04 and Debian 13 on x64 and ARM64.
Derive minimum OS and native-library requirements from each selected package
and its installation and lifecycle results.
[Downloads and platform evidence](reference/GUIDE-DOWNLOADS-PLATFORMS.md#dated-proof-not-a-blanket-support-claim)

Scoop uses the selected release's verified Windows ZIPs and preserves the
profile and data across install, update, and uninstall. The daemon owns
supported profile upgrades at startup. Retain matching binary and profile
pairs for rollback. [Scoop](https://github.com/emulebb/emulebb-rust/issues/324) ·
[Profile portability](https://github.com/emulebb/emulebb-rust/issues/234)

Linux-service implementation is deferred. The bounded
[#325 review](https://github.com/emulebb/emulebb-rust/issues/325) must recommend user versus system
service, identity, profile/key/data ownership, listeners, logs, clean shutdown,
profile-lock reuse and explicit enablement before implementation is considered.
It does not block later Scoop delivery and authorizes no unit installation or automatic start.

The [platform packaging roadmap](https://github.com/emulebb/emulebb-rust/issues/410) prepares
optional candidates through GitHub builds. Each target qualifies independently
before joining the nightly asset inventory. External catalog submissions and
hosted package repositories require separate approval. APT hosting, Homebrew,
AUR and Nix remain follow-up candidates.
NAS qualification reuses existing OCI images under
[#228](https://github.com/emulebb/emulebb-rust/issues/228), not a new generic Docker implementation.
BSD, Android/Fire OS and ChromeOS retain their existing owners and require
environment-specific evidence before support claims. Native Android shell
archives have their own compile/ELF evidence. APK runtime evidence is recorded
separately.
The operator's Termux launch exposed a JVM-dependent HTTPS verifier panic.
The [native CLI repair and evidence](https://github.com/emulebb/emulebb-rust/issues/328)
now include accepted source-built API 37/x86_64/16 KiB emulator TLS and
authenticated first-launch proof. Separately,
[RUST-FEAT-056](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-FEAT-056.md#current-state) records bounded
API 36/ARM64 physical execution of the source `54a5f220` signed APK: rendered
WebUI, local transfer/collision/restart and system day/night theme checks. That
candidate failed the full APK runtime matrix and was not published. The later
manual-start source `42bffd97` passed source checks and bounded physical tests
but failed full nightly qualification. Automatic boot resume and broader
runtime qualification remain tracked by environment. Use the exact build's
evidence for current Android support.
[Android packages and device evidence](reference/GUIDE-DOWNLOADS-PLATFORMS.md#android-qualification)

### Stable profile qualification { #first-stable-release }

Stable 0.1.0 and 0.1.1 use schema 150 and retain the same support floor.
Each release documents its supported profile range. Use the
[Persistence Policy](reference/PERSISTENCE-POLICY.md) for forward upgrades,
backup and recovery. The operator selects the release version and authorizes
publication.
[Updating an existing profile](reference/GUIDE-GETTING-STARTED.md#shutdown-updates-and-rollback)

- The 0.1.1 build verified in-place upgrades from 0.1.0 on Windows x64, Linux
  x64 musl and the signed Android APK. Cover other package lanes when their
  installer, service, or profile handling differs.
- Verify the existing stock eMule and eMuleBB MFC completed-library import
  with the packaged daemon and the documented Python importer. Verify
  `shareddir.dat` through the existing profile workflow. Exercise upgrading an
  existing destination before applying import on the current schema.
- The first Stable CLI covers daemon startup with optional `--profile PATH`,
  offline `settings get/set/reset`, `import profile` with optional
  `--hashes-only`, and `--help` and `--version`. Aim to preserve documented
  invocations and review changes when there is a strong need. The
  [API and UI Policy](reference/API-UI-POLICY.md) owns first-party interface changes.
- Apply the [Stable rehearsal gate](../../reference/DELIVERY-POLICY.md#pull-requests-and-completion)
  to the full selected package inventory.
- For BSD, pin guest versions and verify install and manual start on each
  selected CPU.
  Stable 0.1.1 includes native FreeBSD, NetBSD, DragonFly BSD and OpenBSD
  packages. Its DSM and QTS packages passed static checks. See
  [platform evidence](reference/GUIDE-DOWNLOADS-PLATFORMS.md) for runtime coverage.
- Collect Chromebook Crostini and Android device results separately for
  each CPU and package route.
  [Chromebook qualification](https://github.com/emulebb/emulebb-rust/issues/230)

### Frozen intentional differences

The omission and extension registries in `repos/emulebb-rust/policy` are the
machine-readable authority. The rows below are the declared intentional
differences; RUST-CI-006 remains responsible for proving that the current-head
set is complete.

| Registry ID | Disposition | Compatibility contract |
|---|---|---|
| `sx1-live-source-exchange` | Permanent omission | SX2 only; SX1 is unadvertised and live SX1 packets are ignored. |
| `ipv6-ed2k-kad` | Deferred | The current data plane is IPv4-only. [RUST-FEAT-149](https://github.com/emulebb/emulebb-rust/issues/377) tracks whether to pursue IPv6 peer TCP after all four IPv4 milestones. |
| `peer-chat-messaging` | Permanent omission | No peer chat/captcha surface; captcha is unadvertised and bounded unsolicited packets are tolerated. |
| `ed2k-preview` | Permanent omission | Preview is unadvertised; Rust neither requests nor answers peer media previews. |
| `kad-flood-lan-exemption` | Permanent omission | LAN/loopback stays flood-exempt; public peers retain stock flood controls. |
| `conn-rate-rolling-five-second-window` | Deferred behavior | The conservative rolling grant window is local and has no wire effect. |
| `offerfiles-v1` | Negotiated extension | Stock-shaped offers and stock fallback are mandatory when negotiation is absent, invalid, or rejected. |

The permanent omissions are product decisions, not client-gate gaps. Reopening
one requires an explicit scope decision and matching registry update. The
connection-rate row remains a reported defer. The extension remains default-on
under completed deterministic, stock eMule, current-aMule, reconnect,
downgrade, malformed-input, and 100,000-file scale evidence.

### Client gate

The Indexer phase cannot begin until all of the following are true:

- every active mandatory core Client item is closed or explicitly removed from
  the product; newly accepted core Client work joins this gate;
- current-head Rust parity evidence against MFC, stock eMule, and official
  aMule is reconciled with the registries and current documentation;
- there are no unresolved critical safety, data-integrity, privacy, or stock-
  wire findings;
- `offerfiles-v1` continues to satisfy the complete RUST-CI-005 evidence contract;
- the canonical API and WebUI complete status, settings, network, search,
  transfer, upload, sharing, log, and diagnostic workflows;
- Docker-over-Gluetun tunnel-down testing proves zero off-tunnel P2P egress;
- packages compile, test, install/start, serve the WebUI, perform a local
  transfer, and shut down cleanly on Windows, Linux, and macOS x64/ARM64; and
- deep bounded public-network campaigns pass on Windows x64 and Linux x64.

Optional distribution channels and additional environment qualification are
explicit expansion scope outside this phase-advancement gate. Their existing
Client phase ownership is retained; an owning issue and the
`distribution-expansion` classification record the boundary. The current
expansion owners are NAS, FreeBSD/other Unix, Android/Fire OS, ChromeOS, Scoop
and the Linux-service design review. The optional packaging roadmap is tracked
under [#410](https://github.com/emulebb/emulebb-rust/issues/410). AUR and Nix remain unactivated ideas.

This classification cannot exempt a core safety, integrity, privacy or wire
defect, remove a currently required CI check, or skip a platform selected by a
release workflow. Stable rehearsal requires its complete
current platform inventory, including macOS, both Android native compile/ELF
receipts, and the signed APK runtime evidence. Issue priority alone never
changes either gate.

Reject speculative or low-value work rather than creating ownerless expansion
items or silently deferring mandatory core work.

### Desktop and phone workflow delivery

The original WebUI rollout followed the
[unattended seeding witness](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-CI-052.md#unattended-seeding-witness).
The table preserves its workflow order and acceptance owners. The responsive
WebUI work uses one resource URL across desktop and phone.
[Responsive WebUI](https://github.com/emulebb/emulebb-rust/issues/553)

| Order | Workflows | Acceptance owner |
| --- | --- | --- |
| 1 | Search and Downloads, including result selection and Queue | [Exact result queueing](https://github.com/emulebb/emulebb-rust/issues/428), [unknown-size admission](https://github.com/emulebb/emulebb-rust/issues/431), and [native contract](https://github.com/emulebb/emulebb-rust/issues/432) |
| 2 | Overview, Sharing, Library and Uploads | [Overview and sharing](https://github.com/emulebb/emulebb-rust/issues/495) |
| 3 | Network, Servers, Kad, Categories and Friends | [Phone administration, first group](https://github.com/emulebb/emulebb-rust/issues/496) |
| 4 | Settings, Diagnostics and Logs | [Phone administration, second group](https://github.com/emulebb/emulebb-rust/issues/496) |

Retain an exact package and a result for each delivered workflow in desktop
Chromium, mobile Chromium, mobile WebKit, physical iOS Safari and physical
Android Chrome. Record the command or read and how recovery was verified.
Use [the Android and device owner](https://github.com/emulebb/emulebb-rust/issues/226) for physical
device and APK handoff evidence. Keep supported native commands and
authorization shared across both layouts.

### Historical Beta 3 qualification { #beta-increment-gate }

The Beta 3 plan required current-source parity evidence, hosted CI, a dry-run
assembly, package lifecycle checks, and a manifest of exact revisions and
artifact digests. Its fix list covered stock peer requests, SX2, large files,
standalone file status, Kad bootstrap, and Kad source publication
([RUST-BUG-187](https://github.com/emulebb/emulebb-rust/issues/370) through
[RUST-BUG-192](https://github.com/emulebb/emulebb-rust/issues/375)), plus bidirectional
[peer share browsing](https://github.com/emulebb/emulebb-rust/issues/376).

The beta increment selected Windows and Linux native x64 and ARM64 packages
and Linux OCI variants. The full Nightly used a broader inventory. RUST-CI-035
delivered the workflow aggregation and release assembly profile split.
[Beta 3 candidate tracking](https://github.com/emulebb/emulebb-rust/issues/142)

## Future phase: Indexer

The autonomous indexer is an integrated product domain, not the
protocol-required local Kad index described above. Its production work begins
only after the Client gate closes.

- Run in the same daemon and database behind an explicit internal domain
  boundary.
- Enable passive collection and bounded active replay/discovery by default.
- Persist remotely observed records until the operator deletes them; do not
  impose a product TTL or configured record/disk ceiling.
- Retain origin, observation provenance, and last-seen metadata.
- Expose `live`, `index`, and `hybrid` execution through one canonical search
  and result model.
- On low disk or SQLite write failure, pause index writes and active discovery,
  preserve normal client networking and transfers, and expose a persistent
  operator-visible fault.

The Indexer gate requires bounded network behavior, deterministic persistence
and restart coverage, search-result provenance, disk-pressure isolation, and
cross-platform packaged operation.

## Future phase: Arr

Arr integration begins only after the Indexer gate closes.

- Serve Torznab and native qBittorrent-compatible paths from the same HTTP
  listener as the first-party API.
- Keep authentication and rate controls explicit for each route family.
- Implement only the qBittorrent Web API behavior required by the supported
  Prowlarr/Sonarr/Radarr workflows; reject unsupported operations clearly.
- Translate adapter requests into the canonical search and transfer services.
  Compatibility adapters must not own parallel transfer, category, or index
  state.
- Keep selection rules, schedules, media management, and post-processing in
  external controllers.

The accepted [Public Foundation](design/PUBLIC-FOUNDATION.md) defines the
shared API and database foundation. Adapter implementation and qualification
follow their phase gates.

## Cross-phase non-goals

- Native desktop UI or a recreation of the MFC GUI.
- Proprietary peer networks and general-purpose download engines.
- Internal category-rule, scheduling, media-selection, or post-processing
  engines.
- Coordinator or federation behavior before an explicit later product phase.
- Proxy transports, native IPv6 Kad or eD2K server transport, standalone uTP,
  collection-file import/export, peer chat/captcha, peer preview, SX1, single-file sharing, or
  non-recursive shared roots.
- Compatibility layers for retired beta API, configuration, or schema shapes.
- Treating aMule behavior, qBittorrent behavior, or MFC implementation structure
  as an authority outside the explicitly defined adapter or outcome boundary.

## Platform contract

Build the universal eMule daemon for every platform where Rust and the
required operating system services can support it. Keep the daemon portable
and isolate platform differences behind narrow interfaces. Track compilation,
package creation, installation and runtime evidence separately for each
target. Describe support only to the level verified.

Each Stable release must preserve every platform, architecture, package
format and image shipped in earlier Stable releases, including packages
that were once optional. Compare the candidate with the previous published
assets and manifests. Keep a separate list of earlier downloads and their
evidence if a release missed them. Remove those entries only when the next
baseline includes them. A missing combination blocks release. Qualify new
combinations through the existing builds. They stay optional until a
required gate selects them or they ship.

For 0.1.2, keep the 175 assets from
[Stable 0.1.1](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.1)
and restore five files from
[Stable 0.1.0](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0).
Require the Universal2 macOS disk image, its manifest, the distribution
receipt and native smoke reports from Intel and Apple Silicon Macs. Keep
the two architecture-specific DMGs as well.

Qualify the three standalone Android APKs
alongside the universal APK. Evaluate ARMv7 GNU/Linux through the existing
package and guest checks, followed by RISC-V64 and PPC64LE where ready.

[F-Droid inclusion](https://github.com/emulebb/emulebb-rust/issues/226#issuecomment-8062195424)
is a 0.1.2 goal. Rehearse the ARM64 source build using public inputs, verify
the unsigned APK and scans, and test a separately signed disposable copy.
Prepare the listing, source pins and inclusion evidence before release.
Select the final commit from the public Stable tag for submission. Track
the upstream build, F-Droid signature and catalog listing separately.
Keep the [store-switching warning](reference/GUIDE-DOWNLOADS-PLATFORMS.md#android-qualification)
visible because the signing keys differ and uninstalling removes app storage.

Windows, Linux, and macOS on x64 and ARM64 remain supported release targets.
Every target requires compile/test viability and packaged runtime smoke. Deep
public-network and VPN evidence remains concentrated on Windows x64 and Linux
x64; this difference is evidence depth, not permission to ship an untested
package on another supported target.

Use the [platform guide](reference/GUIDE-DOWNLOADS-PLATFORMS.md) for the
qualified package, OS, and architecture combinations. Record emulator and
physical Android results separately.
