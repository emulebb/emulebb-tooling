# eMuleBB Rust architecture

The daemon keeps working after you close the browser. One asynchronous
Rust process owns eD2K and Kad sessions, file transfers and the profile.
The included WebUI and external controllers use the same authenticated
[REST API](../api/GUIDE-API-CONSUMERS.md) under `/api/v1`.

## How the daemon shares a small host

| What the operator sees | What the daemon does |
|---|---|
| A busy share scan can coexist with transfers. | Schedules storage and peer work independently. Hands off work through bounded queues and reports pressure when capacity runs out. CPU and disk are still shared. |
| Large libraries can be browsed a page at a time. | Uses shared indexes for lookups and cursor pages on large collections. Native folder watching can update individual files. A missed event or a scan error can require reconciliation. |
| A restart can reuse completed work. | Commits related metadata changes together in SQLite, then reconciles saved state with the files that are actually present. [Recovery](../reference/GUIDE-RECOVERY.md) explains the limits. |
| A quiet installation can wait for work. | Wakes on channel messages, network events and timers. Protocol refreshes, connectivity checks and scheduled scans can still run while the browser is closed. |
| Controls and diagnostics agree on who owns an operation. | Keeps mutable protocol state with its owner. Other tasks send requests and read snapshots. A request can finish after its caller disconnects. |

See [measured workloads](../reference/GUIDE-SCALABILITY.md) for the host
limits, job states and results of controlled runs. The
[planned suite](integrated-suite.md) describes longer-term work.

The [daemon design principles](../../../active/PRODUCT-DIRECTION.md#daemon-design-principles)
define how to review scheduling, ownership, persistence, bounded API reads,
idle execution and the cost of deployment. A subsystem can have an independent
schedule within the same process. Use the existing runtime and wake it on
events or deadlines. Keep one authoritative owner for each mutable state.

### Search under load

The daemon passes global eD2K UDP hits to a bounded result channel.
It keeps the dispatch counts and receive outcome without retaining
a second copy of every hit. A later receive error can coexist with
useful earlier results. [Search status](../api/GUIDE-API-CONSUMERS.md)
helps distinguish a failed dispatch from a search that returned no matches.

A server can send a final TCP search page after the caller has stopped
waiting. The session drains that page or replaces the connection before
assigning another query. A valid page starts a one-second wait for a new
keyword query on that connection. The timer leaves callbacks and file
publication free to run.

Kad can use a required phrase to choose a lookup word for a query with
alternatives. The daemon decodes the search expression once per lookup.
One reported name must satisfy both the whole lookup word and the
expression before the file counts against the distinct result limit.
This keeps a substring match from displacing a later whole-word hit.

Kad search results and their observations are persisted separately from
the optional AICH votes used when starting a download. The vote budget
covers at most 512 file hashes and 1 MiB of estimated evidence per search.
A busy search can retain fewer hashes. The daemon sheds whole groups
so removing individual votes cannot create false agreement. This keeps
optional evidence from displacing the final status write.

The diagrams below are layered from the outside in: workspace crate graph →
runtime composition → eD2k internals → Kad DHT stack → persistence.

---

## 1. Workspace crate dependency graph

The 18 workspace crates have 42 direct local dependencies at Rust
[`1ef1b55b`](https://github.com/emulebb/emulebb-rust/tree/1ef1b55b7b58584b1cf6973168c27354f261c535/crates).
The graph excludes test-only dependencies.

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 55, 'rankSpacing': 70}}}%%
graph TD
    android[emulebb-android] --> daemon[emulebb-daemon<br/>bin: emulebb-rust]
    daemon --> core[emulebb-core]
    daemon --> diagnostics[emulebb-diagnostics]
    daemon --> ed2k[emulebb-ed2k]
    daemon --> index[emulebb-index]
    daemon --> kaddht[emulebb-kad-dht]
    daemon --> kadproto
    daemon --> meta[emulebb-metadata]
    daemon --> rest[emulebb-rest]
    daemon --> settings[emulebb-settings]

    rest --> core
    rest --> diagnostics
    rest --> meta
    rest --> settings

    core --> diagnostics
    core --> ed2k
    core --> index
    core --> kaddht
    core --> kadproto[emulebb-kad-proto]
    core --> kadrouting[emulebb-kad-routing]
    core --> meta
    core --> settings

    ed2k --> diagnostics
    ed2k --> kaddht
    ed2k --> kadnet[emulebb-kad-net]
    ed2k --> kadproto
    ed2k --> meta
    ed2k --> upnp[emulebb-miniupnpc]
    ed2k --> pcp[emulebb-pcpnatpmp]
    ed2k --> settings

    index --> kadproto
    index --> meta
    meta --> settings

    kaddht --> kadproto
    kaddht --> kadrouting
    kaddht --> kadnet
    kadnet --> diagnostics
    kadnet --> kadproto
    kadrouting --> kadproto

    upnp --> upnpsys[emulebb-miniupnpc-sys]
    pcp --> pcpsys[emulebb-pcpnatpmp-sys]
    tools[emulebb-tools<br/>bin: emulebb-nat-diagnostic] --> ed2k

    classDef leaf fill:#e8f0fe,stroke:#4285f4;
    class diagnostics,kadproto,settings,upnpsys,pcpsys leaf;
```

**Legend**

- `emulebb-daemon` provides the daemon library shared by the native and
  Android entry points. The main binary starts in
  `crates/emulebb-daemon/src/bin/emulebb-rust.rs`. The crate also defines
  `emulebb-profile-init` and, with the `packet-diagnostics` feature,
  `emulebb-rust-diagnostics`.
- `emulebb-android` — Android JNI host for the shared daemon.
- `EmulebbCore` in `crates/emulebb-core/src/lib.rs` owns live session state
  and coordinates the subsystems.
- `emulebb-rest` — axum router + handlers/DTOs over the core.
- `emulebb-ed2k` — the eD2k protocol + transfer engine + NAT.
- `emulebb-kad-*` — the Kademlia stack, split into `proto` (wire), `routing`
  (k-buckets), `net` (UDP RPC), `dht` (the node).
- `emulebb-index` — local Kad keyword/source index + snoop queue.
- `emulebb-metadata` — SQLite persistence for typed product state.
- `emulebb-settings` — typed product settings and declaration-derived public metadata.
- `emulebb-diagnostics` — bounded JSONL diagnostics shared across the process.
- `emulebb-pcpnatpmp[-sys]` — PCP v2/v1 and NAT-PMP v0 FFI;
  `emulebb-miniupnpc[-sys]` — UPnP IGD FFI; `emulebb-tools` — the
  standalone NAT diagnostic binary.

---

## 2. Runtime composition & request data flow

How the process is assembled at boot and how a REST request flows into the live
network subsystems. `EmulebbCore` and the per-session `Ed2kRuntime` are
defined in `crates/emulebb-core/src/lib.rs`.

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 45, 'rankSpacing': 80}}}%%
graph TB
    cfg[DaemonProfile<br/>--profile dir<br/>emulebb-rust-settings.toml] --> boot[daemon::run]
    ctrl[External automation<br/>controllers / scripts] -->|REST| router

    boot --> coreobj[EmulebbCore]
    boot --> router[axum Router<br/>/api/v1/*]
    router -->|invokes| coreobj

    subgraph stores[boot opens / builds]
        direction LR
        sqlite[(SQLite<br/>MetadataStore)] ~~~ idx[FileIndex] ~~~ vpn[VpnGuardMonitor]
    end
    boot --> stores

    subgraph state[EmulebbCore state]
        direction LR
        tr[Ed2kTransferRuntime] ~~~ rt[Ed2kRuntime] ~~~ kls[KadLocalStore] ~~~ snoop[SnoopQueue] ~~~ sdm[SharedDirMonitor] ~~~ reach[ExternalReachability]
    end
    coreobj --> state

    subgraph live[Ed2kRuntime — live handles]
        direction LR
        srv[Ed2kServerState] ~~~ dht[DhtNode] ~~~ nat[NatManager] ~~~ search[SearchHandle] ~~~ fw[KadFirewallState]
    end
    state --> live

    subgraph net[external network]
        direction LR
        eserver[(eD2k server)] ~~~ kadnet[(Kad network)] ~~~ peers[(eD2k peers)] ~~~ gw[(NAT gateway)]
    end
    live -->|TCP / UDP · UPnP / STUN| net
```

**Legend**

- `daemon::run` reads `DaemonProfile` from the fixed profile directory, opens the
  `MetadataStore`, builds the `FileIndex` and `EmulebbCore`, then serves the axum router
  (`router_with_shutdown`) — see `crates/emulebb-daemon/src/lib.rs`.
- `EmulebbCore` holds the persistent pieces (`metadata_store`, `index`,
  `ed2k_transfers`) and the optional live session `ed2k_runtime`, plus the Kad
  local store, snoop queue, shared-directory monitor and `ExternalReachability`
  (public IP + advertised ports). `crates/emulebb-core/src/lib.rs:297`.
- `Ed2kRuntime` is created on connect and torn down on disconnect; it bundles the
  server search handle, server state, the `DhtNode`, the Kad firewall verdict,
  and the `NatManager`. `crates/emulebb-core/src/lib.rs:239`.
- All routes are defined in `crates/emulebb-rest/src/routes.rs`
  (`/api/v1/app`, `/status`, `/transfers`, `/uploads`, `/servers`, `/kad`,
  `/searches`, `/library/roots`, `/library/scan`, `/categories`, `/friends`, `/logs`, …).
- `VpnGuardMonitor` enforces the optional VPN-binding guard
  (`crates/emulebb-daemon/src/vpn_guard_monitor.rs`).

---

## 3. eD2k subsystem internals (`emulebb-ed2k`)

The eD2k crate splits into the server session, the peer-to-peer TCP protocol, the
local transfer engine, the UDP source-reask client, and the NAT/reachability
stack. Module groups map to directories under `crates/emulebb-ed2k/src/`.

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 40, 'rankSpacing': 70}}}%%
graph TB
    subgraph server[ed2k_server — server session]
        direction LR
        s_sess[session / driver] ~~~ s_pkt[packet codec / handler] ~~~ s_search[keyword / source / callback search] ~~~ s_udp[udp_runtime] ~~~ s_met[server_met / list]
    end

    subgraph tcp[ed2k_tcp — peer protocol]
        direction LR
        t_hello[hello / identity<br/>secure ident] ~~~ t_dl[download session<br/>blocks · window · aich_req] ~~~ t_listen[listener session<br/>upload_queue · payload] ~~~ t_codec[codecs<br/>file_desc · hashset · src_exchange] ~~~ t_tx[transport · obfuscation]
    end

    subgraph transfer[ed2k_transfer — local engine]
        direction LR
        x_coord[download_coordinator<br/>pick · throttle] ~~~ x_uq[upload_queue<br/>admission · score · credit] ~~~ x_store[piece_store · block_bitmap] ~~~ x_aich[aich<br/>tree · recovery · trust] ~~~ x_deliver[deliver · ban_store · ipfilter]
    end

    subgraph udpreask[ed2k_client_udp — UDP source reask]
        direction LR
        u_rt[runtime / service] ~~~ u_reg[registry · source_set · state] ~~~ u_buddy[buddy_relay]
    end

    subgraph natstack[NAT / reachability]
        direction LR
        n_nat[nat<br/>MiniUPnPc → PCP / NAT-PMP] ~~~ n_stun[stun] ~~~ n_reach[reachability] ~~~ n_kfw[kad_firewall]
    end

    natstack --> tcp
    server --> transfer
    tcp --> transfer
    udpreask --> transfer
```

**Legend**

- `ed2k_server/` — TCP/UDP session with the eD2k server: login, keyword/source
  search, callback requests, `server.met` handling.
- `ed2k_tcp/` — the peer wire protocol: hello/secure-identification, the
  download session (block requests, request window, AICH part requests), the
  listener session (upload queue + payload serving), packet codecs, and protocol
  obfuscation over `transport`.
- `ed2k_transfer/` — the local transfer engine independent of any single peer:
  the shared download coordinator + per-file source picking + throttle, the
  upload queue (admission/score/credit), the piece store + block bitmap, AICH
  tree/recovery/trust, hashset/manifest, finished-file delivery, and the ban
  store. Core admits download work against shared transfer and storage
  budgets. Per-transfer tasks drive the individual exchanges.
- `ipfilter.rs` builds the IPv4 range index from a local file. The loader
  reads and hashes the file incrementally. It swaps the shared index
  only after the entire file has been read and decoded.
- `ed2k_client_udp/` — UDP source reask: registry, source set, runtime/service,
  and buddy relay for firewalled peers.
- NAT stack: `nat/` (MiniUPnPc first by default, route-filtered PCP/NAT-PMP fallback),
  `stun`, `reachability` (the resolved public IP/ports), and `kad_firewall`
  (UDP/TCP firewall verdict). One serialized manager task owns the initial
  mapping and renewals; status exposes the negotiated mapping protocol.

### Server publication

Classic HighID offers that include a literal TCP port use the port from
the selected server's current callback assignment. A server that negotiated
`OP_RECHECKFIREWALL` can check a changed port within the same session.
The daemon waits for evidence tied to that listener before updating
offers. A repeated HighID alone cannot confirm a changed port. A legacy
session can reconnect when idle under the existing reconnect policy.

A late first valid publication policy can reduce the next packet size or extend
the minimum wait. After negotiation falls back to the legacy schedule,
the daemon keeps the 60-second minimum and measures any longer interval
from the last send. A policy update alone does not queue a file.

### Source ownership and reask invariants

- `download_source_registry.rs` is the peer-keyed source authority across all
  transfers. It leases one peer to its best eligible file, enforces one active
  relationship per peer, and redirects a No Needed Parts outcome to the best
  other wanted file. At a clean file boundary, `direct_file_selector.rs`
  can reserve a second eligible download on the same connection. The
  socket keeps a single owner. The next file needs storage and connection
  capacity, a current route and fresh negotiation with the peer. Each file
  keeps its own accounting.
- Core keeps one Kad reask deadline and one review entry per file hash.
  A first request starts a one-hour cooldown. Subsequent requests add an hour
  up to seven hours. Removing and re-adding a file cannot skip an outstanding
  cooldown. Each cleanup turn checks up to 64 due entries against the durable
  active job index, including waiting downloads. It retires expired, inactive
  entries after outstanding lookup owners have settled.
- Usable Kad replies enter the current job's registry immediately. The final
  750 ms reply window begins only after the last scheduled send has settled
  and a usable reply exists. The source limit, cancellation and overall
  deadline still end the walk. A confirmed zero sends across all attempts
  restores the prior multiplier and permits a retry after 30 seconds. Missing
  dispatch evidence keeps normal pacing.
- Each job in a server reply has its own generation check. Endpoint updates
  commit in arrival order in groups of at most 32 rows and 8 KiB per job.
  A paused or replaced job cannot discard other jobs' results. Remembered
  sources share a single registry cleanup per page, with lease checks for
  each endpoint.
- `ed2k_client_udp/` owns the client UDP socket, opcode-context dispatch,
  pending anti-spoof correlation, source state, reciprocity, and LowID buddy
  relay. Each transfer owns its reask cadence; UDP-eligible queued sources
  release TCP and retain queue position through stock-framed datagrams, with a
  bounded TCP reconnect fallback when UDP is unavailable.
- `enable_udp_reask` is on by default. The closed
  [`RUST-FEAT-001`](https://github.com/emulebb/emulebb-rust/issues/1) record owns the protocol
  detail, phased implementation history, and deterministic live evidence.

---

## 4. Kad DHT stack (`emulebb-kad-*` + `emulebb-index`)

The Kademlia implementation is split across four crates by concern, with the
local index crate consuming and feeding it.

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 40, 'rankSpacing': 75}}}%%
graph TB
    subgraph proto[emulebb-kad-proto — wire types]
        direction LR
        p_pkt[packet codec / types] ~~~ p_id[node_id · hash · tag]
    end

    subgraph routing[emulebb-kad-routing]
        direction LR
        r_table[table · zone · contact] ~~~ r_maint[maintenance]
    end

    subgraph net[emulebb-kad-net — UDP transport]
        direction LR
        n_rpc[rpc<br/>receive_loop · outbound · peer_state] ~~~ n_obf[obfuscation] ~~~ n_rate[rate_limit] ~~~ n_tx[transport · socket_opts] ~~~ n_track[tracker]
    end

    subgraph dht[emulebb-kad-dht — DhtNode]
        direction LR
        d_boot[bootstrap] ~~~ d_search[search · traversal] ~~~ d_pub[publish] ~~~ d_route[routing · concurrency · legacy_challenge]
    end

    subgraph idx[emulebb-index — local Kad index]
        direction LR
        i_store[kad_store<br/>keyword · source · notes · size_tags] ~~~ i_snoop[snoop_queue] ~~~ i_expr[kad_search_expr · publish_snapshot]
    end

    proto --> routing
    proto --> net
    routing --> dht
    net --> dht
    dht --> idx
```

**Legend**

- `emulebb-kad-proto` — the wire foundation: packet codec/types, 128-bit node id,
  hash, and tag encoding. No internal deps.
- `emulebb-kad-routing` — the k-bucket routing table (`table` / `zone` /
  `contact`) and its periodic `maintenance`.
- `emulebb-kad-net` — the UDP RPC layer: receive loop + outbound requests + per
  peer state, Kad obfuscation, rate limiting, the raw transport/socket options,
  and the tracker.
- `emulebb-kad-dht` — the `DhtNode` tying it together: bootstrap, iterative
  search/traversal, publish, routing, concurrency, and legacy challenge handling.
- `emulebb-index` — the local Kad store (keyword/source/notes/size-tag entries),
  the snoop queue (observed publishes), and the search/publish expression +
  snapshot helpers that the `emulebb-core` `kad_*` modules drive.

### Kad publication and relay budgets

The daemon indexes source and keyword deadlines incrementally. It gives
overdue work priority and reserves turns for new files. It checks current
share membership again before publishing. The scheduler uses recent service
times, eligible entries, host resources, upload capacity and current routes
to choose how many searches to start. Every lookup and STORE still passes
through the work-class pacer, global pacer and destination tracker. The
IPv4 tracker keeps at most 8,192 sends per minute and reserves 512 for
foreground work. This bounds sustained publication at 128 packets per second
before per-address limits or competing traffic.

The scheduler checks current file eligibility and groups up to 150 matching
files per keyword search. A short per-target pause gives destination budgets
time to recover between groups. Per-file refresh times and remote load
deferrals are tracked separately. A local refusal can return work to the
queue. A timeout can also mean that a peer accepted a packet and the
response was lost. If a catalog update causes the sender to omit a file
from a keyword packet, the remaining files can still receive credit.
The omitted file needs a fresh admission, even if the update leaves the
file available.

The publisher tracks up to 131,072 file hashes in one table. One byte of
flags per hash records source and keyword attempts, prior clocks and
acknowledgements separately. Five-hour intervals follow the publisher’s
monotonic clock. A late wake records a single summary and skips elapsed
intervals without replaying work. Check a hash and a distinct search term
independently before concluding that other peers can find the file.

For inbound Buddy service, the transfer owner publishes the connection
budget, upload limit and operator setting together. Pending offers consume
the same budget as attached peers. A positive reduction lets existing
relationships drain. Disabling service revokes their generation. The
daemon can still acquire an outbound Buddy of its own.
[Operator controls](../api/GUIDE-API-CONSUMERS.md#check-kad-publication-and-buddy-service)

Profile schema 164 starts fresh profiles with automatic connection, list
downloads and optional public STUN probes off on every platform.
The [settings migration](SETTINGS-TARGET.md#default-resolution) preserves
explicit choices. For unset keys the upgrade records the old automatic
connection default on every platform and the old list and STUN defaults
on non-Android systems. The settings edit revision stays unchanged.

Profile schema 163 accepts an optional `sharing.kadBuddyTcpKeepalive`
override. The upgrade leaves the key unset. The default requests TCP
keepalives when a new Buddy relationship starts.

Profile schema 162 keeps up to two automatic UPnP port preferences.
Each row holds the transport, the external port, the verification time
and a digest of the gateway, service, LAN and WAN addresses and local
listener. Separate Kad TCP and UDP verdicts qualify the two rows.
The SQL owner coalesces changes and clears obsolete rows in the same
transaction as a change to relevant network settings. Entries expire
after 24 hours. No lease, HighID or router credential survives in this
table.

Profile schema 161 records when a direct listener last supplied data
that contributed to a verified part. A partial unique index allows one
preferred listener per download and authenticated identity. A transaction
switches the preference only after an outbound connection proves the
expected peer and file. Hints, incoming callbacks and old part maps
cannot establish it. Older profiles start with no preferred listeners.
After 30 days the preference expires independently of rediscovery.

Profile schema 160 adds an optional `network.publicStun` override.
The 159 to 160 step leaves it unset. The daemon applies changes on restart.

Profile schema 159 accepts the optional live `network.rememberKadBuddies`
override. Existing profiles retain the default of remembering candidates.
Disabling it clears saved Buddy hints in the settings transaction. A
checkpoint rechecks the persisted preference inside its transaction so a
delayed shutdown cannot restore those rows. Recovery counters belong to
the running network and never go into the profile.

Profile schema 158 permits the optional `network.autoSeedDiscovery`
override. The 157 to 158 step preserves the settings document and its edit
revision. Local discovery imports accept up to 8192 bytes per file and
store accepted records in SQLite. A valid empty list records an operator
choice. A list with no eligible records
does not suppress an initial fetch on the next enabled startup.

Profile schema 156 adds two optional keys to the existing settings document.
The upgrade preserves sparse overrides and the settings revision. Adaptive
budgets and observations belong to the running network. A separate
finalization lock protects the last Kad save during shutdown, so the
persistence owner can still publish committed live settings.

Profile schema 157 adds an empty `kad_buddy_candidates` table. No old
routing contact or publication receipt becomes an authorized Buddy. A
clean Kad shutdown checkpoints up to 16 previously verified outgoing
peers in the profile. Each hint expires 14 days after verification.
Duplicates by peer hash or IP replace older entries. Three unanswered
attempts, a conflicting response or a failed handshake retire a hint.
Candidate history is a starting point for discovery. It never authorizes a callback.

An admitted search for our own Buddy can spend up to five of its ten
requests early. An eligible peer must match an existing routing seed's
UDP and TCP endpoints within the usual search tolerance. The local Kad
and client identities, public and bound IPv4 and selected route must
still match. Dispatch checks current reachability, filters, bans, retry
deadlines and packet budgets. An unanswered peer goes to the back of
the queue. Ordinary discovery retains at least half the requests.
Only a fresh response followed by a verified TCP handshake can activate
a relay or authorize source publication.

---

## 5. Persistence / metadata (`emulebb-metadata` + `emulebb-index`)

All durable state lives in a single SQLite database fronted by `MetadataStore`,
with typed sub-stores. The runtime objects are hydrated from these on boot.

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 50, 'rankSpacing': 70}}}%%
graph TD
    db[(SQLite DB<br/>fresh schema)] --> store[MetadataStore]
    store --> id[identity_store]
    store --> peer[peer_store]
    store --> prof[profile_store — settings]
    store --> srch[search_store]
    store --> xfer[transfer_store]
    store --> local[verified local content and root memberships]
    store --> history[download history]
    store --> kpub[kad_publish_store]

    store --> fileidx[FileIndex<br/>emulebb-index]
    prof -.->|load_core_state| corestate[CoreState in EmulebbCore]
    xfer -.->|load_or_create| trt[Ed2kTransferRuntime]
    kpub -.->|hydrate| kls[KadLocalStore]
```

**Legend**

- `MetadataStore` (`crates/emulebb-metadata/src/store.rs`) wraps the rusqlite
  connection. The runtime requires the schema defined in `schema.sql`.
  Before opening it, the daemon [backs up and upgrades supported older profiles](../reference/GUIDE-RECOVERY.md#upgrade-to-012).
  An unsupported or incompatible database stops startup. Keep the original
  profile for recovery. The schema uses the stable family identifier
  `emulebb.metadata`, a singleton version marker, strict ordinary tables and
  checked Rust numeric mappings.
  Startup compares SQLite structural descriptors against the current schema
  before accepting a marked profile. Composite-key hash and association tables
  use `WITHOUT ROWID`; child foreign keys have supporting indexes.
- Typed sub-stores: identity (user hash / secure-ident keys), peers, profile
  settings, searches, active downloads, verified local content, shared-root
  memberships, download history, and the Kad publish cache. Delivered downloads
  become local content; their transfer rows and internal piece stores are
  retired after crash-safe cleanup. Download history remains path-independent.
  Transfer geometry and presentation belong to `transfers`; they do not
  redefine verified local presentation. Accepted content and completion history
  reject conflicting sizes, while incomplete downloads can still learn their
  provisional metadata. Hashes use binary storage, unsigned search bounds use
  ordered eight-byte values, and lifetime counters saturate at SQLite's signed
  integer maximum.
  Search, transfer, and Kad snapshots reconcile changed rows instead of deleting
  unchanged collections. Root scans withdraw only missing memberships, and
  observation-only name updates leave FTS entries untouched.
  Library pages seek a connection-local path projection. A durable evidence
  revision and a session-verification revision invalidate it transactionally,
  including changes from other connections. This projection grants no serving
  authority. Regression fixtures cover 100,000 distinct files and 100,000 aliases
  of one hash, cursor ordering, and fingerprint/root invalidation.
- On boot the core reads settings via `profile_state::load_core_state`,
  rebuilds the `Ed2kTransferRuntime` from the transfer store, and hydrates the
  `KadLocalStore` from the Kad publish cache in
  `EmulebbCore::new_with_network_catalog_mode`. A keyword row needs at
  least one unexpired publisher. Its lifetime ends no later than the
  last supporting vote. An older cache row without publisher evidence
  is skipped and the next reconciliation removes it. Unnamed votes
  can still carry AICH roots. These checks affect cached peer records
  independently of the user's shares and download queue.
- Incoming keyword publications count each distinct file hash once
  per target. Different sizes for the same hash consume separate global
  slots. A packet shares one scan of that target's hashes. A refused
  insertion leaves live records in place and keeps the reply at load
  100 even if another item in the packet can refresh an existing row.
- Recursive-root consolidation belongs to the core and is shared by stock
  archive apply, native directory-list import, UI/API additions, and bulk root
  replacement. Descendants do not become separate explicit roots when their
  configured parent already covers them. Mandatory Incoming/category origins
  remain separate from editable explicit-root intent.
- Stock/MFC export belongs to Python. The portable SQLite archive
  (`emulebb.profile-exchange.v2`) retains known records, matched target paths,
  configured roots, and complete AICH recovery leaves. Rust opens it read-only
  and explicitly applies matching records directly into live metadata. There
  are no native `imported_` tables or startup/reload staging lookups.
- Explicit apply validates source name/size/mtime against the current file,
  captures a native fingerprint without payload hashing, and merges bounded
  batches. Conflicting live path/content bindings are reported without replacing
  accepted state. Records without matching accessible paths remain exclusively
  in the archive for an explicit retry. Existing live preferences and richer
  compatible hashsets survive repeated imports.
  Protocol validators check imported part hashes against their advertised
  ED2K/AICH identities using metadata alone. Typed content conflicts permit
  individual retries; storage failures propagate. The Python operator keeps
  an external digest baseline to prove preservation of rejected existing data.
- Native metadata retains complete AICH recovery sets by master hash and file
  size, with packed block hashes and a part root per eD2K part. Only accepted
  live content receives imported recovery sets. The existing combined MD4/AICH
  ingest and completion pass retains leaves without another payload read.
  Native content and successful recovery caching share one transaction, with
  optional cache rejection isolated by a savepoint. Download finalization saves
  recovery before publishing completion. Optional recovery failures still
  permit MD4 completion; missing live recovery coverage is queryable without
  payload reads or automatic repair hashing.
- `import profile` applies an explicit stock/MFC archive while the daemon is
  stopped. The Python operator verifies native bindings and imported hash
  metadata without starting scans or networking. Root management and scans use
  REST/WebUI; ordinary scans retain native fingerprint checks and cached hash
  reuse. Explicit archive import and runtime access remain separate operations.
- Recovery responses use the requested part's leaves and upper-tree part
  roots. Current native file eligibility and fingerprint checks still apply.
  Missing or rejected recovery data returns protocol recovery-unavailable;
  startup and peer requests never trigger AICH payload hashing. Two admitted
  reconstruction jobs and a 64 MiB byte-accounted proof cache bound recovery
  work independently of shared-library size. Duplicate in-flight work returns
  unavailable while the first response is computed. Cached proofs are keyed by
  content, never paths, and are reused after subsequent eligibility checks.

---

## Where to read next

- REST contract: [`api/REST-API-OPENAPI.yaml`](../api/REST-API-OPENAPI.yaml)
  and [`api/README.md`](../api/README.md).
- Forward subsystem design: [`kad-ed2k-indexer.md`](kad-ed2k-indexer.md).
- Entry points: `crates/emulebb-daemon/src/lib.rs` (boot/wiring) and
  `crates/emulebb-core/src/lib.rs` (`EmulebbCore`).
