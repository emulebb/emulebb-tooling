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
  Use fresh profiles across incompatible pre-stable changes. Keep database
  structure, settings, and REST/OpenAPI naming consistent as they evolve.
- Tie engineering claims to evidence from exact builds. Use stock and aMule
  interoperability, security checks, API conformance, restart tests, and
  sustained load receipts. Keep the one-CPU, no-swap 50,000-file / 512 MiB
  and 100,000-file / 1 GiB container targets distinct from physical-device
  evidence. See the [qualification tiers](design/PUBLIC-FOUNDATION.md#required-proof).

## Current release boundary

Stable 0.1.0 is public on [GitHub Releases](https://github.com/emulebb/emulebb-rust/releases).
Nightly prereleases remain available for testing. The Client phase remains the
current engineering focus. The first Stable release lists 177 assets, including
packages, checksums, manifests, and qualification evidence. It includes the
Windows 10 x86 ZIP. OpenBSD ARM64 was deferred.
[Stable qualification](https://github.com/emulebb/emulebb-rust/actions/runs/49967573561)

## Historical Beta 3 hold and work priority (2026-11-13) { #current-operator-hold-and-work-priority-2026-11-13 }

**Beta 3 promotion was on hold at this checkpoint.** The operator separately authorized the
lean Android APK, JNI, continuous foreground service and signing work under
[RUST-FEAT-056](https://github.com/emulebb/emulebb-rust/issues/226), including additive APK publication
through existing nightlies. Published APK qualification covers emulators.
Broader physical-device qualification is tracked under the Android feature.
Play Store publication is outside scope.
The client-fix and delivery
batch in [PR #329](https://github.com/emulebb/emulebb-rust/pull/329) is published
as the accepted [nightly from source `6429b952`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261113.g6429b952).
Its complete public-byte, provenance and OCI inventory passed verification.
The later README-only [PR #330](https://github.com/emulebb/emulebb-rust/pull/330)
also proved trusted documentation-only CI on both its real PR and actual main
push `bc0f319d`; it did not produce new binaries. Balanced reliability leads
the next product implementation wave, including
the shared bounded-persistence contract under [#155](https://github.com/emulebb/emulebb-rust/issues/155).
Existing configuration, schema and client-correctness owners retain their
responsibilities; the checkpoint is evidence, not a recurring precondition for
every new branch.

[Scoop (#324)](https://github.com/emulebb/emulebb-rust/issues/324) is the first accepted new
distribution lane. [Linux services (#325)](https://github.com/emulebb/emulebb-rust/issues/325) are
deferred to a bounded design review; there is no authorization to implement or
enable a service. The [Delivery Policy](../../reference/DELIVERY-POLICY.md)
owns the batch, approval, and Nightly rules. Storage and Scoop implementation
still require their accepted contracts and parent allocation.

The Beta 3 hold prohibited candidate selection, certification, and promotion
under [#142](https://github.com/emulebb/emulebb-rust/issues/142). Separately authorized unpublished
packaging candidates and CI-gated Nightly prereleases followed their own gates.
GitHub issues and Project #3 own status, priority and phase placement.

Open post-beta compatibility and polish work shares the
[`post-beta-follow-ups` milestone](https://github.com/emulebb/emulebb-rust/milestone/6).
The original milestones retain their closed issues. The Beta 3 and
post-beta suite milestones track their existing scopes separately.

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
tracked evidence disposition. [IPv6 peer TCP](https://github.com/emulebb/emulebb-rust/issues/377)
and [LowID traversal](https://github.com/emulebb/emulebb-rust/issues/389) are post-Beta 3 Client
follow-ups. Compare QUIC and uTP within negotiated LowID traversal. Enable
each route under the existing conditional rollout once its interoperability,
binding, VPN Guard, resource bounds and stock TCP fallback are qualified.
The default-on `offerfiles-v1` extension is
governed by the completed RUST-CI-005 evidence matrix; any negotiation,
downgrade, stock-compatibility, or scale-evidence regression reopens the Client
gate.

## Current phase: Client

eMuleBB Rust is an active beta led by CI-gated nightly builds from `main`.
Choose the newest dated nightly prerelease from GitHub Releases. Repeatedly
tested on live eD2K/Kad networks. Beta3 release remains under the operator
hold above while multiarchitecture/multiplatform and workspace work take
priority. Retained evidence includes the persisted
live-profile campaign recorded by
[RUST-FEAT-033](https://github.com/emulebb/emulebb-rust/issues/20) and exact-candidate Windows and
Linux campaigns from the same work. Current-head reconciliation remains tracked
by [RUST-CI-006](https://github.com/emulebb/emulebb-rust/issues/31), and immutable Beta 3 candidate
selection remains tracked by [RUST-CI-009](https://github.com/emulebb/emulebb-rust/issues/142). This
supports beta operation; it is not a stable-release certification.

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

Ubuntu 24.04 and Debian 13, each on x64 and ARM64, are the initial declared
Linux qualification targets. These are targets, not completed four-way install
or minimum-OS evidence. Derive actual ELF/libc and native-library requirements
from the selected package bytes, then qualify installation and lifecycle on
each claimed release. Existing inconsistent libc declarations do not establish
an older supported baseline; do not infer Debian 12 or Ubuntu 22.04 support.

Scoop is the first new package-manager lane under
[#324](https://github.com/emulebb/emulebb-rust/issues/324), consuming immutable verified Windows ZIPs.
Use explicitly selected beta versions, preserve complete WebUI payloads and
leave profile/data ownership unchanged. Install, update and uninstall preserve
operator state. The daemon owns supported profile upgrades at startup. Retain
matching old binary/profile pairs for rollback and select nightly versions
explicitly. [#234](https://github.com/emulebb/emulebb-rust/issues/234) owns semantic profile
portability.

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
but failed full nightly qualification. The operator subsequently expanded the
APK target to Android 12+ with safe shared-storage collision delivery, while
retaining both native Android archives. The signed Nightly APK has emulator
qualification on API 31–37. Automatic boot resume remains deferred. Broader
physical-device coverage, Fire OS, Termux UID/runtime, unavailable or
degraded-network execution, VPN behavior and the 24-hour soak remain open under
that owner. Optional environment expansion is tracked separately from the core
Client gate.

### First stable release

Before publication, the operator selects the stable version and the oldest
supported source release for profile upgrades. Qualify that baseline on
unpublished candidates. Profiles that predate the selected baseline require a
fresh profile. The operator authorizes publication.

- Qualify automatic database and settings upgrades before release under
  [RUST-FEAT-510](https://github.com/emulebb/emulebb-rust/issues/510). Follow the
  [Persistence Policy](reference/PERSISTENCE-POLICY.md) for the profile lease,
  verified backup, preservation of durable state, and recovery. Nightly
  upgrades from a stable profile retain its original stable backup. Returning
  to the stable channel requires restoring that matching binary/profile pair.
- Verify the existing stock eMule and eMuleBB MFC completed-library import
  with the packaged daemon and the documented Python importer. Verify
  `shareddir.dat` through the existing profile workflow. Exercise upgrading an
  existing destination before applying import on the current schema.
- The first Stable CLI covers daemon startup with optional `--profile PATH`,
  offline `settings get/set/reset`, `import profile` with optional
  `--hashes-only`, and `--help` and `--version`. Aim to preserve documented
  invocations and review changes when there is a strong need. The native
  `/api/v1` contract may evolve without shims. Update owned consumers, OpenAPI,
  validators and tests together. Internal refactors preserve supported
  workflows and upgrade guarantees.
- Publish numbered stable releases on GitHub as the default download under
  [RUST-CI-511](https://github.com/emulebb/emulebb-rust/issues/511), with the
  qualified full Nightly package inventory. Require the extended Nightly ports
  for the first Stable release as well. Windows 10 x86, Arch Linux ARM64, IBM Z,
  and LoongArch64 each require a package from the Stable source and matching
  platform qualification before publication. Keep dated Nightly builds
  available as on-demand prereleases.

- The planned 0.1.0 extension includes native package-manager artifacts for
  FreeBSD, OpenBSD and NetBSD on x86-64 and ARM64, plus DragonFly BSD on
  x86-64. Pin the qualified guest version for each BSD. Require each
  package's install and manual start on the matching CPU and an upgrade
  and restore witness on one CPU per BSD.
- Native DSM and QTS packages on x86-64 and ARM64 extend the existing NAS
  Compose route. The vendor packages use explicit package-manager start and
  stop controls and a private persistent data folder. For 0.1.0, require
  exact-source static package checks for these four artifacts. Matching DSM
  and QTS runtime results remain unverified and need user reports.
- Keep the signed Android APK and both Debian architectures in the release
  inventory with their normal automated checks. Collect Chromebook Crostini
  and Android device results after publication for each CPU and package route.
  [Chromebook qualification](https://github.com/emulebb/emulebb-rust/issues/230)

### Frozen intentional differences

The omission and extension registries in `repos/emulebb-rust/policy` are the
machine-readable authority. The rows below are the declared intentional
differences; RUST-CI-006 remains responsible for proving that the current-head
set is complete.

| Registry ID | Disposition | Compatibility contract |
|---|---|---|
| `sx1-live-source-exchange` | Permanent omission | SX2 only; SX1 is unadvertised and live SX1 packets are ignored. |
| `ipv6-ed2k-kad` | Beta 3 omission | The Beta 3 data plane remains IPv4-only. [RUST-FEAT-149](https://github.com/emulebb/emulebb-rust/issues/377) owns post-Beta 3 IPv6 peer TCP. |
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
release workflow. Full nightly qualification continues to require its complete
current platform inventory, including macOS, both Android native compile/ELF
receipts, and the signed APK runtime evidence. Issue priority alone never
changes either gate.

Reject speculative or low-value work rather than creating ownerless expansion
items or silently deferring mandatory core work.

### Desktop and phone workflow delivery

After the [unattended seeding witness](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-CI-052.md#unattended-seeding-witness),
deliver the embedded WebUI workflows in the following order. The Client gate
above continues to define the phase-advancement criteria.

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

### Beta increment gate

An incremental beta may be prepared while the broader Client gate remains open;
it does not authorize Indexer work or imply that every later Client item is
complete. RUST-CI-009 owns the current Beta 3 candidate certification and
depends on RUST-CI-006 current-head parity evidence, required hosted CI, complete
dry-run release assembly, packaged lifecycle checks, and a retained manifest of
exact revisions and artifact digests.

Beta 3 also requires the confirmed stock peer-request, SX2, large-file,
standalone file-status, Kad bootstrap and Kad source-publication fixes
([RUST-BUG-187](https://github.com/emulebb/emulebb-rust/issues/370) through
[RUST-BUG-192](https://github.com/emulebb/emulebb-rust/issues/375)), and bidirectional
[peer share browsing](https://github.com/emulebb/emulebb-rust/issues/376).

For Beta 3, only Windows/Linux native x64 and ARM64 packages and the required
Linux OCI variants are mandatory platform deliverables. macOS, Android/Fire
OS, ChromeOS, NAS-specific certification, and additional Unix targets continue
in parallel without blocking this beta increment. Shared safety, integrity,
privacy, policy, dependency, CodeQL, provenance, and Windows/Linux correctness
checks remain mandatory. RUST-CI-035 delivered the workflow aggregation,
release-assembly and manifest profile split; the selected workflow's actual
enforcement remains in force. Full nightly still selects its complete inventory.
Optional artifacts ship only with their own successful qualification and
explicit manifest entries.

This beta platform selection does not close the broader Client gate or
authorize Indexer/Arr implementation. The required candidate uses immutable
source revisions and retained artifact digests; separate operator approval
is still required to publish.

Candidate selection is explicit and restartable. Normal review and breaking
beta improvements continue until an immutable candidate revision is selected.
Any product or contract change after selection invalidates that candidate and
requires a new certification pass. Candidate certification does not bump a
version, create or move a tag, publish a GitHub Release or image, close a
milestone, or replace the separate operator decision to ship.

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

Windows, Linux, and macOS on x64 and ARM64 remain supported release targets.
Every target requires compile/test viability and packaged runtime smoke. Deep
public-network and VPN evidence remains concentrated on Windows x64 and Linux
x64; this difference is evidence depth, not permission to ship an untested
package on another supported target.

Use the [platform guide](reference/GUIDE-DOWNLOADS-PLATFORMS.md) for the
qualified package, OS, and architecture combinations. Record emulator and
physical Android results separately.
