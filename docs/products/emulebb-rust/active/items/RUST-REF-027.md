---
id: RUST-REF-027
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/432
title: Unify native contract tokens and persisted state
status: IN_PROGRESS
priority: Major
category: refactor
labels: [rust]
milestone: rust-v0.1.0-beta.3
created: 2026-12-01
source: Native contract and whole-schema code review
---

# RUST-REF-027 - Unify native contract tokens and persisted state

> Workflow status is tracked in GitHub at https://github.com/emulebb/emulebb-rust/issues/432. Project #3 owns placement.

- Use one typed native REST error vocabulary in envelopes and bulk item
  failures. Match the complete vocabulary in OpenAPI and return
  `CURSOR_EXPIRED` when a removed anchor requires a first-page refresh.
- Use the typed VPN Guard mode in settings and status. Validate public IPv4
  ranges through the settings declaration and return the allowed CIDRs as an
  array, including an empty array when no ranges are configured.
- Share eD2K link validation across REST and platform handoff. Accept an empty
  size field and decode the percent-encoded filename once. Preserve names
  that operators supply explicitly. Keep network-observed filename repair in
  the network intake path.
- Remove persisted `download_jobs.visible_state`. Derive the public state
  from durable job facts and the live execution state.
- Store one upload-priority token on `known_files`, with `auto` or a manual
  tier. Derive the automatic-priority flag wherever a projection needs it.
- Use `pcp-natpmp` and `upnp` across NAT settings and status, including gateway
  and mapping backend fields. Derive settings validation field names and
  codes from the typed settings declaration and verify OpenAPI agreement.
- Require at least one field for a download PATCH. Document server creation
  and connection as separate actions, with retry guidance that reflects
  their actual persistence outcomes.

Use a fresh profile. Verify SQLite persistence and the native REST/OpenAPI
contract, including request boundaries and representative error responses.

## Desktop and phone Downloads workflow

Exercise file-link review and handoff, inspection of parts, sources and
comments, start, stop, verification and supported source actions. Distinguish
keep-bytes removal from data deletion and verify each action's pending,
success and failure feedback. Interrupt a mutation and recover through the
same exact job ID, with stable selection and clear next action. Use the
[content/job identity](RUST-REF-026.md) and [blank-size link](RUST-FEAT-161.md)
owners for their respective native behavior and restart proof.

The post-beta source-detail follow-up is tracked under
[#497](RUST-FEAT-169.md). Coordinate its typed fields with the current
contract and reuse the same selected-job UI.

## Branch qualification

Build Tests `4d130f90` checks the native OpenAPI extensions for UTF-8 byte
bounds, exact decimal maxima, compact JSON size, and unique settings keys.
All 297 focused Python route and response tests passed, and static
conformance matched the selected Rust routes and OpenAPI artifact.
Rust `3ac164d3` pins those validators and Tooling `678b9e59` in the
workflows that consume the contract. The focused workflow checks passed
141 tests and 253 subtests.

Rust `02d77e93` passed 185 REST unit tests. The registered Windows daemon
campaign `20261201T090925Z` exercised 90 routes and verified settings,
persistence, and graceful shutdown. Harness `0674b43c` qualified schema
version 129 and aligned the hosted fixture with typed VPN and NAT state.
The native Linux amd64 musl run at Rust
`46ba64a7f482c7371b99d29d29a40e74a38b0af7` passed 185 REST and 32 settings
unit tests (`reports/local-linux-ci/1c4e02688d6944579735e1bf6fdaa533/results.json`).
Windows REST campaign `20261202T022228Z` exercised 94 routes at Rust
`4a7205851690ae4d38cdc8ad64fd2912d8750a55` and shut down gracefully.
It verified that a continuation follows the same saved category across
case aliases, and returns `INVALID_ARGUMENT` after the category is
deleted or recreated under the same name. Integration remains open.

## Phase 2 candidate scope

Rust `7da3b9d2` and the selected OpenAPI bytes at Tooling `19df3066` matched
the maintained static route check across 120 operation and path pairs on
98 paths, including `GET /storage`. The same OpenAPI bytes are on the
managed Tooling branch. This is static conformance evidence.

### HTTP 413 source reproduction

The route check passed again on Rust
`fc648818b7524fe9c960a719be82ba1ae60c82ed` with the same OpenAPI digest.
Of 31 operations that declare a request body, 13 omit an explicit 413
response. Existing 413 entries also cover operation-specific size failures.
Describe the authenticated request limit separately from a response that
cannot fit the bounded read contract.

Eight focused Windows tests passed on this Rust revision. They cover the
1 MiB transport limit, a streamed body at the limit, one-byte overflow,
bounded malformed input, authentication before body consumption, and the
256 KiB settings request limit. The complete settings router fixture returns
typed 413 when the saved candidate exceeds 128 KiB while leaving the saved
revision and effective values intact. Test executable SHA-256 was
`27ddd7ece0cd6c73b2d49bbbacad62aa93d8a75d8fd33cd8367c904281c609dc`.

The updated [OpenAPI contract](../../api/REST-API-OPENAPI.yaml) declares the
shared 413 error envelope on all 31 body-bearing operations. It documents
the authenticated transport limits, the saved settings limit and the
separate persistence budget code.

Rust `99e5024f` binds CI, release, Fedora, optional-platform and persistence
workflows to the immutable Tooling revision `4fe34227`. Its remote OpenAPI
bytes matched the release checksum and the maintained route metadata check.
The same contract includes the current DNS rules and Download source
discovery and connection-route fields. Live conformance uses the same
workflow pins as the Linux producer. Seven focused tests covered the
workflow and manifest agreement, including mismatched and separate pins.

Exercise the registered staged daemon with the existing REST/OpenAPI harness under
[RUST-CI-059](RUST-CI-059.md). Include a bodyless operation with unexpected
body data, both size boundaries, and ordinary success and validation controls.
The Windows x64 regular staging and REST lane budget is approximately
45 minutes before any focused scenario changes. Exact daemon evidence is open.

### Ordinary Library paging

At Rust `89866fb6`, the embedded Library view sends `countTotal=true` on
initial load, navigation, query changes and refresh after a write. The native
route defaults the flag to false. With the flag enabled, SQLite counts every
match before reading the keyset page in the same admitted read. The
[100,000-file campaign](RUST-CI-052.md) already exercises a separate exact
count. Its historic 10.031-second cold timeout includes admission, projection
work and page construction.

Rust `9704244e` omits totals from ordinary page reads. The explicit count
uses `limit=1&countTotal=true` and the same committed membership filters.
Two focused WebUI tests and TypeScript checks passed. The tests cover
retaining a last-good page after a failed same-query refresh, clearing
selection across filters, and counting independently of paging. Time
first and deep pages while verified serving
and hashing continue in the Windows campaign. Keep the separate 100,000-file
and 10-second cold-count check under [#351](RUST-CI-052.md).

### DNS settings admission

Rust `09fcc6a1` shares the IPv4 endpoint rules between saved settings and
the bound resolver. A loopback endpoint fails validation before the saved
revision or effective values change. The core persistence regression and
the typed settings rules test passed. Tooling `78848907` describes the
same rule in [OpenAPI](../../api/REST-API-OPENAPI.yaml).

Reverse DNS retires its cache when resolver settings or the P2P binding
change. Retirement cancels work in flight and rejects publication from
the retired generation. Five focused core tests passed, including the
generation change through settings PATCH and rejection of stale results.

### Delayed Library save

Rust `fc648818b7524fe9c960a719be82ba1ae60c82ed` binds acknowledgement to
the submitted hash and draft revision. A held response preserved a newer
draft on the same file and edits after a file switch. Tests checked focus,
file-specific feedback, duplicate submission, retry and logout. The local
WebUI gate passed 128 unit and 55 browser tests, type-checking and the
production build. The evidence is
`reports/audit-consolidation/library-save-webui-test.json` under the
workspace output root.

### Sharing ignore policies

Rust `f7848085` reserves JSON capacity on admission for a rule snapshot or
edit. A committed edit can encode its response while the profile quota is
full. Only the encoded HTTP frame bytes retain the charge afterward.
Tooling `678b9e59` describes the existing 255 UTF-8 byte limit with one
schema shared by the query parameter, request and response. The grouped
Windows Core and REST run passed 19 checks.

Read the custom globs and built-in rule states as one SQLite snapshot through
the bounded persistence owner. A mutation reserves scanner admission before
SQL, then schedules the scan after a changed transaction commits. Caller
cancellation leaves both steps with the owner. Duplicate additions, absent
removals, and unchanged override states skip the scan. Error responses use the
same persistence codes as the other Library mutations.

Adding a custom pattern or disabling a built-in rule rolls back if the
resulting snapshot would exceed the Library reply budget. A smaller rule set
can still be saved. If a reduction commits while the remaining reply is
oversized, the API reports the committed outcome and the scanner uses the
saved state.

Rust `6c43142f` retains the SQLite edit and the scanner request through
publication. Focused Windows checks covered restart persistence, bounded
rollback and cleanup, and a committed edit whose caller disconnected before
the scanner ran. The maintained OpenAPI route check passed.

### Sorted Search cursor recovery

Rust `afedcb9b` returns HTTP 409 with `CURSOR_EXPIRED` when a valid
continuation names a claim absent from an existing search session. A client
can resume by requesting the first page with the same sort and direction.
An existing final anchor yields an empty success page. A missing session
returns HTTP 404. Desktop Search enables First page after a failed
continuation, matching the existing phone recovery control.

Five focused Windows Metadata tests and seven WebUI unit tests passed.
TypeScript and the maintained OpenAPI route check passed.

### Search response byte retention

Search session, result and observation reads reserve the exact encoded HTTP
body size against the same persistence byte limit while the database reply
is still live. List projection processes one row at a time. The HTTP body
holds its reservation until its final copy is released, so a slow reader
continues to count toward the existing limit after the handler returns.
Capacity exhaustion uses the existing `PERSISTENCE_BUSY` response.

Rust `6b658775` passed a focused Core check for output admission and the
last body clone or slice. The 22 Search REST checks and 14 shared encoder
checks passed on Windows.

### Settings session fencing

Rust `3b379ec3` forwards the current App session signal to Settings GET
and PATCH requests and checks it before publishing their results. The
held-response fixtures release an earlier save or reload after the
session ends and verify that it leaves the current snapshot and draft
alone even when the request completes. TypeScript and all 135 WebUI unit
cases passed in the pinned Windows unit lane.

### Independent Settings status cards

Rust `bde320fd` loads the editor and supporting status resources
independently. NAT refresh, VPN Guard probe, and IP Filter reload publish
the status returned by their own operation. Older reads cannot overwrite
a newer status or reset the editor's draft. TypeScript and all 138 WebUI
unit cases passed, including a failed auxiliary read, a failed editor
read, and a delayed NAT response after a successful refresh.

The operator selects the PR scope at the delivery checkpoint. Combined
candidate and native runtime qualification remain open.

## Partial storage capacity

Rust `6a3b9efb` returns the completed capacity readings at the request
deadline when storage inventory succeeded. Unfinished locations stay
visible with unavailable sizes. A blocked native call retains its probe
slot until it returns.

Three focused Windows REST checks passed, including a held mount probe,
the permit lifetime, and the normal configured-root inventory. Rust
`3ba94096` pins the [OpenAPI contract](../../api/REST-API-OPENAPI.yaml)
from Tooling `030860db`. The bytes retrieved from GitHub matched the
pinned digest and passed the static route and Settings checks.

## Settings response retention

Rust `4f38ef20` charges the exact response bytes to the existing
profile budget until the final body or frame reference drops. A
congested read can return `PERSISTENCE_BUSY`.

The Windows router fixture held response frames until pressure occurred,
released them, and observed a successful read at the same saved revision.
The saved, effective, and application state assertion also passed.

Rust `40790e13` reserves a PATCH response allowance before persistence
admission. After commit, the response keeps exactly its encoded wire charge
until the last body reference is released. The Windows Builder passed 17
focused REST cases. The new PATCH case kept frame slices alive until the next
request returned `PERSISTENCE_BUSY`, verified the database revision did not
advance, then retried successfully using that same revision.

Rust `e0b61c30` serves the compiled settings surface from one immutable JSON
encoding. Separate authenticated responses share its bytes. The Windows
REST test verified shared backing, version metadata, and generated schema
content. Eleven focused Core settings checks also passed after the fixture
update in `287c9065`.

Rust `f1dba8f0` lists `/api/v1/storage` in the settings catalog. The WebUI
opens Diagnostics and focuses the Storage panel from its Settings entry.
The two authenticated settings-surface REST checks, TypeScript, and 144 WebUI
unit tests passed, including programmatic focus on the Storage panel.

## Download source identity and continuation

Rust `3839c912` assigns a durable decimal ID to each remembered route in
fresh-profile schema 144. The owning download and source ID select exactly
one row for detail and operations. A retired ID stays retired on rediscovery.
Server LowID routing keeps its server tuple. Actions and names use the
peer hash where applicable, and source browsing requires an eligible
direct route.

Rust `f6679d84` derives the returned rows and continuation from one
SQLite read. The cursor keeps the last returned row ID. The row/byte-cap
lookahead checks for another row before hydrating its source and name data.

Focused Windows Core, Metadata, eD2K and REST checks cover list/detail
round trips, shared endpoints and hashes, retirement, validation, and
bounded continuation. WebUI TypeScript and 139 unit checks also passed.
The static OpenAPI and conformance route checks use the pinned providers.

### Download response wire retention

Rust `364b1da8` and `a85a1e79` charge the HTTP response
bytes for native download lists, item details, sources, parts and comments
until the last body or frame reference drops. The existing profile budget
reports PERSISTENCE_BUSY under pressure.

Windows router fixtures cover list continuation, source list/detail
agreement and recovery after held wire frames are released. They use
the existing public response envelopes.

### Download creation receipts and live source limits

Rust `1777f533` selects Tooling `02bc8e0a` and
Build Tests `205539be`. Both download creation routes declare a
`DownloadSummary` for HTTP 200 and 201. HTTP 201 carries the new resource
URI in `Location`. The read-by-ID route continues to return detail.
Download job, source and search session IDs reject values above the positive
SQLite signed row ID range. The maintained route and schema check passed.
Four focused OpenAPI fixtures exercised the two creation routes, detail,
and the ID bounds.

Rust `f020875d` reads the active transfer coordinator limit for Server UDP
and Kad source supplementation. In the local settings-owner regression a
live change from 600 to 20 leaves 20 saved and effective, with no pending
restart. Both discovery paths supplement up to 15 sources. Sixteen
coordinator fixtures passed, including the supported settings bounds.
A configured limit of one stays enabled and the upper supported value
uses overflow-safe arithmetic. Native x86 and live provider testing
remain separate.

### Exact native Library location paths

Rust `3c68a9b0` returns a Unicode native `path` when it can be represented.
For other native filenames it returns `path: null` with `displayPath`. Cached
presence is independent of path encoding. The WebUI labels escaped text as
display only. The API and maintained proof consumers distinguish the forms
without interpreting an escape as a pathname.

The selected Tooling `ad9544e7` contract passed the maintained route check,
and Build Tests `56ca135e` passed 13 iterator checks and the selected
OpenAPI fixtures. Windows REST tests passed cached presence, continuation
and cursor scope. TypeScript and all 140 WebUI unit tests passed. The real
Unix fixture with two filenames that render identically remains to be run.

### Live upload credit scoring

Rust `7ae1ea79` applies the admitted credit policy at upload scoring time.
The same queued, verified peers were ranked with weighting off, on and off
again without a reask. A separate Settings owner fixture confirmed the saved
and effective setting and the active upload queue policy after a live PATCH.
The ledger continues to record credit and the existing SecureIdent check
still gates eligibility for weighting.

### Peer browse and native resource IDs

Rust `6f9a46cd` uses the string `browseId` for live known-peer and
download-source browsing. That ID supports the full unsigned 64-bit
range. File search sessions retain their signed `searchId`. Rust
`49e3c183` clears the live browse ID when opening the saved peer list.

Rust `f5d33980` selects Tooling `bbe0a140` and Build Tests
`a60490da`. The OpenAPI resource IDs for known peers, servers and Library
roots share the signed SQLite row ID bounds used by their paths and
payloads. Focused Windows REST checks exercised validation, lookup and
exact serialization. The maintained OpenAPI checks, WebUI TypeScript
check and 140 WebUI unit cases passed.

### Live Settings updates

Rust `ef65b1e8` applies each runtime policy only when its admitted settings
change. An edit to the source cap keeps the reserved download pacing
budget intact. Changing the download rate resets that budget with the new
rate. The change uses the existing saved and effective Settings values.

Focused Windows Settings-owner checks cover the source cap, upload
credit, a disconnected writer, settings that require a restart together,
and the pacing reservation at a fixed time.

### Dashboard log budget

Rust `f774bb9e` includes the newest whole log records within a 1 MiB
encoded log-array budget for `GET /snapshot`. The daemon measures each
record with the normal JSON encoder before copying it. A long log tail
can therefore leave room for the rest of the dashboard response.

Four Windows REST log fixtures passed. With 1,000 escape-heavy records
in the buffer, the snapshot route returned HTTP 200 with a contiguous,
newest-first tail within the budget.

### Search local evidence during delivery

Rust `8556e823` keeps `local.downloadId` in Search after verified
delivery while that job still awaits finalization. The same result can
also show `local.lastCompletedAt`. The ID clears when the job finalizes
and its verified-delivery timestamp remains available.

The Windows Core fixture verifies both reads around finalization after
a category destination change. Metadata checks passed for claim size,
job order, and a lookup among 100,000 files and outcomes.

### Windows Settings paths

Rust `fc7fb638` requires profile-relative or fully qualified Windows
paths in the Incoming, Temp and IP filter file settings. It accepts
fully qualified drive paths, UNC shares and volume GUID paths. A rooted
path without a drive such as `\Incoming`, or a drive-relative path
such as `C:Temp`, receives a keyed validation issue.

Two Windows REST fixtures passed. A rejected edit leaves the saved
revision and effective settings intact. Valid storage paths still use
the normal pending-restart state.

### Exact delivered file paths

Rust `1a4a05ae` gives native download detail a required delivery object
with separate nullable `path` and `displayPath` fields. A Unicode exact
path preserves its recorded Windows namespace. The display field uses
the operator spelling, with escapes when the native path is outside
Unicode. Filesystem consumers use the exact field. Pending delivery can
have both fields null.

Rust `77e42aee` selects Tooling `e53f4ff1` and Build Tests
`268094cb`. The static route and schema check passed, and all 609
Build Tests cases selected by the push gate passed. They cover the
display-only shape, pending object, preserved Windows namespace, and
package proof declining a display-only filename.

Windows Core tests passed for the native Windows namespace, unpaired
UTF-16 display, ordinary Unicode delivery, and pending serialization.
The router fixture confirmed the required pending delivery object.
TypeScript and all 140 WebUI unit cases passed. The real Unix fixture
for a byte-invalid filename and an escaped lookalike is queued for
native qualification.

### Canonical Library location hashes

Rust `fa1185bb` uses the shared lowercase hex validator for direct Core
Library location reads. The REST route already validates the canonical
hash before the cursor. The Windows Core fixture rejects the same
hash in uppercase even when a continuation is supplied, and the
lowercase read still succeeds.

### Public IPv4 VPN ranges

Rust `35bae674` excludes the reserved 240.0.0.0/4 range, including
the limited broadcast address, from public VPN CIDRs. The Windows
Settings fixtures passed for CIDR normalization and the adjacent public
boundary. The REST fixture passed for reporting the offending field
and preserving saved and effective settings.

### Independent Storage Diagnostics probes

Rust `0269aa64` probes storage locations with at most two native
workers. One stalled path leaves its capacity unavailable while another
worker measures healthy locations. A refreshed report skips a path
whose previous probe is still running. The stalled probe retains its
worker slot until the native call returns.

The two focused Windows worker fixtures and the authenticated
configured-root route fixture passed. The blocking fixture verifies that
later healthy paths still report capacity and that a refreshed inventory
does not start a second probe for the held path. Physical mount and
packaged WebUI qualification remain open.

### Shared Windows filesystem validation

Rust `b3ff4de8` uses the same Windows path syntax check for saved file
settings and category paths. It accepts profile-relative names,
fully qualified drive paths, network shares and volume GUID paths.
Windows rejects device namespaces and invalid characters in paths or
share names before the settings revision advances. The focused category
and authenticated Settings fixtures passed, including saved and
effective state remaining intact after an invalid PATCH.

### Exact Storage Diagnostics paths

Rust `d4a1c623` exposes the configured or selected native path in
`path` and the operator-facing label in `displayPath`. A path with
unrepresentable native code units has a null exact path and an escaped
display label. The WebUI uses the display field. The exact OpenAPI
bytes are pinned to Tooling `854759eb`.

Windows passed the three worker and path fixtures and the authenticated
storage route fixture. TypeScript and all 144 WebUI unit cases passed.
The published OpenAPI route check and three workflow binding tests also
passed. The Unix escaped-byte fixture and packaged clients remain to
be exercised across platforms.

Rust `069d8096` stores category temp and incoming directories with their
explicit Windows namespace. The file-backed Windows regression retained
both verbatim paths and the associated download identity after restart.
The category syntax fixture passed on the same revision.

### Storage Diagnostics response admission

Rust `f9cd61a6` measures and admits the encoded storage response
through the same Native byte budget as other resource reads. The
transport holds that allowance until the last body slice is released.
The pinned contract describes `PERSISTENCE_TOO_LARGE` for oversized
responses and `PERSISTENCE_BUSY` when admission capacity is occupied.

Rust `70196c35` releases the pending path queue with its HTTP request
even while an individual platform probe remains blocked and owns
its worker slot. Five focused Windows Storage Diagnostics checks
passed. The route fixture covers response slices, exhausted admission
and successful retry. The blocked-mount fixture confirms that a
timed-out request drops its queue.

### Storage inventory snapshot

Rust `f1eda5bd` reads retained download paths, delivery journals,
category paths and active sharing roots in one SQLite transaction.
Rust `0e86e4ae` sorts only the category rows included in the byte
budget. The query plan seeks through the active sharing-path index
and uses primary-key lookups for the paths. Neither inventory query
needs a temporary sort.

Rust `4c5b8197` reports `PERSISTENCE_TOO_LARGE` for an inventory
beyond its budget and `PERSISTENCE_BUSY` for temporary capacity
pressure. Six focused Windows Metadata and REST cases passed,
including category deletion, retirement and journal cleanup,
HTTP response retention, and the oversized inventory response.

### Canonical 128-bit identifiers

Rust `8a397eef` uses one ASCII hex parser for eD2K hashes and Kad node
IDs. It preserves both wire byte orders and returns the existing parse
error for malformed text. All 116 Windows Kad codec tests passed.

Rust `32cfaca8` shares the lowercase MD4 decoder for native hash paths,
Library cursor anchors, and direct Core validation. The 26 focused
Windows REST cases cover valid continuations, invalid uppercase
anchors and paths, and expired anchors. The documented OpenAPI syntax
already matches the shared decoder.

### Search source-count evidence

Rust `ace066bd` uses fresh-profile schema 147 to retain one source-count
observation pointer per search result. The latest valid pair is selected by
session-local observation time, then by observation ID. Repeated older IDs
can become the latest report again. Reports with incomplete or inconsistent
counts leave the current pair in place. The pointer and membership commit
together, and deleting the session clears the pointer while preserving the
permanent observations. List and detail reads use the existing
`reportedSourceCounts` response shape.

The Windows metadata suite passed 426 tests at Rust `5479ce59`, including a
report surviving more than 32 incomplete variants, late arrival ordering,
session isolation, deletion, reopen, and foreign-key index coverage. This
revision also corrects the settings byte-limit fixture to use valid Windows
path syntax.

### Settings preparation and commit

Rust `e4b5b5b4` prepares the typed settings candidate and the exact SQLite
document once. The profile owner uses that candidate to plan live application
and bound the reply before requesting the commit. The commit accepts the
prepared document on its originating store only and checks the saved revision
again inside the transaction. The public request, response, and revision
formats stay the same.

Windows passed 12 metadata and 11 persistence-owner tests, including exact
document readback, two already-prepared writers, replay rejection, rollback,
uncertain commit handling, and live publication after caller disconnect.

Rust `16ccafc9` runs CLI single-key changes through the same typed edit
as REST. Candidate validation checks the encoded byte limit without
allocating a second settings document. All 34 Windows settings cases passed.

Rust `2493119d` validates saved incoming and temp directories against one
native byte limit after profile-relative resolution. REST and offline edits
keep the original path spelling and share the candidate check after the
revision comparison. Startup and container staging use the directory that
will own the running profile. The grouped Windows run passed 56 cases,
including startup refusal, exact Settings conflict and validation responses,
the saved-document limit, and retained HTTP bytes.

The typed Settings surface declares whether text must contain a nonblank
character. An interface binding accepts a selector or explicit null.
Whitespace-only input is rejected before a new saved revision is written.

### Library root reads

Rust `72bb99c9` keeps the library root point and page response bytes
charged through the last HTTP frame reference. The response still uses the
existing root document and continuation. Five focused Core and four
REST checks passed on Windows.

Rust `9fdfd3e0` also reserves response capacity before root creation or
watch changes. The grouped Windows run passed 50 Core and eight REST
cases, including the maximum native path, full profile quota, final HTTP
frame release, create scan ownership, and watch subscription behavior.

### Library mutation receipts

Rust `3c800308` preserves earlier tag batch outcomes when an item's commit is
uncertain. The affected item reports `PERSISTENCE_UNAVAILABLE`, later items
report `PERSISTENCE_CLOSING`, and the profile owner stops taking work. Ordinary
statement failures still allow later items to run. The pinned OpenAPI and
validator describe both per-item outcomes. Eighteen Windows tests and 151
OpenAPI checks passed.

Rust `94458464` reserves the wire allowance for a sharing batch before applying
the first item. Sharing and settings writes use the same reserved encoder. After
encoding, only the exact wire bytes remain charged through the final HTTP frame
reference. Windows passed 27 focused tests, including a full quota, delivery of
100 ordered per-item errors, and the existing settings write response checks.

Rust `fd7b357d` reserves wire capacity for tag replies before SQL. The encoder
returns the unused allowance and charges the exact JSON bytes through the final
HTTP frame reference. Five Windows Core and five REST cases passed, including
serialization with a full quota, create location, scoped paging and ordered
batch outcomes under commit uncertainty.

Rust `d2c21a5f` applies the same uncertain-commit behavior to Library
sharing. The native worker marks cached sharing authorization for revalidation
before releasing the affected hash. The batch preserves earlier successes,
reports the uncertain item, marks remaining hashes as unattempted, and
closes profile admission. Twenty-one focused Windows cases passed, including
the sharing response with all three outcomes, native publication invalidation,
and ordinary statement rollback.

### Category paths and upload priority

Rust `0a895db1` uses the same field-presence decoder for category paths
and download category changes. In a category patch, omission keeps the
configured path and JSON null clears it. The 18 focused Windows checks
cover both forms, invalid input and persisted paths after restart.

Rust `c4feb40a` uses the download job native-byte limit for resolved
category temp and destination paths. Oversized create and patch requests
fail before SQLite writes. The 38 focused Windows checks include profile
expansion, null clearing and a storage inventory whose individually valid
paths exceed the aggregate response budget. Tooling `bc5306b8` records
the resolved byte limit in OpenAPI.

Rust `18948b73` pages native categories in creation order. The response
holds at most 100 rows and at most 2 MiB of JSON. A deleted anchor still
advances the cursor. The WebUI keeps one management page and collects
only the names it needs for Download and Search selectors. The focused
Windows run passed 27 Core and REST tests. All 150 WebUI tests and 349
Python harness checks passed, including the selected route inventory.

Rust `26cfb87f` uses one six-mode upload priority in Library reads and
writes, the retained transfer worker and SQLite. The existing JSON and
SQLite tokens retain their spelling. Five Core and seven REST cases cover
the native read/write path. Eight earlier transfer cases cover the SQL,
cache and publication behavior of a priority change.

Rust `d665e3b7` applies the Library sharing commit fence to priority and
note edits. The Windows Core cases confirm that an uncertain commit refuses
subsequent profile writes and rolls back the edit and the Kad note schedule
together. The successful disconnected-caller case still publishes both
network updates.

### Library size and statistics pages

Rust `220833ac` folds cached names only for display-name ordering or
substring filtering. Ordinary size and statistics pages can use a cold
name projection. Twelve Windows Metadata cases passed, including first and
continuation pages on a cold projection, name-filtered reads, and indexed
queries across 100,000 hashes.

### Download creation receipts

Rust `12aeca29` reserves response capacity before admitting both direct
and search-origin download creation. The exact encoded response stays
charged until the last body reference is released. Four Windows Core cases
cover refusal before a new row, exact JSON escaping, and retained body
slices. Three Windows REST cases cover 201 with Location, 200 for duplicate
requests, and the search-origin handoff.

Rust `b6da42c4` preserves the selected Search display name when admitting
a download and preparing its execution. Raw network observations retain
their own text and go through repair at intake. The Windows stopped-intent
route case confirms that Search, the creation receipt, Download detail and
Library detail use the same name. The AICH admission case also passed.

Rust `eaf2ad1c` uses one platform-independent filename rule for native
Search extensions, filename-family inference and suffix filtering. Both
slash forms mark a filename component boundary. The focused eD2K and REST
checks cover dotted directory names, compound suffixes and exact display
text.

### Library filter identity and configured server addresses

Rust `bfcdb639` uses the indexed query's effective search and tag filters
to scope Library cursors. The Windows route fixture resumed the same page
sequence through case and whitespace aliases and rejected changed filters.

Rust `fce165ec` rejects NUL in an explicitly configured server address
at REST and direct Metadata admission. The Windows validation and CRUD
fixtures passed. They cover HTTP 400 with an empty saved catalog and a
successful padded numeric address. Tooling `ff4d8c4e` carries the matching
OpenAPI address and Library filter constraints.
