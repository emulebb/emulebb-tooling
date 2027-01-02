# Public foundation: round one

Round one landed in [Rust PR #349](https://github.com/emulebb/emulebb-rust/pull/349) on 2026-11-23. This specification records the
operator's decisions, delivered contracts and acceptance requirements.
The [active backlog](https://github.com/orgs/emulebb/projects/3) lists remaining qualification.
The [proof archive](https://github.com/emulebb/emulebb-rust/issues?q=is%3Aissue+is%3Aclosed) links to exact source and checkpoint evidence.

## Outcome and delivery boundary

Deliver a coherent database, application-settings, CLI, REST/OpenAPI and WebUI
foundation for one universal, lightweight eD2K/Kad daemon. Design for year-long
sessions, 100,000+ library contents and download jobs, and future Arr,
Qui/qBittorrent and autonomous-indexer capabilities.
Year-long operation means sustained correctness and bounded resource growth.
Operator-initiated restarts are acceptable, including for configuration changes;
restartless reconfiguration is not a requirement.

The 50k/100k physical-library tiers and 100k retained-job cases are qualification
workloads, not product collection limits. Design for the best performance and
lowest practical resource use while preserving the full dataset and supported
operations. Bound resident caches, request/buffer sizes and simultaneous
expensive work; evict reloadable state or defer admission when budgets are
exhausted. Pagination must allow complete traversal. Memory constraints must not
silently omit durable records, truncate results, discard knowledge or make
otherwise valid files permanently ineligible. Sixteen active downloads is an
initial qualification baseline, not a permanent capability ceiling.

Follow the [Persistence Policy](../reference/PERSISTENCE-POLICY.md) for profile
upgrades and the [API and UI Policy](../reference/API-UI-POLICY.md) for changes
to the first-party interface.
Maintained product documentation and specifications describe the current
foundation only. Remove obsolete examples, superseded inventories, comparison
tables and explanations of removed behavior rather than archiving or documenting
them again. Git is the history. Retain current acceptance/evidence references
without turning the specification into an implementation-history narrative.

SQLite is an internal implementation boundary, not a public SQL contract.
External integrations use REST; direct database access is unsupported. Internal
components, approved offline commands and the existing test harness use the
canonical database services under their established ownership/lease rules.

The stable release objective is adoption of new versions while preserving
durable profile state and settings. Review the public CLI before release and
aim to preserve documented invocations. Evolve the native API and refactor
internals as needed. Keep the owned consumers and validation in sync.

The standing [Delivery Policy](../../../reference/DELIVERY-POLICY.md) and
[PM Coordination Policy](../../../reference/PM-COORDINATION-POLICY.md) govern
batch branches, review and qualification. Record the exact selected revisions
and validation evidence in the owning items.

## Contract authority and representation

This is the master behavioral specification. The detailed typed settings
catalog, schema and route inventories, OpenAPI, validators and SPA models must
agree with it. Reconcile conflicting proposals rather than maintaining parallel
accepted targets. [SETTINGS-TARGET](SETTINGS-TARGET.md) and its inventory retain
their detailed settings ownership role under this specification. Architecture
documentation describes only implemented structure.

- One daemon, one SQLite database and coordinated persistence ownership. Reuse
  existing repository, profile-lease and storage infrastructure; no competing
  persistence actor or adapter-owned shadow state. The allocated
  [155-A owner contract](https://github.com/emulebb/emulebb-tooling/blob/07c034bbe59462244015a00204b68df4213ad75f/docs/products/emulebb-rust/active/items/RUST-REF-016.md#allocated-foundation-owner-155-a-2026-11-15)
  owns bounded FIFO admission through commit/publication and explicit drain/join.
  Friend CRUD integrates first; runtime Kad/settings work reuses it later.
  The owning item's scoped friend checkpoint records implemented paths and
  evidence; neither allocation nor that slice claims all persistence is async.
- After admission, the operation owner retains SQL completion, cache publication
  and required follow-up handoff despite request disconnect/cancellation. Never
  report success before the required handoff is accepted; report known-committed
  handoff failures honestly and drain through that same owner at shutdown.
  Reuse existing finalizers/reservations, not per-endpoint actors or tasks.
  Apply and audit this rule as each mutation phase is implemented; request
  disconnect is distinct from explicit business cancellation. Unreviewed paths
  are neither certified safe nor presumed faulty.
- Use compact internal keys, explicit foreign keys, constraints, transactions
  and indexed access paths. All startup, recovery and shutdown paths also need
  bounded work; list pagination alone is insufficient.
- A serious database consistency fault, including an uncertain commit outcome
  or untrusted integrity, stops new work, attempts safe shutdown without claiming
  a clean checkpoint, and exits with a clear fatal error and nonzero status.
  Require operator intervention; do not build a restricted diagnostic operating
  mode or automatic database repair. Ordinary request/storage failures keep their
  scoped handling and are not automatically classified as fatal consistency faults.
- Durable application-allocated public IDs, including jobs, roots, servers,
  searches and results, are immutable never-reused decimal strings. Content is
  publicly addressed by its eD2K hash; immutable tag and category names are their
  public IDs. Natural
  protocol identities remain distinct fields. SQLite may use internal keys.
  Live upload and upload-queue entries expose opaque UUID strings as `id`,
  addressed by `/uploads/{id}` and `/upload-queue/{id}`. Use lowercase hyphenated
  UUIDs and retain protocol identities in separate fields. Retain an ID
  while its entry survives, including ordinary reasks and transitions between
  waiting/granted/uploading. Removal or process restart ends that lifetime;
  subsequent entries receive fresh IDs. IDs are independent of protocol peer
  identity, credit identity and changing queue rank. Maintain no durable
  per-connection history or database ID allocation for these ephemeral entries;
  credits and lifetime accounting retain their separate persistence rules.
- Server resources use their durable IDs; address and port remain protocol
  attributes. A live address/port pair is unique, with ASCII case-insensitive
  address matching. Updates preserve identity. Retired identities stay retired;
  re-import allocates a new ID. Server pages use ascending ID boundaries, default
  100/maximum 200 rows and byte-short continuation; disabled rows remain visible.
  DELETE removes the saved server resource. PATCH with `enabled:false` retains
  it disabled; a later import after deletion creates a new resource ID.
  Explicit `POST /servers` returns 409 when that live address/port pair already
  exists, without editing or enabling the existing server. Imports merge into
  existing live resources and preserve their IDs; they are separate from creation.
  A server.met import updates its reported name without changing operator
  controls or health observations. An absent name tag preserves the known name.
  The public `name` is a read-only observation populated by network/server.met
  metadata. Creation and updates accept endpoint/control fields; REST and WebUI
  do not edit names. Persist only the reported name, with no user-name override.
  `GET /servers` accepts `limit`, opaque `cursor` and optional `countTotal`;
  it returns a data array and cursor metadata. Deleted anchors remain valid
  ascending-ID boundaries. Creation accepts address, port, priority (default
  normal), static (default false) and enabled (default true), returning 201 with
  `data.id` and a resource `Location`. PATCH accepts priority, static and enabled;
  PATCH and DELETE return 204 after the retained mutation completes. GET,
  PATCH, DELETE and the explicit connect action address decimal server IDs.
  Both connect actions return HTTP 200 with the instantaneous server status
  plus `operationQueued: true`, acknowledging asynchronous command acceptance.
  This does not guarantee connectivity. Ordinary status responses omit that
  command acknowledgement; OpenAPI describes the two response shapes separately.
  Dashboard snapshots carry connection status and the catalog count, while
  server rows are read through the paginated collection. Status reads count
  live rows and look up only the current endpoint. The WebUI Network view
  pages server endpoints independently and uses the status summary for totals.
- Persisted and public calendar timestamps are Unix seconds. Runtime scheduling
  uses monotonic clocks and whatever finer precision it requires. Revisions,
  not timestamps, order changes and detect conflicts.
- Native JSON uses camelCase; SQL/Rust/TOML use snake_case; URL segments use
  kebab-case. Use explicit unit names such as BytesPerSecond and Seconds and
  lowercase string enums. Protocol adapters use their prescribed names/units.
- Byte totals and cumulative counters are JSON numbers. Document supported
  integer ranges and JavaScript precision limitations; preserve exact backend
  arithmetic within those ranges and never silently clamp values.
- Progress is a fraction from 0 to 1, or null when unknown. Unknown size is
  null, not a fabricated zero. Verified bytes, verification, delivery and
  completion are distinct facts.
  Kad `bootstrapProgress` is 0 when stopped, 1 when ready and null while joining;
  joining a changing network has no measurable completion fraction.

## Settings, paths and CLI

### Authorities and defaults

Preserve the current TOML surface: one `[rest]` table with `bind_addr`, `api_key`
and optional `web_root_dir`. Preserve accepted listener `0.0.0.0:20017`, P2P TCP
`20019`, UDP `20020` and starter-key policies. This round introduces no bootstrap
key rename, extra live authority or replacement runtime environment overrides.

SQLite exclusively owns mutable application settings, organized by purpose:
network, transfers, storage, sharing and security. Curate supported controls;
remove duplicate controls and unsupported implementation tuning. Every supported
key needs one typed definition of its units, bounds, cross-field constraints,
default, owner, platform applicability and application mode. The current 70-leaf
catalog is described by [SETTINGS-TARGET](SETTINGS-TARGET.md) and
[SETTINGS-INVENTORY](SETTINGS-INVENTORY.json). Derive consumers, metadata and
OpenAPI JSON Schemas from the compiled product declaration instead of maintaining
independent defaults or a second handwritten field catalog.

Each saved setting has default/custom state. At startup a default-marked value
resolves directly to the running release's default. A custom value stays saved.
Writing a value equal to today's default marks it default. Reset marks default.
There is no previous-default comparison, intent tracking or startup CAS check.
Store only typed custom overrides and the checked revision in SQLite. An
omitted leaf uses the compiled default, and a present nullable leaf can store
a custom null. Resolve the full saved view with mode and value per leaf in
memory for validation and REST.

REST writes require the current settings revision and validate the whole
candidate atomically. Conflict or validation failure saves nothing. Keep
validation responses bounded and report all independently detectable field
issues together, with canonical setting paths, stable codes and readable
messages. Run dependent checks only when their inputs are valid. Keep saved
desired values if live application subsequently fails; expose effective values,
failed fields and restart-pending fields. Do not claim a failed change applied.
Keep straightforward live application; classify changes requiring complex
reconfiguration as restart-bound. No hidden configuration-application retry
loop: failures remain explicit, and retry is through an explicit settings update
or daemon restart. Broad service hot-reconfiguration is outside scope.
If a valid desired save combines live and restart-bound changes whose live
candidate would violate current effective dependencies, save it and defer the
entire update until restart. Keep effective values unchanged and report every
outstanding desired difference as restart-pending. This includes independent
live fields in that update; do not apply a partial incompatible candidate.
Successful saved changes advance the revision.

`GET/PATCH /api/v1/settings` returns saved modes, admitted effective values and
application status, with the exact saved revision in `meta.settingsRevision`.
`GET /api/v1/settings/surface` serves declaration-derived defaults, field
metadata and JSON Schemas independently of the saved document. Limit settings
request bodies to 256 KiB before buffering or parsing and saved documents to
128 KiB. Oversize candidates return HTTP 413 without mutation. Validation
issues identify canonical keys without echoing submitted values. Restart-bound
paths receive syntax validation when saved and filesystem checks when the
runtime applies them.

Fresh host initialization seeds the settings document, incoming/temp defaults
and explicit sharing roots in the schema-creation transaction. Interrupted
initialization must not publish a partial current schema. Reopening preserves
operator settings, storage edits and intentionally empty root configuration.

### Path rules

Relative application storage paths, category temp/destination paths, shared
roots and IP-filter paths resolve against the selected profile. Absolute paths
and supported Windows UNC paths are used directly. No `~`, shell-variable or
environment-variable expansion. Expose resolved paths where callers need them.
Paths refer to the daemon filesystem, including container namespaces.
The active profile and SQLite database require local storage. Temporary payload
data, library roots and completed destinations may use non-local storage where
the required filesystem operations can be performed safely. Use existing
filesystem primitives and explicit failures, without distributed locking or a
universal filesystem-recovery subsystem.

The canonical storage keys are `storage.incomingDirectory` and
`storage.tempDirectory`, defaulting to profile-relative `incoming` and `temp`;
`security.ipFilter.filePath` retains the external filter source.

CLI profile/import-source arguments remain relative to the caller's working
directory. Explicit relative TOML `web_root_dir` is profile-relative; its omitted
packaged default remains `webui` beside the executable. Unset category temp and
destination inherit global temp and incoming respectively; do not infer special
meaning from an empty path.

### Commands

Normal startup accepts only `--profile` as runtime configuration, with ordinary
help/version behavior. Omission selects `current_exe().parent()` on every
platform; an explicit profile can create a fresh selected directory. Installed
launchers may supply an explicit writable profile.

The offline import command is:

```text
emulebb-rust --profile PATH import profile EXPORT [--hashes-only]
```

It loads a portable archive of the completed library from stock eMule or
eMuleBB MFC. The archive contains file metadata, hashes, upload statistics and
optional sharing roots. If the Rust destination uses a supported older schema,
the importer completes the [profile upgrade](../reference/PERSISTENCE-POLICY.md)
before applying the archive. Source settings, identity and partial downloads
stay in the source profile. Manage library roots and scans through REST/WebUI.
Ordinary scans compare fingerprints and reuse cached hashes.

Offline setting commands are:

```text
emulebb-rust --profile PATH settings get KEY
emulebb-rust --profile PATH settings set KEY VALUE
emulebb-rust --profile PATH settings reset KEY
```

For list-valued settings, `VALUE` is one inline JSON array, for example
`settings set network.nat.backendOrder '["pcp-natpmp","upnp"]'`.
Ordinary values remain plain text parsed according to the key's canonical type.
Shell quoting must deliver the list as one argument. Each command still writes
one key; use the standard JSON parser for list values, not a separate list grammar.

Offline settings/import operations require explicit `--profile`. Settings
commands manage SQLite application keys only, not TOML. Require the daemon
stopped and acquire the existing exclusive profile lease. A single-key write
loads, validates the whole candidate and commits atomically, advancing its
revision without caller-supplied CAS. `get` prints only the resolved value;
diagnostics go to stderr. No JSON input file or staged CLI transaction. REST
handles atomic multi-field edits. Use canonical typed settings services, never
direct package-specific SQL or a second parser/validation implementation.

Before a manual rollback, `emulebb-rust --profile PATH check-backup UUID`
inspects one native backup under the original stopped profile. The existing
exclusive lock and immutable SQLite reads protect both databases from writes
and automatic journal recovery. The command refuses unresolved sidecars,
compares profile identities and checks the backup database and any bootstrap.
See [manual recovery](../reference/GUIDE-GETTING-STARTED.md#check-one-backup-before-rollback)
for the limits of the check and the matching binary requirement.

## Library, sharing and upload accounting

### Knowledge and locations

Keep content knowledge, verified hashes, names, location caches, tags, sharing
state, upload priority and lifetime statistics when a root or every copy
disappears. Separate content, local instances and root membership. Distinguish
known, present, unavailable and eligible-for-sharing facts. A failed scan is not
proof of deletion. Withdraw unavailable copies and reconcile on return.

`library_files` records retained client membership by internal content ID.
Verified/imported local content, accepted download jobs and explicit client-origin
knowledge establish membership in their accepting transaction. Retiring the
final job, path, root or origin does not erase it. Passive-only observations do
not establish membership. Library policy, tags, locations and client-session
accounting use this same boundary; membership alone never authorizes payloads.

Reuse cached verification only when trustworthy filesystem identity and change
evidence permits; otherwise hash. A same-filesystem move or hard link can often
reuse native identity; a copy on another filesystem generally needs hashing.
Name, size and timestamps alone do not universally prove byte identity. A newly
verified copy joins the existing hash record and inherits its policies/tags.
Remote search claims never constitute verified local identity.

Global incoming and category destination roots are automatically shared
recursively. Do not follow nested symbolic links/junctions; external targets
require their own roots. Overlapping roots do not duplicate content. Removing a
root removes eligibility through it, not knowledge. After a category destination
changes, the old path stays shared only if another current root covers it.
Explicit root creation rejects an existing root at the same path or an
ancestor/descendant overlap. It must not collapse or replace existing root
resources, IDs or watch policies. Automatically managed incoming/category roots
remain required by their owning settings; explicit creation does not override
that ownership. The canonical metadata/runtime owner, REST/OpenAPI, WebUI and
Python callers must enforce the same contract.
Moving a file outside configured roots does not authorize searching arbitrary
folders for it.
Library-root GET returns cached configuration and last observed health,
updated by the existing two-second monitor or explicit scans. New unverified
roots are conservatively inaccessible; reads do not probe the filesystem or
promise instantaneous truth. Physical root mutations/health work uses retained
blocking I/O.

Live filesystem watching is optional **per root, off by default**, including
automatically owned incoming/category roots. Expose one explicit root policy
(`watchEnabled`); do not add a competing global setting or silently enable or
disable it at a file-count threshold. Watching does not determine sharing
eligibility. Startup/explicit scans and normal completed-download admission
remain independent of native watcher subscriptions. Root availability probes
remain separate from recursive file-event watching.

Normal capacity tiers must qualify large roots with watching disabled. Retain
separate opt-in watcher qualification on selected roots in the same large
profile; optional watching does not excuse lost-event correctness failures.
The root policy must be wired through fresh SQLite storage, REST/OpenAPI,
WebUI and the existing Python harness before claiming this design delivered.
Watcher event loss or overflow sets the affected root's `scanRequired` flag.
Unknown loss scope flags the subscribed roots. Failed subscriptions and watcher
stop/replacement also record their observation gap. Redundant refreshes retain
healthy identical subscriptions rather than creating another gap.
Keep `watchEnabled` default false and preserve the configured startup scan
behavior, which defaults enabled. A successful root scan clears `scanRequired`
only when no newer event loss occurred during that scan. The flag reports known
incompleteness, not a guarantee that an unwatched root is always current.
Expose native coverage through the closed per-root `watchState` field.
`disabled` follows root policy. `starting` awaits registration. `watching`
indicates installed coverage. `degraded` reports unavailable coverage or
failed recovery. `reconciling` reports an accepted recovery scan. Keep
`accessible` for filesystem health and `scanRequired` for durable evidence
of an observation gap.

For an accessible root with degraded watcher coverage, retry native
registration and reconcile only that root through the shared scan owner.
Bound retry cadence and pending recovery work. Capture the scan watermark
after the registration attempt. An incomplete walk preserves existing
memberships and leaves the observation gap pending. A failed registration
keeps the root in degraded coverage after any successful scan. Ordinary
startup or shutdown observation gaps continue to follow the configured scan
policy. Explicit scans and external REST scheduling remain available.

Scan requests are fire-and-forget: return acceptance and expose current progress,
without completion tokens or a durable job system. One coordinator runs a pass
with at most one coalesced follow-up pending. Adding roots during a pass requests
that follow-up, which reads the updated configured roots. Hashing is sequential
within each disk group and concurrent across distinct disk groups.
Resolve storage identity once per configured root. Windows uses physical-disk
volume extents; Unix uses filesystem device identity as a portable scheduling
proxy. Separate filesystems can share underlying hardware.

Show the current pass's discovery count without a percentage while its total is
unknown. During hashing, show byte progress, completed/planned files, read rate,
failures and per-disk progress. Show pending follow-up work separately without
overwriting the active phase. Reset counters for the next pass; do not combine
unknown pending work into a percentage. Retain the final summary and failures.
Calendar values are presentation facts, not completion identities or ordering
fences. Callers do not receive exact request-to-completion correlation.
Scan progress and active hash rows use `startedAt`/`updatedAt`; recent completed
rows use `finishedAt`. These calendar fields are Unix seconds. `durationMs`
remains a monotonic elapsed duration. `running` and `pending` come from one
coordinator observation, so callers can wait for quiescence after an accepted
action without depending on a calendar value changing.

Native status exposes lifecycle, statistics, network state and real runtime
diagnostics. Status/statistics/diagnostics use the bounded cached scan observation
without reading configured root collections. `sharedFilesComplete` reports scan
quiescence: no running pass, pending follow-up or active hashing. Root
`scanRequired` flags remain the separate indication of known incompleteness.

Reuse debounce and bounded coalescing. Bound the complete event ingress and
debounce path, not only its final queue. Event storms must not create a scan,
unbounded path backlog or database write per event. Latch/coalesce the affected
root's dirty state and preserve newer invalidation across an in-flight scan.
Persist and expose the flag through SQLite, REST/OpenAPI and WebUI before
claiming this recovery contract delivered.

Library rows represent one content hash, with local locations exposed separately
and paginated. Default to present content; provide Shared, Unavailable and All
Known visibility filters. Use flat lists, not folder browsing/tree navigation.
Filename search is case-insensitive substring matching, minimum three
characters, without query language, regex or additional word-search modes.
Keep the first client-accepted library display name when other filenames are
observed. Match that stored display name only; names of other copies remain visible in the
paginated locations resource. Support multiple locations for serving and
availability without adding duplicate discovery, naming reconciliation or
deduplication features. Users manage duplicates with external tools.

Daemon-owned download directories stay outside local sharing even when they
are within a configured sharing root. Persisted native directory identity
preserves that ownership after restart and during retirement. The transfer
engine can still serve verified partial ranges under the original job's hash.

The accepted library-view boundaries are:

- Present: verified copies under currently configured accessible roots.
  Removing a root retains content knowledge without treating copies outside
  configured roots as currently present.
- All Known and hash detail: all client-owned hashes, including accepted
  unfinished downloads and verified/imported content. Remote-only search
  observations remain outside the library.

`GET /library/files` returns thin hash rows in a `data` array with cursor page
metadata. Limit defaults to 100 and cannot exceed 200; byte admission may shorten
a page. `countTotal=true` explicitly requests a total. Filters are `view`
(`present`, `shared`, `unavailable`, `allKnown`), `q`, `rootId`, `tag` and
`sharingEnabled`. Default ordering is `sort=displayName&order=asc`; `order`
accepts `asc` or `desc`. Other sorts are `sizeBytes`, `sessionUploadedBytes`,
`sessionUploadRequests`, `sessionAcceptedUploads`, `lifetimeUploadedBytes`,
`lifetimeUploadRequests`, `lifetimeAcceptedUploads`, `lastUploadRequestedAt`
and `lastUploadedAt`. The hash provides a deterministic tie breaker. Cursors
are opaque, scoped to the filters and ordering, and offer no snapshot guarantee.
A removed ordering anchor returns 409 `CURSOR_EXPIRED`; callers restart browsing.

`GET /library/files/{hash}` returns on-demand local metadata, a nullable eD2K
link and publication status alongside summary facts, including for copyless
client-owned hashes. `uploadPriority` is one read/write mode: `auto`, `verylow`,
`low`, `normal`, `high` or `release`. It controls upload queue preference,
independently of sharing policy. `PATCH /library/files/{hash}` edits
`uploadPriority` and/or the explicit local `comment`/`rating` pair. Success is
204 without a follow-up detail read; an unknown hash returns 404. The dashboard
snapshot does not embed a library array. The WebUI browses bounded collection
pages and reads detail only for the selected hash.

`GET /library/files/{hash}/locations` returns a thin `data` array of
`{path, present}` with `meta.nextCursor` and `meta.hasMore`. Limit defaults to
100 and cannot exceed 200; byte-bounded pages may be shorter. An accepted
copyless hash returns an empty page; an unknown or passive-only hash returns
404. Presence describes cached verification under configured accessible roots,
independently of complete-content sharing policy. Reads never probe files or
grant payload access. A Unicode `path` retains the exact native filename. If
the native filename cannot be represented in Unicode, `path` is null and
`displayPath` contains escaped text for display. Cursors are
opaque and scoped to the hash, continue after deleted boundaries, and make no
snapshot guarantee under concurrent changes. The WebUI browses only the selected
hash's current page and resets that page when selection changes.

### Sharing policy and tags

The persistent sharing enabled/disabled flag is **hash-level**, affecting all
completed local copies. It is independent of download start/stop and upload
priority. Disabling is a publication/request-admission policy: skip future
publications and reject new upload requests, including requests on existing
connections. Requests accepted before disable may finish, including multiple
blocks covered by an accepted payload request. Payload acceptance is the granted,
source-bound verified-reader admission under the current policy and mutation
fence. Receiving a packet or holding a queue slot alone conveys no entitlement
to another payload request. A waiting queue entry is not an accepted payload
request and conveys no entitlement to a later data grant.
Recheck eligibility during ordinary slot selection and new block-request
admission, skipping/removing ineligible waiters through normal queue processing
without an immediate queue sweep. Publish the committed flag through the
existing policy owner and check it at normal request
admission. Retain upload priority for re-enable. Remote cached advertisements
may outlive disable, but new requests must still be refused. Do not bypass the
policy by serving another completed copy/path.

Verified partial-piece exchange while downloading remains separate and enabled;
the flag controls complete library content. Previously unseen content starts
enabled. Persist the flag even with no copies. `POST /library/files/sharing`
accepts `{enabled, hashes}` with an explicit boolean and 1-100 distinct known
hashes. Return HTTP 207 with ordered per-hash outcomes; an unknown hash is a
per-item 404 and is never created implicitly. Shared refusal returns 503 before
mutation; committed publication failures retain `committed:true` in their item
error details. REST sets true/false explicitly, never toggle, with bounded
per-hash bulk outcomes. Last successfully ordered
write wins; there is no per-hash revision mechanism. External schedulers own
rotation; no built-in scheduling/rule engine.

Retain the MFC-style upload ranking/credits, base-slot and elasticity controls,
and session-rotation behavior. Foundation work covers their canonical settings
wiring, persistence, bounded REST/WebUI visibility, resource accounting and
sharing/statistics interactions. Do not expand this round into an automatic
upload-controller or queue-algorithm redesign. Preserve protocol interactions
and qualify directly affected behavior through the existing harness.

Add flat many-to-many hash-level tags, independent of download categories.
Tag names are their immutable public IDs, case-insensitively unique, 1-64 ASCII
letters/digits/hyphens, starting with a letter or digit. No whitespace, dots,
underscores or rewriting. No rename operation: create a new tag and explicitly
change assignments. Deleting a tag removes its assignments, not content. Root,
filename, availability, sharing-state and tag filters support external subsets.

Tag assignments use only bounded bulk actions: `POST /library/files/tags/add`
and `POST /library/files/tags/remove`, with `{tag, hashes}`. Each request names
one existing tag and 1-100 distinct explicit hashes; a single hash uses the same
path. Return ordered per-hash outcomes using the native bulk response pattern.
Do not add parallel per-file assignment routes or create tags/content implicitly.

### Statistics

Per hash expose real current-process and lifetime uploaded bytes, upload requests
and accepted upload-session counts, plus last-request and last-actual-upload
timestamps. Unobserved event timestamps are null; epoch zero is a valid observed
timestamp. All copies contribute to one hash's counters. Session counters reset
on process start. Lifetime totals persist across root/file/policy changes.
Application totals are consistent with the documented accounting scope.
Count upload requests for known hashes even when sharing policy refuses them,
so the counter measures observed demand. Accepted-session and sent-byte counters
measure admitted service and actual transmission separately. Count an accepted
upload stint when its first verified payload is ready for transmission. Repeated
request packets and sharing-policy toggles do not create another stint. Releasing
or recycling a slot, or switching its requested hash, ends the stint; a later
admitted payload starts another. Requests for unknown hashes do not create
library records.

SQL-backed file counters support 0 through 9,223,372,036,854,775,807 inclusive.
Preserve exact integer arithmetic in that range. Overflow fails the entire
checkpoint and retains captured deltas; never publish clamped file counters.
Checkpoint accumulating lifetime counters in batches and flush on clean shutdown.
A crash may lose the uncheckpointed statistics window. Do not require permanent
per-peer connection-history rows. Support server-side sorting by every displayed
library statistic, including session/lifetime values and activity timestamps,
with deterministic tie-breakers and measured bounded-resource implementations.

Library reads publish captured counters into a process-local indexed SQL read
projection through the existing admitted owner. Reading statistics must not
force a durable checkpoint. Compute effective lifetime values from committed
totals plus uncheckpointed deltas; preserve the existing checkpoint cadence.
Bound publication snapshots, serialize publication with checkpoint drain/restore,
and release the capture mutex before SQL work. Captures arriving during publication
remain dirty for a later update, and failed publication retains its invalidations.
Index the actual library population, including zero-activity rows, so global
ordering does not sort a sparse overlay joined to the full collection.

IP filtering stays file-backed with one configured source and explicit reload.

## Downloads and categories

Downloads have independent durable job IDs and only one unremoved unfinished
job per hash.
Keep compact completed jobs until explicit removal, separate piece/source cleanup
from terminal history, and retain prior-download knowledge independently of job
removal. No download-priority control, including category defaults.

Use only start/stop. Stop preserves the job and partial data; sharing remains
independent. Preserve intent across restart and resume eligible work gradually.
An unfinished download's storage failure requires explicit `start`, including
full-disk and unavailable-temp-volume failures. Persist a bounded failure code,
message and failure timestamp, expose the reason in detail, and retain the
failed condition across restart. An admitted explicit start clears that failure
for a new fenced attempt; refusal before admission changes nothing. Normal
network/source retries remain automatic and are not whole-job storage failures.
An unavailable delivery destination follows the same explicit-start rule for
unfinished execution. Preserve usable verified payload and reuse it where
straightforward. An unrecoverable partial download may require explicit removal
and re-download; this round does not promise recovery of every filesystem
failure or introduce a complex repair framework. Never report invalid data as
complete or modify unrelated files to obtain recovery.
Internal cleanup after completion or removal retries automatically through its
durable journal. Cleanup failure never restarts downloading, recopies a completed
output or regresses historical completion.
After an abrupt crash, recovery may re-download a small recent uncheckpointed
payload tail. Preserve consistent saved settings and start/stop intent, validate
checkpointed progress before reuse, never report incomplete data as verified,
and preserve completed outputs without repeating delivery. Do not require a
durable filesystem sync for every received block.
New jobs start by default with an explicit stopped-on-add option. The normal
workload is **10 to 1,000 incomplete downloads with 100,000+ completed records**.
Mass additions and 100,000 retained jobs remain scale/qualification cases; they
must not force one live worker, timer or piece map per job. Completed history
does not participate in source discovery or payload admission.

### Resource admission and discovery

Default concurrency is **automatic and adaptive**. Derive admission from charged
working-state memory, available system memory/pressure, and bounded connection
and I/O capacity. Respect applicable container limits; available-memory estimates
alone do not authorize allocations. **16 active downloads plus 2 preparation
slots** is the initial engineering/qualification baseline, not a permanent
product count ceiling. Native resident ownership is byte-based; the Core
scheduler must also replace its fixed engineering limits when delivering this policy.

Keep the setting name `maxConcurrentDownloads`, nullable with default `null`
for automatic adaptive concurrency. In automatic mode the scheduler chooses
the ordinary concurrency target; a configured positive integer supplies
the user's ordinary ceiling, subject to resource admission. Document that an
explicit ceiling permits a fixed **25% rare-opportunity burst, rounded up**:
for N ordinary downloads, at most N + ceil(N / 4) may be active under this
setting. Burst tolerance is not configurable in this round. Bursts never
override resource budgets, and ordinary work waits while above its target.
The global connection cap remains separately meaningful, currently 500.
Lowering admission drains existing work rather than silently stopping jobs.

A started job need not be a live payload execution. Waiting jobs use bounded,
shared discovery through server/Kad requests and short peer preparation probes;
the initial preparation allowance serves known-size jobs as well as metadata
discovery. Read small SQLite batches, cap outstanding requests and request rate,
persist validated observations, release probe resources, and rotate through
waiting jobs with retry backoff. Do not hydrate full execution manifests merely
to discover sources or inspect useful part availability. Do not add per-waiting-
job tasks or timers. Discovery buffers and networking require separate bounded
accounting; the resident manifest ceiling is not their allowance.

A ready job has a reachable source reporting a part it still needs. A payload
execution with no useful sources checkpoints and releases its slot/resident
backing safely, returning to waiting. Use a grace period for connection setup
and slow peers to avoid switching churn; an elapsed clock alone must not cancel
in-flight storage work. Under memory pressure alone, stop new admission, evict
unused cache, and let existing executions drain at safe release points rather
than proactively stopping them. Recover admission gradually to avoid oscillation.
Insufficient free space detected by preflight before payload work is resource
waiting with automatic reconsideration, not an execution storage failure.
Actual execution storage failures still require explicit start. A preflight
check does not guarantee that a later storage operation will succeed.
Bulk library scanning/hashing uses spare capacity and throttles under contention
to protect payload transfers, especially rare-part acquisition and endgame,
while keeping networking and REST responsive.

The resident manifest cache retains a **64 MiB soft target and an initial
128 MiB hard ceiling**, with update/checkpoint headroom reserved before admitting
more payload work. This ceiling does not grow automatically on larger systems
in this round. It covers per-part state/bitmaps, MD4/AICH hash lists, manifest
metadata, reader-pinned older versions, and admitted replacement backing;
payload bytes remain on disk. The existing **8 MiB native transient-work
budget** remains separate. Charge resident backing until its last reader
releases it, including after eviction. These are internal subsystem budgets,
not new saved memory settings, a second worker pool or a total daemon RAM limit.
Maximum-geometry retained-backing validation selected 128 MiB. The current
regression keeps the eighteen-entry engineering cohort and four admitted
replacement credits within that ceiling. This is component evidence, not full adaptive concurrency,
total RSS or end-to-end acceptance; the owning
[RUST-CI-052](https://github.com/emulebb/emulebb-rust/issues/351) tracks sustained workload qualification.

### Scarcity, completion and endgame

Prioritize opportunities for **missing parts available from only one currently
known reachable source**. This is observed part scarcity, not the file's total
source count; an unknown count does not prove rarity. Admit a rare opportunity
as a resource-safe burst where possible. Otherwise yield an ordinary download
at a safe checkpoint, choosing the one with least recent useful payload
progress while protecting endgame work. Do not treat pending cancellation or
eviction as memory already released. If every active job is acquiring rare
parts or in endgame, burst only if resources permit; otherwise wait.

After capturing a rare part, a progressing download keeps its slot until it
stalls or completes, subject to later rare-opportunity displacement of ordinary
work. Rare opportunities always take precedence: do not add an aging rule that
guarantees ordinary downloads a protected turn during sustained rare demand.
For ordinary admission, rank jobs by bands of distinct peers recently observed
offering missing data. Prefer five or more, then two to four, then one. Within
a band, prefer fewer remaining bytes and rotate creation order on ties. Reserve
a rotating share of preparation slots for jobs without useful observations.
Discovery referrals and generic queue activity do not establish usefulness.
Ordinary ranking fills available slots without interrupting progressing jobs
and introduces no public download-priority control.

Use the exact prepared peer's fresh bitmap and an unleased missing gap when
authorizing a rare burst or yield. Carry that part to the first request window
on the admitted socket. The normal picker handles cases where the bitmap,
generation or claimable range has changed.

Within a file, prefer scarce missing parts. Among equally scarce candidates,
finish an already-started part so it can be verified and shared sooner. Permit
bounded duplicate requests to different peers for outstanding blocks delaying
endgame completion; accept the first valid response and cancel redundant
requests. Bound redundant request/byte work under the same resource controls.

Expose a closed, nullable `waitingReason` through REST and the WebUI, separate
from coarse lifecycle state. A queued job has exactly one of three fixed codes:
`network` when networking cannot operate, `sources` when networking can operate
but no reachable source is currently confirmed to offer useful missing data,
or `resources` when useful work awaits scheduler admission/capacity, including
preflight storage headroom. Network absence includes unusable interfaces,
VPN policy blocking connectivity, and disabled networking. Disconnected sources
and discovery/retry backoff fall under `sources`; queue ordering, memory,
connections, I/O capacity and rare-opportunity displacement fall under
`resources`. Outside queued state the reason is `null`; stopped, metadata
waiting, storage failure, verifying and delivering retain their own lifecycle
semantics. These codes are not an extensible string set. Adding/changing a code
requires an explicit public-contract decision. Enforce state/reason combinations
in OpenAPI, backend checks and client types; detail belongs in network/failure
information and the resource summary, not new scheduler-specific reason codes.
Derive reasons from effective network policy/binding and the bounded preparation
cohort. A prepared peer with unexpired useful-data evidence, or local completion
work ready for admission, explains a resource wait. Retained endpoint hints alone
do not prove useful reachable work. Expiry, cancellation, promotion and execution
generation handoff invalidate preparation observations. Resolve explicit binding
availability once per browse observation, before locking Core state; do not scan
source bitmaps or maintain a status entry for every retained job.
Include one lightweight resource summary: active/preparing/waiting counts,
configured concurrency mode/value, current adaptive target, burst activity,
and resident-memory usage/budget. Coalesce updates rather than emitting per-block
events or fetching all jobs. Do not expose internal scheduling scores.

The summary is `stats.downloadResources` in `/stats`, `/status` and `/snapshot`:
`active`, `preparing`, `waiting`, `concurrency` and `residentMemory`.
Concurrency reports `mode` (`automatic` or `fixed`), nullable `configuredLimit`,
current ordinary `target`, and `burstActive` (active owners above that target,
including excess draining after a reduction). Resident memory reports
`usedBytes`, `softTargetBytes` and `limitBytes`; these are Native download-cache
accounting, not total process RAM. Runtime samples are approximate observations,
not admission authority. Waiting uses a transaction-maintained counter and
primary-key lookups of only selected execution/verification owners; no retained
history scan or per-waiting-job allocation is permitted.

An active duplicate add returns its existing job unchanged, including category,
destination and intent. Size is optional; conflicting known sizes remain errors.
Local content that still exists requires explicit re-download. Confirmed absent
content can download normally while exposing past-download information. Recorded
copies on unavailable storage require explicit choice. Re-download gets a new
job ID and preserves prior history. Explicitly renamed unfinished jobs retain
their chosen filename; keep observed alternatives separately. Future majority
naming is outside scope and must respect explicit names.

Historical completion never regresses or automatically downloads again when
output disappears. Execution, verification, delivery and terminal completion
remain separately observable. Public `sizeBytes` is the persisted job expected/
learned total: admission may initialize an absent claim from accepted canonical
content, while independent verification fills an unknown total or fences an
incompatible claim. Verified content keeps its authority; reads never silently
rewrite job claims. The [2b/2c storage allocation](https://github.com/emulebb/emulebb-tooling/blob/07c034bbe59462244015a00204b68df4213ad75f/docs/products/emulebb-rust/active/items/RUST-CI-044.md#allocated-download-job-storage-cut-phases-2b2c)
owns job children, callback generations and durable cleanup references.

Category names are their immutable public IDs. SQLite retains a positive
`AUTOINCREMENT` i64 key and nullable category foreign keys internally. The resource
is `{name, tempDir, destinationDir, comment}`: both paths are nullable strings
and comment is an editable string. Category names use the same rules as tag
names: 1-64 ASCII letters/digits/hyphens, starting with a letter or digit. Preserve
spelling; no whitespace, dots, underscores, trimming or rewriting. Names are
immutable: create a new category and reassign explicitly. Uniqueness is ASCII
case-insensitive through a SQLite `NOCASE` unique name constraint; cached matching uses
`eq_ignore_ascii_case`.
Duplicate case-insensitive names on creation return HTTP 409 with stable error
code `CATEGORY_NAME_CONFLICT`; invalid fields return 400 and missing IDs 404.

Creation requires a valid name; omitted paths default to null and
omitted comment to the empty string. PATCH omission retains a field, explicit
null clears only a path; PATCH edits paths and comment. All is a collection
filter, not a stored category; no synthetic category zero exists. Assignment is
nullable. Deleting a category clears only matching job references, without
renumbering categories or moving/deleting files. Category changes do not
implicitly change tags.
Recreating a deleted name creates a new internal category and does not relink
assignments cleared by the earlier deletion.
Address a category at `/categories/{categoryName}` using ASCII case-insensitive
lookup that returns the saved spelling. Download add/PATCH/search-download inputs
and download resources use one `category` field containing the canonical name
or null for uncategorized. An omitted add selector defaults to uncategorized;
an omitted PATCH selector retains the assignment. Transfer filtering uses
`category`, with omission selecting All.

`GET /categories` returns bounded pages in creation order. The envelope
holds a category array and the shared continuation metadata. Use the opaque
cursor to advance while `hasMore` is true. A deleted anchor still advances
past its original position. A page can return fewer rows than requested to
stay within the response budget.

Phase 2a also requires bounded category sharing publication: order SQL and
immediate authoritative caches, then retain the mutation receipt through a
tracked continuation in the existing sharing/health owner. A large filesystem
scan must not block unrelated friend/Kad persistence or hold locks across I/O.
Use indexed membership traversal, retain the eligibility safety fence until
publication succeeds, and report known-committed publication failures honestly
while preserving final Kad checkpoint/drain. Bounded eligibility reads use the
existing store outside ordinary persistence admission, with separately bounded
workspace/concurrency and tracked profile lifetime. For direct socket writes,
check the root epoch and admit an owned packet of at most the existing 200 server
items under a short lock, then release it before I/O. Earlier root changes
invalidate/retry; a later change may let that one in-flight packet finish, while
each subsequent batch rechecks. Current lifecycle evidence and remaining resource
obligations belong in [RUST-REF-016](https://github.com/emulebb/emulebb-rust/issues/155).
[#155-A](https://github.com/emulebb/emulebb-tooling/blob/07c034bbe59462244015a00204b68df4213ad75f/docs/products/emulebb-rust/active/items/RUST-REF-016.md#planned-category-publication-continuation-phase-2a)
owns bounded admission, leases and serving revalidation, alongside the
[#233 shutdown contract](https://github.com/emulebb/emulebb-rust/issues/233).

The local-eligibility finalizer registry tracks existing blocking
SQL/publication units through caller abort and shutdown. Its separate limit is
4 admitted units/8 MiB ordinary retained payload, reserved before clone/spawn,
in addition to the Core owner's 64 slots/8 MiB and bounded eligibility reads.
It introduces no persistence actor; seal/join its actual work after the final
Kad/network stage and before profile-lease release, as ordered below. This increases
the combined payload allowance; it is neither the Core's 8 MiB limit nor RSS.
One separately accounted prepared-ingest job preserves existing 256-GiB support.
Its 64-MiB representation lease includes a 4-MiB publication workspace and checked
path/text costs, follows actual hashing/results through SQL/publication after
caller abort, and takes one registry slot with zero ordinary bytes. The registry's
combined charged allowance is 72 MiB; Core's 8 MiB and read workspace are
additional.
Parser/SQL allocator costs and RSS are excluded. The category checkpoint provides
scoped monitor/root/reload lifecycle evidence; broader hash/scan and complete
parser/ingest allocation qualification remain open. Root SQL jobs
must settle before profile release. This does not complete phase 2a or round one;
these plans add no public limit or actor.
Reuse one retained coalesced reload worker: an admitted root command's token
preserves successful SQL/cache scan intent across caller cancellation. Scans
must not restart a stopped monitor.

At first start, choose optional category temp storage or global fallback and
retain that location for the job. At delivery start resolve the current category
destination or global incoming, then persist the selected attempt destination
for recovery/retries. Completed files stay put. Preserve the existing `_01`,
`_02`, ... collision rule and report the actual delivered path; never overwrite an
unrelated collision. Preserve the existing durable delivery recovery boundaries.

Delivery verification is distinct from destructive ownership. A stable freshly
hash-matching recorded output can remain Delivered + Unowned with a refreshed
verification fingerprint conditional on the same job/path. Bytes alone never
grant deletion/overwrite authority. Materialization, promotion, retry and
restart must agree; pending storage cleanup must not recopy successful delivery.
Publish committed retirement/journal state coherently so cleanup remains
retryable in the same process and after reopen.

Use common capability/authority-preserving cleanup through exact job storage
and journals when atomic directory rename is unsupported. Preserve foreign
replacements, markers, symlinks and collisions; if safety cannot be proved,
leave cleanup pending without unchecked rename or recursive deletion. This
delivery/job-storage repair belongs to phases 2b/2c; the owning
[#155 analysis and acceptance](https://github.com/emulebb/emulebb-tooling/blob/07c034bbe59462244015a00204b68df4213ad75f/docs/products/emulebb-rust/active/items/RUST-REF-016.md#allocated-deliveryjob-storage-repair-phases-2b2c)
records its evidence and unimplemented status.

Removal of an unfinished or completed job requires an explicit `deleteData`.
Both modes retire daemon-owned internal pieces. `deleteData:false` preserves
completed outputs; `deleteData:true` additionally requests deletion of the exact
output only with proven job ownership. Independent and unowned copies are
preserved. Stop retains the job and resumable internal pieces; removal does not
create orphan-partial ownership and recovery features in this round.
Removing a completed job with `deleteData:false` leaves its output in the library
under the existing hash-level sharing policy, preserves prior-download knowledge,
and does not implicitly disable sharing.

## Search and knowledge foundation

One canonical model distinguishes live/index/hybrid execution. Live is the
implemented default; automatic/server/global/Kad selects its network backend.
Design index/hybrid and future adapters now, advertise only implemented
capabilities. Live sessions start empty and collect network observations only.
Passive-index lookups cannot preload session results or manufacture occurrences.

### Identities and provenance

SQLite allocates immutable never-reused positive i64 session and claim IDs,
rendered as exact decimal strings. Claim identity is hash plus nullable unsigned
64-bit size. Unknown, zero and contradictory known sizes remain distinct claims.
Remote claims never create verified local library identity or prove local bytes.

Permanent `content_claims` and typed `content_claim_observations` are independent
of session membership and protocol-cache expiry. Fingerprints include origin,
reporter and exact metadata presence/values. Aggregate identical occurrences by
first/last-seen seconds and count; preserve meaningful variants. `reporterEndpoint`
identifies the captured canonical reporting endpoint, separately from advertised
peer identity. Unknown reporters are null. Kad retains the queried IPv4 contact,
including replies without AICH. Store wire AICH as a typed 20-byte root; preserve
reporter-IP/version corroboration and the distinction between server claims and
accepted integrity authority.

`search_results` keys membership by session and claim. Its observation relation
references the permanent observation through composite claim/observation keys
and stores independent session-local occurrence times/counts. Terminal sessions
freeze membership and summaries while late packets can enrich permanent facts.
Retain history and knowledge without automatic expiry. Stop ends collection and
preserves results; explicit deletion/clear discards session membership while
retaining permanent knowledge. Restart durably records collecting sessions as
interrupted errors; callers explicitly create a new linked search through
ordinary `POST /searches` with optional `parentSearchId` and their chosen
criteria. The WebUI prefills criteria for editing and sends exact string IDs.
Creation uses the declared file-type tokens. The parent supplies provenance;
each new ID owns independent network collection and results. The creation
transaction validates parent existence; a missing parent returns HTTP 404
without allocating an ID.

Deleting a parent clears its children's `parentSearchId` while preserving the
children and results. The relationship uses `ON DELETE SET NULL`, an indexed
parent key and a check that the parent ID precedes the child. Unlinking advances
the child metadata timestamp. Status transitions preserve a committed unlink
when execution still holds its immutable creation specification.

`POST /searches/{searchId}/stop` durably freezes queued/running collection before
removing queued execution and cancelling its worker. It preserves session/result
membership and returns HTTP 204 without a body. Existing terminal sessions are
idempotent successes with unchanged metadata; an absent ID returns HTTP 404.
Stopped sessions expose status `stopped`, null `completedAt` and no active
progress. Late packets can update permanent knowledge but not the frozen session.
The WebUI offers Stop for queued/running sessions and continues to browse results.

### Durable reducers and ownership

Filename consensus gives at most one vote per reporter and normalized filename.
Known endpoints share one vote across server/global origins; unknown reporters
count once per origin. Repeated packets and changing counts do not multiply
votes. Store reporter votes, materialized name totals and an indexed winner.
Compare whole quality tuples (useful name, sources, complete sources, rating),
then binary normalized name. Size knowledge is constant within a claim.

For sources and complete sources independently, sum eD2K reporter maxima with
u32 saturation and compare that subtotal with the strongest Kad estimate.
Unknown eD2K reporters use one bucket per server/global origin. Keep independent
eD2K and Kad components so eD2K can overtake an initially stronger Kad estimate.
Generated columns expose their maximum without observation-history scans.

Select populated presentation fields independently using whole quality tuples;
equal quality prefers the smaller binary/numeric value. Keep source ID/port as
one pair, rating as a maximum and completeness as any complete report. Missing
fields never erase winners. Values live in `search_results`; `search_field_quality`
retains only their winning tuples. Ingress supplies bounded fresh presentation
observations independently of exact raw facts and filename votes.

The profile owner commits raw facts, membership, votes, availability, field
winners and count/time updates atomically. Its receipt contains the complete
committed summary. Allocation and publication remain owned after caller
cancellation; SQL failure publishes no uncommitted state. Uncertain outcomes
fault ingress and are not replayed automatically. Header writes contain no
result snapshot and cannot replay observations. Network forwarding uses bounded
channels, propagates backpressure and drains decoded occurrences on cancellation.

Use the existing 64-slot/8 MiB temporary-work owner. Reads use its blocking SQL
worker and retain reply charges through projection/serialization or caller drop.
Header/provenance rows/pages cap charged backing at 128/256 KiB. Summary rows/pages
cap it at 512 KiB/1 MiB. Selected download seeds retain 512 KiB and use a slim
indexed identity/name/source lookup plus at most 100 byte-bounded provenance rows;
permanent provenance stays separately pageable. Preserve High-ID source-hint and
AICH trust rules. Admission, failed reads, closing and explicit retry reuse common
patterns; do not manufacture hidden retries or copy full runtime configurations.

### Indexed browsing and native contract

Schema 101 maintains result cardinality transactionally and indexes collecting
sessions for startup interruption. Header pages seek newest session ID first.
Keep all twelve global result sorts: displayName, sizeBytes, sources,
completeSources, rating, fileType, artist, album, title, lengthSeconds,
bitrateKbps and codec. Sources descending is the default. Text uses binary
ordering. Claim ID breaks ties in the same direction. Unknown size sorts before
known size ascending and after it descending.

Each sort has a session-local index. A derived non-null size key distinguishes
unknown from the full unsigned size range; a composite foreign key binds the
membership key to the permanent claim, preventing contradictory copied size.
Cursors carry an anchor claim ID scoped to session/sort/direction, not arbitrary
text keys. Resolve that bounded key by primary key, then bind the explicit tuple
into the indexed range. Reserve 128 KiB preparation separately from the 1 MiB
result reply. Limits are 1..200, default 100; byte budgets can shorten a page.
Follow `hasMore`/`nextCursor`. Traversal is weakly consistent during live summary
changes; rows can move across a boundary. No per-client snapshots are retained.
A removed anchor in a retained session returns HTTP 409 `CURSOR_EXPIRED`.
Start again with the first page.

Use these independent resources:

```text
POST /searches                                      -> 201 metadata + Location
GET  /searches                                      -> cursor-paged metadata
GET  /searches/{searchId}                            -> metadata
GET  /searches/{searchId}/results                    -> sorted summary page
GET  /searches/{searchId}/results/{resultId}          -> selected summary
GET  /searches/{searchId}/results/{resultId}/observations -> raw provenance page
POST /searches/{searchId}/results/{resultId}/download -> exact-claim admission
```

Metadata exposes durable count and Unix-second created/updated/completed times,
with nullable active telemetry. Results contain materialized fields; raw evidence
has its own fixed observation-ID page. Unknown reported values remain null,
including counts/media values. Its first/last seen and occurrence count belong
to the selected session. Missing membership returns 404; busy/closing uses the
common 503/error contract. Search evidence preserves a reported zero separately
from an unknown size. For download admission, unknown size waits for metadata
and a known size must be within the supported 1 byte to 256 GiB range. Creation
returns its owned receipt without a second postcommit read.

Search local evidence reports the cancellation with the greatest compatible
download ID. A receipt retains the removed job's optional size and AICH root
after execution cleanup. A reported value must agree when it is present in
both the selected claim and the receipt.

The WebUI keeps one bounded session page, one result page and at most one selected
50-row observation page. It uses the server's global order, opaque cursors and
exact ID strings. First/Next replaces rows rather than accumulating caches.
Evidence loads on demand with explicit retry. Client validation and fixtures
adopt the same OpenAPI contract.

Diagnostic capture reads one newest-first metadata page (at most 64 sessions),
then at most 128 source-descending summaries per selected session. It reuses the
canonical session and result builders, never hydrates observations, and caps the
retained search-item JSON at the smaller of 1 MiB and the requested bundle budget.
Result omissions and continuation are explicit; the session collection has no
exact global total. The inline bundle contract is `emulebb.diagnostic-bundle.v7`;
search items contain `session` metadata and a bounded `results` collection. The
Python diagnostic collector consumes that same contract. Final bundle encoding
counts exact escaped UTF-8 bytes and trims before allocating the final wire
backing. Admit one capture or retained capture response per listener; hold its
slot through HTTP body/frame clones until the last backing is dropped. Another
capture returns HTTP 503/SERVICE_BUSY without queuing; ordinary status reads
remain independent. Keep the existing bundle byte range and explicit omissions.
This bounds concurrent capture/encoding; selected metadata and aggregate snapshot
construction still require their own bounded ownership.

Kad completion resolves only incoming vote hashes through the indexed
`(session_id, ed2k_hash)` result projection. Its copied hash and size sort key
share a composite foreign key to the permanent claim. Header transitions return
persisted result cardinality and accepted vote hashes from the same transaction;
publication and diagnostics no longer inspect cached results for those facts.
The point probe must use no full scan and fewer than 100 SQLite VM steps even
with 100,000 conflicting-size claims for one hash or an absent session/hash.

Runtime search records contain only execution metadata and progress. Result
summaries and observation histories are never retained there. Ingestion prepares
only the incoming packet's fields/votes; SQL combines them with persisted state.
After commit, publication updates activity metadata. Terminal transitions remove
runtime records, while SQLite retains the session for browsing and downloads.
Startup interrupts collecting sessions durably and starts with an empty runtime
map. The bulk metadata hydration API and full-history data types are removed;
all consumers and fixtures use canonical point reads or bounded pages.

### Delivery and remaining acceptance

Require first/late pages, all twelve sorts in both directions, 100,000 equal-key
results, Unicode/binary order, unknown/zero/full-u64 sizes, long anchors,
byte-bound continuation, rollback, terminal freeze, independent session/global
counts, cascade deletion and interrupted startup. Late-page SQL must avoid full
scans and temporary sorts and use fewer than 1,000 SQLite VM steps; anchor point
reads must use fewer than 100 steps. Cover retained charges, shared-budget
refusal, closing, failed reads and explicit success after repair. Reuse existing
Python metadata fixtures, launchers and OpenAPI campaigns for native evidence.

Live Kad AICH seeding evidence uses a process-local FIFO cache capped at 512
result entries and a conservative 4 MiB accounting budget. Accounting includes
both key copies, vote/node overhead and 64 KiB reserved for bounded FIFO capacity
and collection heads. Empty evidence is not retained. Replacement and explicit
session removal release charges; eviction discards the oldest cached entries.
Download selection still examines at most four retained sessions and 64 distinct
actual responders for one hash. Cache eviction affects optional live seeding;
retained search knowledge and download integrity verification remain authoritative.
There is no saved cache setting. Combined memory qualification must measure this
cache alongside active downloads and the other resident state.

## Native REST, OpenAPI and WebUI

Use `/api/v1` with these domain resources:

```text
/settings
/settings/surface
/downloads
/uploads
/upload-queue
/categories
/library/files
/library/files/{hash}
/library/roots
/library/tags
/searches
```

Keep other supported meaningful network/system resources; finish an exact route
inventory before the cut. Evolve daemon routes, typed DTOs, validators, OpenAPI,
SPA and harness callers together; do not expose transitional dual contracts.

The hash detail carries the eD2K link and local comment/rating; it replaces
separate read endpoints for those scalar facts. Locations and tags remain
separate paginated resources. The link is null until content size is accepted;
a provisional download size must not become identity through a library read.
Collection rows remain thin; detail text and link construction belong to an
admitted point read. Upload priority and local comment/rating have one
persistent hash-level owner, shared by every copy and editable without an
available local copy. Removing copies does not discard this metadata. Download
priority remains omitted.
Persist these values on the canonical hash record; job checkpoints and verified
copy registration must not become competing saved authorities or overwrite an
existing client hash's metadata. Restrict edits to client library membership.
Only explicit user edits set the local comment/rating. Remote Kad notes and
peer comments remain network evidence; they do not fill empty local values.
Admitted edits retain ownership through durable storage, active cache, catalog
and network scheduling publication after caller disconnect. Actual local note
changes reset the persisted Kad notes clock in the metadata transaction and
dirty the live notes schedule. Identical notes and ordinary priority-only edits
do not reset it. Queue an eD2K reoffer when the published rating changes.
Remote note observations retain nullable comment and claimed publisher identity
in the existing corpus model. Publisher identity is distinct from the responding
endpoint. Missing reported name, size or endpoint stays unknown; a query filter
does not establish those facts. Passive note retention creates neither client
library membership nor search-session results. Expose note fields in the typed
observation contract without introducing a parallel notes store.

Both `/uploads` and `/upload-queue` return bounded data arrays with cursor,
limit (default 100, maximum 200), and optional countTotal. Cursors are scoped
to their collection; a departed anchor requires a first-page refresh (409).
Use bytes per second for rates and elapsed seconds for wait/upload duration.
Unknown identity/file facts are null. Waiting rows expose their full queue rank;
active rows use null. List rows omit score diagnostics; detail reads expose the
actual scheduler score and modifiers. Controls resolve scalar peer identity
independently of caption reads and response-body admission.

Use correct HTTP status codes with `data`/`meta` success wrappers and structured
`error.code`, `message`, `details`. Never hide an error under HTTP 200. Specify
creation/acceptance/no-content and error status/body combinations exactly in
OpenAPI. Keep stable native error codes in a typed catalog shared by error
envelopes and bulk item failures. Verify the complete wire vocabulary against
OpenAPI and check the structured details on representative failure paths.

The accepted 2b/2c download cut uses `POST /downloads` with `source` equal to
`{type: "ed2k-link", link}` or `{type: "content", hash, name, sizeBytes?}`.
Content size is optional and nullable. Explicit sizes are 1 byte through
256 GiB. The eD2K parser is shared across REST and platform handoff. Accept a
case-insensitive scheme, lowercase `|file|` marker, percent-encoded filename,
and optional AICH and source hints. Decode the filename once. Limit links to
2048 Unicode scalar values and exclude raw whitespace and control characters.
An empty size field means unknown size. Optional fields default to
`category:null`, `intent:started` and `redownload:false`. A new job returns 201.
An active duplicate returns 200 unchanged, and conflicting known sizes return 409.
Redownload never duplicates active work. Present or unavailable local content
requires explicit choice; confirmed absence can be downloaded normally.
Initial source hints and filename observations commit atomically with a new
job, including stopped jobs. Active duplicates do not merge that initial peer
state. After native admission the owner completes the transaction despite caller
disconnect; creation does not allocate or hydrate execution storage.

Download resources use positive decimal i64-string `id`, separate 32-hex `hash`,
canonical user-visible filename `name`, nullable `sizeBytes`/`progress`, desired
`intent` (`started`/`stopped`) and observed execution `state`: `queued`,
`waiting-metadata`, `downloading`, `stopping`, `stopped`, `verifying`, `delivering`,
`completed`, `removing`, `failed`. A draining owned operation need not falsely
report stopped. Use `createdAt`, `updatedAt` and nullable `completedAt` in Unix
seconds. `PATCH /downloads/{id}` edits name/category or unknown-to-known size.
Require at least one field per update. Interactive renames submit only `name`
and `expectedName`, copied exactly from the original detail's `name`. Compare
it atomically during the update. A mismatch returns 409 `DOWNLOAD_CONFLICT`.
Existing unconditional edits may omit this guard. Detail includes
`nameEditable` and a `sanitizedName` preview before destination length and
collision handling. Recheck eligibility at commit and reload the exact job
after success or conflict.
Name changes require an unfinished job before an active fixed delivery attempt;
otherwise return 409. Category changes are metadata and never move files.
Equal known size is a no-op; a contradictory known size returns 409. Intent is
controlled through the action endpoints.

`GET /downloads` returns a thin `data` array with `meta.nextCursor` and
`meta.hasMore`, default limit 100 and maximum 200, in fixed newest numeric-ID
order. Use bounded opaque cursors and `view=unfinished` by default, with
`completed`/`all` and category filtering. Pages are compact and byte-bounded;
exact totals are later optional work. `GET /downloads/{id}` returns the selected
job, including delivery state, ownership and two required nullable path fields.
The exact native Unicode filename is in `delivery.path` when representable,
including any recorded Windows verbatim prefix. The `delivery.displayPath`
field uses operator display spelling. It can omit that prefix or escape
native code units that cannot be represented as Unicode. Both fields are null
before path selection. Clients open files using the exact path. Sources and
comments use separate paginated `/downloads/{id}/sources` and
`/downloads/{id}/comments`
resources. No top-level list/detail hydrates all source history, and no list
path may materialize the whole collection. A source exposes at most 16 recent
filename observations, newest first, with `reportedFileNamesHasMore` whenever
older or oversized observations are omitted. The page byte budget also applies
to this nested window; do not silently rewrite observed names.
Part details are independently paginated. Their `start`/`end` are zero-based
inclusive byte offsets and `sizeBytes = end - start + 1`. `DownloadPart.complete`
means successful part verification, independently of byte presence or zero gaps.
`presentBytes` reports checkpointed internal byte presence. Derive only the
requested geometry window for known-size queued jobs; unknown geometry and
retired internal piece data return an empty part collection. Do not hydrate an
execution or probe the completed output merely to browse parts.

Use one bounded action endpoint per download operation:

```text
POST /downloads/start
POST /downloads/stop
POST /downloads/verify
POST /downloads/remove
```

Action bodies contain 1-100 distinct IDs, including one-element lists for single
jobs; remove also requires `deleteData`. Every accepted batch returns HTTP 207
with a `data` array in request order: `{id, status, httpStatus, error?}`. Item
`status` is `accepted`, `unchanged` or `failed`, with a concrete HTTP outcome
such as 200/202/404/409/503. Failed items require the standard
`error:{code,message,details}`; accepted/unchanged items omit it. Malformed
whole requests return 400; shared-capacity refusal before admission returns 503
without modifying jobs. The profile owner processes admitted items in order
despite caller disconnect. Ordinary per-job failures leave earlier successes
intact and allow later items to run. If a commit outcome is uncertain, the
affected job reports `PERSISTENCE_UNAVAILABLE` (503), later unattempted jobs
report `PERSISTENCE_CLOSING` (503), and the profile owner closes admission. Native bulk operations initially
accept bounded explicit selections; no all-matching asynchronous framework.

Verification preserves start/stop intent and initiates no network downloading.
Check retained partial data for unfinished jobs and the recorded output file
for completed jobs. A stopped job remains stopped; a started unfinished job
returns to normal scheduling after verification, subject to its existing failure
and admission conditions. Verification does not clear an unfinished job's
storage-failure requirement for explicit start. Missing/damaged completed output
is reported separately from historical completion and never reopens the job;
re-download remains explicit. Do not search other library copies for replacement
data or introduce automatic relocation/repair behavior.

Use live indexed keyset cursors, stable tie-breakers and optional exact totals.
Document weak traversal consistency under concurrent changes; do not retain
per-client collection snapshots. Never clone/filter/sort a full durable
collection before slicing a response. Runtime queues need bounded query/index
structures too. Separate thin list summaries from expensive details/evidence.

Library file cursors use the same effective filters as the indexed query.
Surrounding whitespace or a case change in the search text, and an ASCII
case change in a Library tag name, keep the continuation valid.

Waiting upload-queue pages use current scheduler rank, highest-ranked first,
with stable tie-breaking and documented live traversal consistency. Ranking
changes may move rows between page requests; do not retain per-client queue
snapshots. Preserve existing upload scheduling, credits and ranking rules.
Keep pagination and fetch only bounded thin summaries instead of constructing
the complete queue representation before selecting a page. The live queue
remains runtime state; pagination does not require storing it in SQLite.
The profile can checkpoint up to 12,500 waiting observations. Each binds a
peer's verified Secure Ident key, exact file, elapsed wait, and last
authenticated TCP upload request. A new request after restart can recover the
saved age if the key, share, bans, expiry, and regular admission rules still
permit it. Dormant observations accrue no time while the daemon is down.
The queue starts empty. After an abrupt exit, only the last committed
observation can be recovered. Graceful exit saves the final waiting snapshot
before retiring network sessions. Active grants, callbacks, and sockets
remain transient.

The cursor anchors the last returned client's queue-entry lifetime. If that
entry leaves the waiting queue, expire the cursor and require a refresh from the
first page. Do not continue from a saved rank. Rank changes can still move rows
between requests under the documented live traversal consistency.

`GET /upload-queue` accepts `limit` (1–200, default 100), an opaque `cursor` and
optional `countTotal`. Return a data array with `meta.nextCursor` and
`meta.hasMore`; include `meta.total` only when requested. A departed anchor
returns HTTP 409 with `CONFLICT`. Pages may contain fewer than `limit` rows to
bound memory; continuation must still make every remaining entry reachable.
Fetch score/credit evidence from the client detail resource.

The dashboard snapshot carries aggregate state. The Uploads and Network Health
views request bounded rows directly from `GET /uploads` and
`GET /upload-queue`. Both views reuse the list contract, and optional upload
polling holds at most two retained requests and 4 MiB of shared admission.

Transfer persistence resolves its transient budget once at daemon startup.
Use effective RAM divided by 64, bounded to 8–64 MiB. Work units are bounded
by effective CPU count, one unit per 2 MiB of transient budget, and a maximum
of twelve. Unavailable resource detection falls back to 8 MiB and four units.
Four worker slots remain the ceiling for resident-manifest work. Filesystem
workspace and publication admission retain their separate headroom.

The WebUI separates uploading clients from waiting clients. Uploading summaries
show client, file, rate, session bytes and elapsed time. Waiting summaries show
rank, client, requested file, waiting time and blocking status where available.
Fetch detailed score/credit evidence on demand and retain the existing friend,
remove and ban controls. Refresh only the visible bounded page. Rank expresses
current scheduling preference, not a guarantee of the next slot.

The WebUI is an operations console using bounded pages, not continuous scrolling
or unbounded accumulated row caches. Use server-side search/filter/sort, default
download view unfinished with explicit Completed/All. Fetch for the active view.
Keep lightweight native SSE change/reset notifications, coalesce refreshes and
use polling as fallback rather than redundant broad snapshot polling. Snapshot
is a bounded dashboard summary; its underlying work must also be bounded.
Borrow admitted transfer pages when encoding it; reserve exact wire backing in
the shared read budget and retain that charge through the final HTTP frame clone.
Its download portion is `downloads:{unfinished,completed}`, counting unremoved
jobs by historical completion without embedding job rows. Existing-stream
`download.changed`/`download.removed` events carry `downloadId`, not full rows
or hash identity. `sync.reset` sends clients back to bounded current pages.

Native SSE IDs are opaque `epoch:revision` tokens. Event bodies carry that
epoch, numeric revision `id`, and `downloadId` for change/removal notifications.
Subscribe and capture the reset baseline under the same publication lock.
Initial connections and reconnects reset to that baseline; replay is not promised.
On lag, replace the receiver before sending reset so buffered older events cannot
follow it. Retain at most 1,024 scalar identity notifications, never job rows.
The native worker emits download progress notifications at committed piece
checkpoints and payload-verification publications. The content guard keeps
these notifications ordered with Stop and Remove.
Revision exhaustion changes epoch and emits reset before numbering restarts.
Reset reasons are `initial`, `reconnect`, `lagged`, `epoch-changed`, and
`bulk-change`. Lag includes a `missed` count. A committed category deletion
that clears download assignments emits one `bulk-change` reset. Publish
explicit mutations within their admitted owners,
including after caller cancellation. Clients coalesce invalidations into bounded
page refreshes rather than constructing a full collection from event payloads.

The Core publisher retains a shared history of up to 1,024 identity events for
future incremental polling. Live streams and the history share event backing.
Polling reads a delta within the current epoch, or receives a reset baseline
when the cursor is absent, expired, ahead, from another epoch, or crosses a
bulk invalidation. Capture the new baseline before reading a fresh projection so
concurrent changes remain eligible for the next poll. Build that projection from
canonical rows using bounded reads. The history is scoped to the daemon epoch
and contains scalar events rather than per-client snapshots or job rows.

The Core resolves each changed job ID through its live row or its durable
outcome after cleanup. One bounded SQLite snapshot reads the current head for
each affected hash and returns one entry per hash. A known hash without a
head tells the consumer to remove it from its view. An unresolved job ID
requires a fresh baseline. The read keeps the event cursor captured before
the snapshot so overlapping mutations remain eligible for the next poll.

A consumer captures the polling baseline before reading the highest current
job ID. The bootstrap walks that fixed range in pages of up to 200 content
heads. Admissions and removals that overlap the walk are reconciled by the
first poll from the captured baseline. If the baseline expires, the consumer
starts a fresh bootstrap. Both the upper bound and the pages use the existing
SQLite index on the latest job pointer.

## Future consumers and bootstrap

### Adapter design, not adapter delivery

Future qBittorrent and Torznab routes use their native paths on the same listener,
calling canonical services without loopback HTTP, duplicate credentials, shadow
jobs/categories, a second database or transfer engine. Design for official
unmodified Qui and Prowlarr, Sonarr, Radarr and Lidarr. Qualify exact official
API-key-capable releases before claiming interoperability; development-branch
support is not release proof. Future Qui/Arr qBittorrent routes use the existing
`api_key` via `Authorization: Bearer`; native routes keep their own specified
authentication transport with the same secret. No cookie-login system for older
consumers.

Qui/qBittorrent sync uses incremental `rid` polling with bounded shared history;
full updates are only for initial/reset/stale state. Project one latest retained
job per content hash; removal must not resurrect an older historical attempt.
Older jobs remain native history. Preserve padded eD2K-hash input/projection and
the accepted bounded Qui workflow in its future adapter specification, using
current canonical completion/category/removal behavior.

Arr/Qui/qBittorrent/Torznab implementations, autonomous indexing, broad protocol
emulation and new import scope are outside round one. The
[first-stable release work](../RELEASE-SCOPE.md#first-stable-release) owns
qualification of automatic profile upgrades.

### Fresh-profile network discovery

Start a fresh profile without contacting public servers or peers. Keep the
WebUI available. Wait for an explicit connection request unless the
operator enables `network.autoConnect`. Starting either network uses the
shared TCP and UDP transports. Automatic router mapping stays enabled
by default and can try UPnP, then PCP/NAT-PMP, when peer networking starts.
Create the identity once and reuse it with its protocol markers on restart.

Automatic list downloads and public IPv4 discovery are separate choices.
Both default to off on every platform. Apply all three settings on restart.

- With `network.autoSeedDiscovery` enabled, fetch missing `server.met` or
  `nodes.dat` lists only for enabled networks that still need initialization.
  Store accepted records in SQLite and discard the downloaded files. Kad
  bootstrap-only hints stay in memory.
- With `network.publicStun` enabled, allow optional public IPv4 probes over
  UDP after connecting. Preserve required VPN Guard checks and observations
  from servers and peers.

Use the same **8 KiB (8,192 bytes) per-document ceiling** for automatic bootstrap
and manual server.met/nodes.dat imports. These input bounds do not limit the
daemon's learned server/contact catalogs. Retain the existing Core 64-slot/8 MiB
persistence allowance. Reserve body/frame backing before fetch and reuse the
existing owner for accepted import work; no import job/status API is needed.

Import HTTP requests wait for fetch, intake, persistence and publication. Skip
unusable records at known boundaries. If damaged framing prevents locating the
next record, stop there and keep the valid prefix without resynchronization
guessing. Return 400 if no usable records remain; otherwise complete the import
before returning 200. Save the accepted set in one transaction: a database write
failure rolls that transaction back. Retain accepted work after caller disconnect
and publish bounded record projections without collecting the existing catalog.

For servers, try upd.emule-security.org, emuling.gitlab.io and www.gruk.org
in order. Stop after a valid list initializes the domain. For Kad use only
upd.emule-security.org. The settings screen names the providers and explains
that they see the requesting IP address.

If a download fails, keep the daemon and REST API available. Retry pending
domains after 30 seconds, doubling the delay up to one hour. Check route
permission and current discovery needs again. A disconnect cancels pending
work. Keep initialization separate from record counts. An intentionally
empty list must stay empty. Honor explicit operator bootstrap endpoints.

Begin shutdown, seal reload/regular admission and stop/join the monitor, then
call the final Kad checkpoint directly before bounded network cleanup can
discard its DHT runtime. Outside that cleanup timeout, drain the persistence
owner, join the reload worker without abort, seal/drain local finalizers, then
drain root SQL and eligibility reads before connection/profile-lease release.
Attempt every stage even after a failure; the [#155 lifecycle contract](https://github.com/emulebb/emulebb-tooling/blob/07c034bbe59462244015a00204b68df4213ad75f/docs/products/emulebb-rust/active/items/RUST-REF-016.md#planned-category-publication-continuation-phase-2a)
owns retained tokens, cooperative stop, error reporting and the limits of the
scoped checkpoint evidence; this does not imply full phase-2a qualification.

### Docker and deployment

Use separate `/config/emulebb-rust` profile, `/data/incoming` delivered files and
`/data/temp` partial storage. The operator requires **automatic completion of
interrupted first-run setup**. Provision only a genuinely fresh profile; never
replay setup into an existing final profile or overwrite subsequent user edits.
This is an accepted allocation target, not current package/runtime proof.

The package-private initializer uses these boundaries:

1. Acquire a parent installation lock. Persist and sync an ownership journal
   identifying the intended private stage and final destination before creating
   that stage. Unknown ownership must not authorize cleanup or replay.
   The package supplies an existing durable `/config` mount; the initializer
   must not create an unsynced directory hierarchy above its ownership journal.
2. Create private fresh staging on the same filesystem as the final profile.
   Run the canonical offline per-key settings service under one profile lease;
   do not spawn competing writers, bypass validation or add package-specific SQL.
   Under that lease the private helper inspects typed default/custom markers and
   applies a packaged path only to a default-marked leaf through the same setter.
   Preserve every custom leaf, including operator edits inside private staging.
   Resume can skip already committed steps without comparing previous values,
   guessing defaults or changing public CLI get's resolved-value-only output.
   Interrupted setup automatically resumes from its durable owned state. Resolve
   persisted profile-relative data against the final profile namespace, never
   serialize staging absolute paths into product settings or root metadata.
3. Close owned database handles and sync completed stage data before publication.
   Publish using a strict same-filesystem **atomic no-replace** operation, then
   sync the parent directory. If another final profile wins a race, treat it as
   existing user state; never replace or replay settings into it.
4. Resume interrupted owned work automatically at the next launch. If the strict
   atomic operation is unsupported or durability cannot be established, fail
   visibly and retain the owned stage/journal for retry. Never substitute a
   check-then-move, copy or overwrite fallback. Once final publication exists,
   subsequent launches preserve it even if interruption left a journal behind.

Reuse the pinned `rustix::fs::renameat_with` / `RenameFlags::NOREPLACE` primitive
already used in `emulebb-ed2k`'s `ed2k_transfer/fs_durability.rs`. GNU/BusyBox
`mv` behavior with unsafe fallback is not qualification of strict publication.
The package-private helper adds no public daemon commands, flags or environment
settings bridge. The daemon itself runs with only `--profile`.

Configure P2P interfaces through saved settings. The daemon atomically publishes
the typed ephemeral `.emulebb-rest-listener.json` receipt after binding its
control listener. It contains the actual bound address, probe host/port and an
ephemeral instance ID; it contains no credential. Wildcard listeners use the
corresponding loopback probe. This is runtime output, not another configuration
authority or a hand-written TOML parser. The Docker health helper reads it with
the standard JSON parser and requires HTTP 204 plus a matching
`X-Emulebb-Instance` response header. Normal shutdown removes the receipt;
missing, malformed and stale receipts fail health checks. Both image variants
include `jq` for this package-private reader. Update
launchers, Compose/VPN examples, both container variants, package smoke tests and
harness callers. Preserve legitimate harness route/interface scenario inputs
and apply them through canonical profile setup.

Reuse the existing package/container Python tests for failure cuts before
ownership/stage creation, between per-key commits, before/after atomic rename
and at parent-directory sync. Include automatic resume, final-profile user edits,
concurrent publication, unsupported no-replace behavior and proof that no staging
absolute path leaks into published state. Both Ubuntu and Alpine variants need
actual proof; none is claimed by this design.

## Ordered implementation and acceptance

| Phase | Required outcome |
| --- | --- |
| 1. Contract baseline | Reconcile policy and this specification, typed settings catalog, exact route/schema inventories, error/lifecycle contracts and query/index designs. Refresh source ownership, fixtures and baseline measurements. |
| 2. Persistence/domain services | Complete the shared-owner/Kad prerequisites, then the vertical cuts 2a-2d below. Keep remaining statistics/search-claim work with its existing owners and replace unbounded startup/list/recovery paths. |
| 2a. Categories | Immutable public name IDs, internal allocated SQL keys, nullable temp/destination paths and nullable name-based job assignment; deletion clears matching assignments. Cut affected REST/OpenAPI/UI/fixture consumers together. |
| 2b. Durable job identity | Never-reused job IDs, distinct protocol hash, nullable known size, one nonterminal job per hash and retained terminal/history records. Make every child, delivery/recovery reference and cleanup authority refer to its actual job. Separate verified delivery from destructive ownership and publish retirement/journal state coherently. Couple with 2c wherever separate commits would permit unsafe multiple attempts. |
| 2c. Job storage and execution | Establish a job-specific piece/storage namespace, first-start fixed temp placement and fixed delivery-attempt destination before enabling multiple historical/re-download attempts. A hash-based old-attempt cleanup must never reach a new job's data. Preserve freshly verified matching delivery across fingerprint drift without duplicates and provide safe retryable cleanup when atomic directory rename is unsupported. Include scheduling/restart/recovery and directly affected consumers. |
| 2d. Library policy and indexed reads | Durable hash sharing/upload policy, immutable tags, locations and verification caches plus incremental indexed library queries. Cover all accepted filters/sorts, stable keyset traversal and 100k behavior with the relevant live statistics owner. A full projection rebuild or output-only limit is not bounded-read evidence. |
| 3. Settings/CLI/provisioning | Default/custom resolution, revisions and application status, offline get/set/reset, fresh-only Docker setup and canonical harness profile preparation. |
| 4. REST/OpenAPI/WebUI | Routes, DTOs, validators, OpenAPI and consumers together; bounded action/query paths, substring/statistic sorting, shared change tracking and paginated active-view UI. |
| 5. Integrated checkpoint | Package/harness repair, failure/recovery and combined-scale qualification, targeted review/repairs, clean granular commits and pushes. Obtain batch approval under the Delivery Policy. |

These are ordered vertical allocations, not claims of completed implementation.
Coordinate 2b/2c so every attempt has safe job-specific storage and cleanup from
admission. Statistics accounting, independent search claims and canonical
settings are explicit deliverables under their existing owners; completion of
the library-policy cut does not establish their acceptance. Current implementation
and qualification evidence belongs in the owning items.

Every vertical slice includes its directly affected REST/OpenAPI/UI/fixture
consumers and focused checks. Avoid temporary compatibility adapters. The parent
resolves routine technical choices; material product/scope changes return to the
operator.

### Harness ownership

**Reuse and extend the existing Python test harness suite.** Before adding a
helper, search both existing scripts and implementation modules and prefer the
closest established owner. Reuse launch, monitoring, fixture, evidence and
cleanup infrastructure. No parallel framework, ad-hoc launcher or improvised
monitoring loop. When ownership/suitability remains unclear after inspection,
ask the operator. Use supported Builder/workstream orchestration, inherited
environment and serialized heavy validation. Keep deterministic fresh fixtures
isolated from public bootstrap; replacing source-file sentinels must not cause
accidental public traffic.

Qualification clients may make bounded, recorded retries of start actions that
return per-item HTTP 503 `DOWNLOAD_UNAVAILABLE`. Record every attempt and backoff.
This is caller behavior, not a daemon retry policy; execution/storage failures
must not enter that admission-retry path or restart automatically.

### Required proof

This round has no response-time acceptance threshold. Record timings as
diagnostics; prioritize functional correctness, recovery, stability and bounded
resources while retaining the required checks below.

- Default/custom startup resolution with changed running defaults, equal-value
  and reset behavior, revision conflicts, atomic candidate failure,
  restart-pending reporting and offline lease races. Exercise each live owner
  listed in the typed settings catalog, including generation retirement when
  hostname lookup changes. A fallible live owner must report a committed save
  whose runtime application fails.
- Creation/re-download races, nullable metadata, immutable IDs, no historical
  resurrection, start/stop intent, bounded active work and retained history.
- Adaptive admission and fixed burst semantics, rare-part capture, endgame
  duplication/cancellation, shortest-remaining ordinary admission, useful-source
  discovery without per-waiting-job workers, safe yielding, pressure recovery,
  preflight disk waiting versus execution failure, and scan/download contention.
  Prove the closed lifecycle/reason contract and bounded resource summary.
- Crash/restart at delivery phases, fixed selected temp/attempt destination,
  collisions and safe retries without unrelated overwrite/deletion.
- Root overlap/removal/offline/reappearance, trustworthy cache reuse versus
  changed-identity rehash, symlink rules and all-copy sharing enforcement.
- Tags/filters/bulk outcomes; complete sharing disable versus partial exchange;
  real session/lifetime accounting, checkpoints/clean flush and every sort.
- Search claim conflicts, repeated aggregation, independent corpus lifetime,
  frozen terminal membership and interrupted restart.
- Runtime/OpenAPI success/error conformance, bounded first/late pages, current
  validation, notification overflow/restart/baseline races and UI cache limits.
- Docker fresh/existing/interrupted setup, configured listener health checks,
  package launches and offline command behavior.
- Qualify two capacity tiers: **50,000 library contents plus 100,000 retained
  download jobs at 512 MiB**, and **100,000 library contents plus 100,000 retained
  download jobs at 1 GiB**. Both use mixed completed/queued/stopped jobs and
  bounded active work. These are measured qualification targets, not enforced
  file-count limits or guarantees before the full campaigns pass. Measure startup,
  first/late pages, substring search, every statistic sort, mutations, shutdown,
  memory and CPU. Inspect query plans and transient allocations, not only output
  sizes. Each tier uses its enforced **total container memory limit, no swap
  and 1 CPU**, with 100,000 retained jobs and a realistic
  incomplete queue spanning the accepted 10-to-1,000 workload. Measure the whole
  daemon, including startup and background activity, not just resident manifests.
  Concurrency adapts; this target does not promise sixteen simultaneous payload
  executions. Preserve long-path and Unicode coverage in both library sizes.
  Qualify additional capacity separately. Physical reference
  devices remain distinct pending evidence; no idle-only or component-budget
  result proves the constrained-container gate.

Inspect correctness, contracts, failure recovery, interactions, maintainability
and resource use, together where practical. Further review addresses concrete
risks or material findings rather than a fixed round count. Repair material
findings and refresh affected checks. Run applicable gates available without a PR; retain PR-only/physical
device evidence as explicitly pending.

### Deferred follow-up

[RUST-CI-052](https://github.com/emulebb/emulebb-rust/issues/351) tracks the sustained
mixed-workload soak. Use the existing Python Harness for that run and
record its duration, workload and limits alongside the exact source bundle.

Preserve evidence, branch heads and exact
companion revisions for iterative review. Report completed phases, pending work,
failed/unavailable gates and risks honestly. A launched process or pushed partial
implementation does not establish the required acceptance checks.
