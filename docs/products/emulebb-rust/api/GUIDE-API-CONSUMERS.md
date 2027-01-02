---
description: Authenticate to the eMuleBB Rust REST API and integrate using its OpenAPI contract and event stream.
---

# Use The REST API

The Rust daemon and its embedded browser console share the native `/api/v1`
contract. Start the daemon through [first launch](../reference/GUIDE-GETTING-STARTED.md)
and obtain its private API key. The canonical
[OpenAPI document](REST-API-OPENAPI.yaml) and [contract notes](README.md) define
the routes, fields and errors for the daemon.

## Make A First Request

Use the daemon's configured address. These examples use the default port
20017 on the same machine. In Bash, read the key privately to keep its
value out of shell history.

```bash
read -r -s -p "API key: " API_KEY
printf '\n'
curl --fail-with-body --include \
  -H "X-API-Key: $API_KEY" \
  http://127.0.0.1:20017/api/v1/capabilities
```

Use this equivalent request in PowerShell.

```powershell
$secret = Read-Host 'API key' -AsSecureString
$headers = @{ 'X-API-Key' = [System.Net.NetworkCredential]::new('', $secret).Password }
$response = Invoke-WebRequest -UseBasicParsing -Headers $headers -Uri 'http://127.0.0.1:20017/api/v1/capabilities'
$response.Headers['X-Contract-Version']
($response.Content | ConvertFrom-Json).data
```

Keep the variables for subsequent requests in the same shell. Clear them
when finished with `unset API_KEY` in Bash or
`Remove-Variable secret,headers,response` in PowerShell. Keep the header
value out of logs and screenshots.

Authentication is **`X-API-Key` only** for all `/api/v1` routes. There is no
Basic/Bearer login exchange or query-token substitute. Keep the key out of URLs,
committed scripts and public reports.

### Remote management

The daemon serves plain HTTP. Keep the listener on loopback when possible.
For remote use, terminate TLS at a trusted reverse proxy and restrict direct
access to the listener. Forward the API key without logging it. Allow
streaming responses and disable buffering for server-sent events.

Each listener accepts up to 64 concurrent non-loopback connections. Excess
connections close before a request reaches the API. Remote clients have 60
seconds to finish headers and another 60 seconds to send a request body.
A body timeout returns HTTP 400 before the handler runs. An idle connection
or stalled response expires after 60 seconds. Active handlers can take
longer and event stream keepalives renew the response timer. Remote HTTP 401
responses incur a 250 ms delay. Correct the key before retrying.

These limits use the immediate TCP peer. A local proxy connecting over
loopback must enforce its own connection, request and authentication limits.
Forwarded address headers cannot change the daemon's classification. Keep
local shutdown access available. Verify the outcome of a disconnected write
before resubmitting it.

## Contract And Response Handling

Check response header `X-Contract-Version` and
`GET /capabilities` → `data.contractVersion` (currently `2.0.0`). The daemon,
console, and first-party tools evolve together. Match your integration to the
contract version reported by the running build.

Ordinary successful JSON responses contain `data` and `meta`. Errors contain an
`error` object with `code`, `message` and `details`. Streaming and empty responses
have their documented shapes. Do not assume every successful request is a JSON
envelope. Unknown/retired request fields are errors, not compatibility aliases.

| Status | Typical meaning |
| --- | --- |
| 401 | Missing or incorrect key |
| 400 | Invalid fields, values or request shape |
| 404 | Requested resource does not exist |
| 409 | State conflict or expired cursor |
| 503 | Service unavailable/busy for the requested operation |

Use documented machine-readable error codes and details, rather than parsing
English messages. Respect the exact operation schema and re-read state after a
conflict. Do not blindly replay mutating requests.

The unauthenticated `GET /healthz` probe sits outside `/api/v1`. It
returns an empty HTTP 204 while running and HTTP 503 during shutdown.
It exposes no private application state.

## Explore Without Guessing DTOs

Use authenticated GET requests under `/api/v1` to read `/app`, `/status`,
`/network` and `/downloads`. To start a search, send a JSON body to
`POST /searches`.

```bash
curl --fail-with-body \
  -H "X-API-Key: $API_KEY" -H 'Content-Type: application/json' \
  --data '{"query":"Sample File","method":"automatic"}' \
  http://127.0.0.1:20017/api/v1/searches
```

Creation returns HTTP 201, session metadata and its `Location`. A session
can queue while a compatible network connects. The `automatic` method
prefers a ready eD2K server and can use Kad for compatible searches.
Add `"minCompleteSources":1` to require at least one reported complete
copy and limit Automatic to eD2K. Omit that field or use zero for Kad.

A session can wait briefly even when a server is connected. On the same
TCP connection, the daemon waits at least one second after a valid search
page before starting a new keyword query. It can still request another
page of the current query. Poll the existing session before submitting
another search.

Read session metadata with `GET /searches/{searchId}` and cursor-paged
summaries with `GET /searches/{searchId}/results`. The default sort puts
the results with the most sources first. All
twelve documented sorts support both directions with claim ID as tie-breaker.
Unknown sizes and ratings sort first ascending and last descending. The
summary rating is the highest reported value, or null when unreported.
Use the returned opaque cursor with the same session/sort/direction. Pages are
limited to 1..200 rows and a byte budget, so `hasMore` controls continuation.
If the API returns HTTP 409 with `CURSOR_EXPIRED`, request the first page of
that session with the same sort and direction and omit `cursor`.

To link a new session, send optional `parentSearchId` with the ordinary
`POST /searches` body and your chosen criteria. It is an exact decimal ID string.
Null or omission creates an unlinked session. The parent supplies provenance.
The new session starts empty and collects its own network results. An absent
parent returns HTTP 404 without creating a session. Deleting a parent clears
its children's link while preserving the children, criteria and results.

Stop collection with `POST /searches/{searchId}/stop` and no body. HTTP 204
confirms that collection is frozen and execution cancellation is requested.
The session and collected results remain browsable. Repeated stops are
idempotent, existing terminal sessions stay unchanged, and an unknown ID returns
HTTP 404. Stopped sessions expose status
`stopped` and null `completedAt`.

**Interpreting an empty search**

Read `GET /searches/{searchId}` and keep `status` and `statusReason` visible.
A timeout, incomplete transport, cancellation or failed dispatch can accompany
any local outcome. Check `resultCount` first. If it is positive, an empty page
or view has no bearing on whether the search found results.

If the daemon cannot save the final status, it retries the write up to
twice without repeating the network search. A persistent failure can
produce `search-finalization-storage-failed` in the running daemon.
Check the profile volume and logs. Keep any results already stored and
refresh the session before starting a new search.

For a zero result count, compare `progress.observedCandidates` with
`progress.locallyFilteredCandidates`.

- Zero observed means the client has processed no candidates so far.
- Equal positive counts mean local filters excluded every observed candidate.
  Relaxing a criterion may help.
- Other counts are inconclusive. Refresh the session while collection continues.

Each eD2K hit or usable Kad entry processed by local matching counts once.
Aliases on one Kad entry count together. Repeated hits count separately across
pages and attempts, even when they merge into a single result. The counts say
nothing about what a remote server filtered. They do not count malformed Kad
entries or result limits as filter exclusions.

For a server or global reply, the daemon checks `artist`, `album` and
`title` separately. Each requested field must match its reported value
or, if that field is absent, the reported filename. The check accepts
an exact value or all the requested words, ignoring case. A conflicting
tag rules out that reply even when the filename matches. Automatic uses
the reply's origin. Kad keeps its own tag comparison. The codec filter
still requires an exact match ignoring case.

Read each observation's `rawName` and `media` together. For example,
`Example Artist - Sample.flac` can match an `artist` value of `Example` while
`media.artist` is `null` on that observation. A summary can combine
reports from several sources. Check the individual reports if you
require an explicit tag.

Progress is ephemeral. Session detail keeps it for the latest 64 settlements
in this process. Treat null progress or missing counters as unknown, including
when reading a list, after restart or eviction, or with an older daemon.

Result summaries can include a `nameWarning` with reason `conflicting-titles`.
At least three titles with no shared distinctive words were each reported by
at least two different IPv4 /24 networks for this session and claim. Ports
and repeated reports add no votes. Networks with contradictory names do
not corroborate either title. A single observed high-ID source suppresses
the warning. Reporting networks can include servers and Kad nodes, so
`reportingNetworks` cannot be used to estimate file availability.

Use `distinctTitles`, `reportingNetworks` and `observationsReviewed` to
explain the warning. The sample covers at most 32 distinct observations,
highest observation ID first. `truncated` means more exist. Long or generic
names and missing endpoints may contribute no evidence. Translations can
also produce conflicting titles. Review the observations before deciding
whether to download. A missing or null warning provides no guarantee about
content. This signal never changes result order, peer policy or publication.

Select a summary with `GET /searches/{searchId}/results/{resultId}`. Raw provenance
has its own `/observations` cursor page, preserving unknown values as null and
session-local occurrence counts. Set `scope=notes` to read retained Kad notes
and ratings for that exact claim. Note counts describe corpus receipts, and a
reported zero rating is distinct from an unreported rating. Start from the first
page when changing scope. Metadata timestamps are Unix seconds. Traversal
is weakly consistent while a live session changes. Retained terminal membership
and summaries are frozen. No client-side full-history sort or per-client snapshot
is needed. Select the result’s permanent `id`, then download that exact hash/size claim
through `POST /searches/{searchId}/results/{resultId}/download`. A null
`sizeBytes` admits a download waiting for metadata. Admission returns
`DOWNLOAD_CONFLICT` if the selected size or advertised AICH root conflicts
with accepted content or an active job. The advertised root is a consistency
check and does not establish a new job's AICH root. Search results retain
known zero-byte observations. A known size must be positive and within the
supported eD2K bounds to create a download.

Kad can also supply matching AICH reports from independent responders.
The daemon keeps a limited set of those reports in memory to help
start downloads. A restart or a large search can leave a result
without that extra evidence. The saved result is still available.
For direct admission, use `POST /downloads` with the documented
`DownloadCreateRequest` source. Both creation routes return a `DownloadSummary`.
A new job returns HTTP 201 with its resource URI in `Location`. An existing
active job returns HTTP 200. Read `GET /downloads/{id}` for verification,
delivery and failure details. Open a delivered file using the exact Unicode
spelling in `delivery.path`, including any recorded Windows verbatim prefix.
Use `delivery.displayPath` in the interface. It may omit that prefix or
escape native code units that cannot be represented as Unicode. In the latter
case `delivery.path` is null. Both fields are null before path selection.

### Diagnose a queued download

For a queued job, `waitingReason` in the summary distinguishes `network`,
`sources` and `resources`. Read `waitingDetail.code` in `GET /downloads/{id}`
to distinguish `storage-unavailable` from `scheduler-capacity`. The first
can require a disk or mount fix. The second means the job is waiting for
a free slot. A non-null `waitingDetail.nextEligibleAt` gives the earliest
retry in Unix seconds. Let the daemon schedule it.

### Edit a name and recover a delivery

For an interactive rename, read the detail and offer the edit when
`nameEditable` is true. Send only `{"name":"New.bin","expectedName":"Old.bin"}`
to `PATCH /downloads/{id}`. Copy `expectedName` exactly from the detail's
`name`. A stale name or a delivery decision returns HTTP 409. Reload the same
ID after HTTP 204 or 409. Keep the proposed value for review when another
edit is possible. Do not automatically retry with the new name.
`sanitizedName` previews the filesystem spelling before destination limits
and collision suffixes. Use `delivery.displayPath` once available.

Check `deliveryRetry` on the same detail response. A null value offers
no retry. For `mode: "automatic"`, let the daemon retry. For
`mode: "manual"`, correct the destination or free disk space, then send
only `retryDelivery` to `POST /downloads/start`. Replace both example
strings with the exact `id` and `deliveryRetry.generation` from the detail.

```json
{"retryDelivery":{"id":"42","generation":"3"}}
```

Inspect the single item in the HTTP 207 response. An `accepted` result
schedules another attempt using the verified data. A stale generation,
stopped job or completed delivery returns `unchanged`. Inspect `error`
on failure. Read the job again to confirm delivery before reporting success.

A Search result can contain both `local.downloadId` and
`local.lastCompletedAt` while a verified file has reached its destination
and the job is still finalizing. Follow the download ID for the current
job state. The delivery timestamp remains after the job finalizes.

### Control and verify downloads

An eD2K file link can carry IPv4 and hostname sources. The daemon saves the
hostname hints when it creates the job. It resolves them when the job is
eligible for source acquisition and exposes accepted IPv4 results through the
same source endpoint as numeric hints.

A download-control batch can report `PERSISTENCE_COMMITTED` for an item after
its change is saved. When the item's `error.details.committed` is true, read
`GET /downloads/{id}` before issuing another control. A completed removal
returns HTTP 404 when the client reads that ID.

For `POST /downloads/verify`, inspect each item in the HTTP 207 reply.
Only `verification: "full"` confirms that the entire file passed. A value of
`partial` covers the previously verified parts of an incomplete file.
`partial-damaged` means at least one of those parts failed or was missing.
Handle skipped checks and typed per-item errors separately. Earlier daemons
can omit `verification`, leaving the extent of the check unknown.

### Browse a peer and queue files

Read source rows from `GET /downloads/{id}/sources` and use the row's decimal-string
`id` as `{sourceId}` for that download. Browse a connected peer with
`POST /downloads/{id}/sources/{sourceId}/operations/browse`. Poll with `GET`
and `/{browseId}` appended until collection finishes. Use `offset` and `limit`
to page the retained files. See the
[peer browse contract](README.md#browse-peer-shared-files) for status and friend
enrollment.

A live or saved file can include `peerMetadata`. Label these ratings and
media fields as peer reports. Missing fields are unknown. Keep the reports
separate from your local ratings and verified library metadata.

To queue a live result, submit the completed page's string ID and exact file
fields to `POST /downloads`. A request to queue a stopped job looks like this.

```json
{
  "source": {
    "type": "peer-browse",
    "browseId": "9007199254740993",
    "hash": "00112233445566778899aabbccddeeff",
    "name": "Sample.bin",
    "sizeBytes": 2048
  },
  "intent": "stopped"
}
```

The daemon resolves the source from its own observations. Use the latest
completed browse within ten minutes, while the daemon still retains it.
On HTTP 400, refresh the listing and verify the selection. For saved lists,
use a `content` source without a browse ID.

### Read a waiting upload's score

Read `GET /upload-queue?limit=20` for current ranks. Request
`GET /upload-queue/{id}` for one peer's `data.scoreBreakdown`.
The list omits this field. The detail includes `score`, `creditRatio`
and `filePriorityScore`. Keep the rank and score separate. A lower
`queueRank` means a position nearer the front.

A peer can move or leave between reads. Refresh the list if a detail
request returns HTTP 404. If a cursor returns HTTP 409, start again
at the first page. A zero score can have several causes. Avoid
inferring a ban or a [key conflict](../reference/GUIDE-NETWORKING.md#check-a-waiting-upload)
from that number alone.

### Inspect and revoke a ban

`GET /bans` lists active peer and IPv4 bans even when the original
transfer is gone. These in-memory entries expire after four hours.
Follow `nextCursor` whenever `hasMore` is set, including on an empty
page after expiry. Start again at the first page to look for new bans.

Use the current opaque ID with `POST /bans/{id}/operations/revoke`.
A renewed ban has a different ID. Revoking a peer ban leaves a separate
IPv4 ban in effect, and vice versa.

### Check the active IP filter

Read `GET /ip-filter` before replacing a local list. The response describes
the running daemon. If `reloadable` is false, check the saved path and
enable the filter. Restart to apply a changed path or enablement setting.

To refresh the contents at the active path, replace the local UTF-8 file
and send `POST /ip-filter/operations/reload`. Check `configured` and
`loadedSha256` in the response. With no file configured, the operation
returns the current status and does no work. Compare the digest with the
SHA-256 of the file you intended to load. Hash the original bytes,
including line endings and any lines the parser skips. A file that
cannot be decoded as UTF-8 fails the reload. `rangeCount` counts valid ranges
before the configured level determines which addresses to block.

If reading the file fails, the previous index stays active. If the daemon
returns 503, wait for the current reload to finish and read the status
again before deciding whether another reload is needed.

### Manage library sharing

Send `POST /library/files/sharing` with `enabled` and 1–100 distinct
known hashes. This example disables sharing for all complete copies of a
file. Partial exchange remains independent. Already accepted requests
can finish.

```json
{"enabled":false,"hashes":["00112233445566778899aabbccddeeff"]}
```

Check each item in the HTTP 207 reply in request order. Changes can finish
after a disconnect. Read current `sharingEnabled` values before retrying
an uncertain request.

When using `GET /library/files/{hash}/locations` to find a local copy, a
present row with a string `path` has a last-verified native filename. A null
`path` can still be present. Use its `displayPath` for display and skip it in
operations that need to open an exact filename.

Root management uses the bounded `/library/roots` collection and immutable
`/library/roots/{id}` resources. Creation rejects duplicate and overlapping
paths. Deletion preserves payload files. Patch `watchEnabled` to opt in to
native monitoring. It defaults off, including managed roots. Managed roots
cannot be deleted. Use `/library/scan` for explicit scans and cached progress,
and `/library/ignores` for ignore rules. A changed rule schedules a scan after
it is saved. If an error returns `PERSISTENCE_COMMITTED` with
`error.details.committed` set to `true`, the edit was saved. Read the current
rules or scan status before retrying.

If a file is missing after a scan, read `GET /library/scan`. Under
`data.reloadProgress`, `failedHashCount` counts failed attempts and
`skippedFailedCount` counts files skipped because an earlier failure
still applies. For an unchanged file, fix the access problem and allow
60 seconds after an I/O failure or five minutes after a generic ingestion
failure. Then use `POST /library/scan` if no scan is scheduled. These
intervals make the file eligible for another attempt. They do not start
a scan. A successful retry clears the failure record.

### Update settings and follow events

Read and edit saved product settings at `/settings`. Use the last returned
`meta.settingsRevision` as the PATCH `expectedRevision`. `PERSISTENCE_BUSY`
means the attempt was refused before saving. If the response says
`PERSISTENCE_COMMITTED` or the outcome is unknown, read the current settings
and revision before retrying.

When editing `/categories/{categoryName}`, send only the fields you intend to
change. A comment-only body such as `{"comment":"Movies"}` retains both
path overrides. Send `{"tempDir":null}` to clear the temporary path override,
or send a path string to replace it. The same rule applies to
`destinationDir`. An empty string clears the comment.

Use an HTTP streaming client or browser Fetch with the `X-API-Key` header
for SSE. Send `Last-Event-ID` when reconnecting. On `sync.reset`, refresh
bounded `GET /downloads` pages and any `GET /downloads/{id}` details the
client tracks. A category deletion that clears assignments on visible
downloads emits one `bulk-change` reset in the current event epoch.

## Start with local discovery files

For VPN forwarding, reachability checks and Kad Buddy setup, see
[Networking](../reference/GUIDE-NETWORKING.md).

New profiles default to `false` for `network.autoConnect`,
`network.autoSeedDiscovery` and `network.publicStun` on all platforms.
Set them independently. Upgrades preserve previous behavior and changes
take effect on restart. `network.publicStun` controls optional
[public IPv4 discovery](../reference/GUIDE-NETWORKING.md#public-ipv4-discovery).
VPN Guard still performs its required checks.

`network.autoSeedDiscovery` allows enabled networks to fetch missing
lists. The daemon retries failed
downloads after 30 seconds and doubles the interval up to one hour.
`network.autoConnect` controls connection attempts separately. Explicit
URL imports still need an admitted route. List providers see the caller's
outbound IP address.

Send the original file bytes with the usual credentials and
`Content-Type: application/octet-stream`. The limit is 8192 bytes.
Use `POST /api/v1/servers/operations/import-met-file` for server.met and
`POST /api/v1/kad/operations/import-nodes-file` for nodes.dat. An upload
needs no route. It cannot enable a network or initiate a download.

Compare `recordsRead` with `recordsAccepted`. A valid empty routing
list initializes that source and leaves existing records in place.
If all decoded records were ineligible, a new profile still needs a
usable list. A `bootstrapOnly` result supplies edition 1 Kad hints for
the current process. SQLite retains admitted durable records. The daemon
does not keep the uploaded document.

## Check subsystem health

Use `GET /healthz` for process readiness. A ready process can still have a
blocked route or a storage problem. Use authenticated `GET /api/v1/diagnostics`
or `runtimeDiagnostics` in the status response to distinguish these cases.

- `p2pEgressBlocked` follows the route guard. Review the network status
  for the cause before reconnecting.
- `downloadsWaitingForStorage` counts up to 256 jobs in the scheduler's
  30-second observation window. It does not probe disks.
- `diagnosticOutputBlocked` reports a packet writer fault or storage
  restriction. Review `diagnosticWriter` for the current reason.
- `persistence.available` becomes true on creation of the persistence
  owner. A false value before its first use is normal. Check `faulted`
  for a failed owner and `busy` for refused admissions.

Compare changes in `persistence.bulk`, `operator` and `background`
between samples. Each class counts admitted work and stages that take
at least `slowThresholdMs` (100 ms). `slowAdmission` measures entry
into the owner, `slowQueue` measures time before service and
`slowService` includes preparation and database work. `slowPublication`
measures publishing the result where the owner can separate that step.
An operation can contribute to several counters. For example, rising
`bulk.slowService` together with `operator.slowQueue` indicates that
commands are waiting while bulk work is slow. Counters reset when the
owner restarts. Keep collection and alerts in the monitoring client.

## Look up one endpoint's hostname

Choose an IPv4 address from a known eD2K server, Kad contact or upload peer.
Enable `network.hostnameLookup.enabled` and configure
`network.hostnameLookup.dnsServers` with a resolver reachable through the
current P2P binding. Send an authenticated
`POST /api/v1/network/operations/lookup-hostname` with a JSON body such as
`{"ip":"192.0.2.1"}`. Replace the example with the endpoint's address.

Only an explicit request starts a reverse DNS lookup. Enabling the setting
and reading status leave DNS idle for this operation. VPN Guard applies and
the daemon never falls back to the system resolver for PTR queries. Forward
resolution of configured destinations works independently.

On HTTP 200, inspect `data.hostNameStatus`. A duplicate request can return
`queued` while the original runs. A completed lookup returns `resolved`
with `hostName`, `notFound` for no PTR record, or `failed` with
`hostNameError`. The daemon caches positive and negative results.
`hostNameResolvedAt` is the completion time in Unix seconds.

HTTP 404 means the endpoint is unknown. For HTTP 409, check the setting,
resolver list and VPN Guard. For HTTP 503, check the P2P route and
`error.message` for a busy or cancelled lookup before retrying.

## Inspect a gateway lease

Call authenticated `GET /api/v1/nat` to check automatic port mapping.
Read `data.enabled` first. When mapping is enabled, look for each
expected transport in `data.mappings`. For example, one element might
describe a router that translates TCP port 4662 to 50123.

```json
{
  "name": "ed2k_tcp",
  "protocol": "tcp",
  "localAddr": "192.0.2.10:4662",
  "externalAddr": "203.0.113.10:50123",
  "leaseKind": "finite",
  "leaseExpiresInSecs": 45,
  "mappingMethod": "pcp_v2",
  "backend": "pcp-natpmp"
}
```

Use `mappingMethod` on each grant to tell PCP v2 (`pcp_v2`), PCP v1
(`pcp_v1`), negotiated NAT-PMP (`nat_pmp_v0_native`), direct NAT-PMP
fallback (`nat_pmp_v0_direct`) and UPnP IGD (`upnp_igd`) apart. Both
NAT-PMP paths use wire version zero. The provider name alone cannot
distinguish them. Verify inbound connectivity separately.

Check `protocol` even when TCP and UDP share a port number. For a
`finite` lease, `leaseExpiresInSecs` rounds the remaining time up to
the next second. Both `permanent` and `unknown` return `null`. Use
`leaseKind` to tell them apart. Expired mappings drop out of the list.

Read `reconciliation.configured` for the selected provider order and
`reconciliation.attempts` for what happened in the last completed cycle.
A provider may be deferred, absent, busy or blocked by the route policy.
The order of attempts can change on renewal to preserve the current owner.
A grant can cover just one requested renewal. Check the live TCP and UDP rows
separately before reporting both mappings.

`exchange` distinguishes a confirmed request submission (`request_sent`)
from a gateway response (`gateway_reply`). A value of `none` means the
exchange was not established by the available evidence. Require `unsupported`
and `gateway_reply` from each configured provider before treating a mapping
operation as unsupported. Conflicts, resource exhaustion, timeouts and
policy denials cannot establish this. Compare
`routeId` only within one manager lifetime and discard observations when
it changes. A null reconciliation cannot establish a provider attempt.

After correcting a gateway problem, use authenticated
`POST /api/v1/nat/operations/refresh` once with peer networking active.
Check `data.lastError` and the returned mappings even on HTTP 200.
Let the daemon handle subsequent renewals. Check
[peer reachability](../reference/GUIDE-NETWORKING.md#check-peer-reachability)
separately.

## Check LowID recovery

Use `GET /api/v1/network` and inspect `diagnostics.kadRecovery` when a
firewalled client stops making progress. Read it together with readiness
and the Kad firewall verdicts. An inactive network returns zeros.

- `probeGradingPaused` indicates broad UDP silence. `heldContacts` counts
  expired contacts awaiting another check. Held contacts gain no trust.
  `agingPauses` counts transitions and `probesWhilePaused` counts recovery
  datagrams sent during a pause.
- `buddyCandidates` counts unexpired hints in memory, including the subset
  with missed replies in `unansweredBuddyCandidates`. A hint confers no
  right to forward callbacks. Each search can try five of the 16 hints,
  with a 14-day expiry and fresh route, UDP and TCP checks.
- `buddyReasksAccepted`, `buddyReasksFull` and `buddyReasksClosed` describe
  local UDP command admission. A full queue can recover on rediscovery.
  A closed queue can indicate listener shutdown. Compare changes within
  one running network session. Queue acceptance precedes any network reply.

By default the daemon remembers verified candidates on clean shutdown.
Set `network.rememberKadBuddies` to `false` to clear the saved rows and
prevent new checkpoints. This live preference leaves current connections
and in-memory hints alone. It governs only the Buddy candidate table.
Disable serving with `sharing.kadBuddyMaxSlots` set to zero.

## Check Kad publication and Buddy service

Use the live settings `sharing.kadPublishMaxPacketsPerSecond` and
`sharing.kadBuddyMaxSlots` to constrain traffic on a shared or slow uplink.
Both settings take effect without restarting the daemon. The packet setting
accepts 2 to 128 and defaults to 128. The publisher starts at two packets
per second, then adapts within the configured ceiling. It budgets for
CPU, memory, upload headroom and available contacts, while reserving search
capacity. Setting two keeps the baseline publication rate. The Buddy limit
accepts zero to eight and defaults to eight. Zero also closes current served
relationships. Keep `sharing.kadPublishingEnabled` separate when deciding
whether to publish files at all.

The Buddy slot limit controls service to other clients. A firewalled
daemon can still seek its own Buddy. After a clean restart, previously
verified peers may get an earlier turn when current routing and policy
allow it. The daemon advertises a relay only after a fresh response
and a verified connection.

To probe idle Buddy connections, leave `sharing.kadBuddyTcpKeepalive` at
its default of `true`. Set it to `false` to skip tuning, including after a
restart. Changes apply when the daemon next acquires a Buddy or accepts a
client to serve. Existing Buddy sockets keep their settings.

Where the daemon can verify the socket settings, probes start after 120 idle
seconds. Unanswered probes repeat every 30 seconds, up to 15 times in total.
Unsupported platforms keep the previous socket policy. TCP acknowledgements
leave the 600-second Buddy ping interval and 1,500-second receive timeout
unchanged. Probes cannot guarantee that an idle connection stays open.

In diagnostic logs, look for the `kad_event` entry `buddy_socket` with
milestone `buddy_tcp_keepalive`. Check `role` (`acquired` or `served`),
`enabled` and `outcome`. Only `applied` reports verified values in
`effective` (`idleSeconds`, `intervalSeconds` and `probes`). The daemon skips
tuning for `off` or `unsupported`. A setup error yields `failed`, or
`restore_failed` if the daemon could not verify restoration of the prior policy.

Read `kadPublish.coverage` from `GET /api/v1/diagnostics`. Wait for
`indexComplete` before treating the due-file counts as complete. The four
distinct-file counters reset every five hours and when the Kad publisher
restarts. `windowSeconds` is the age of the current interval. A file can
appear in both the source and keyword counts. If `countsTruncated` is true,
the tracker reached its limit of 131,072 identities. Treat the counts as
lower bounds. Compare traffic counters only within one network runtime.

With info logging enabled, look for `Kad publication window completed`
under `emulebb_core::kad_publish_capacity` in the daemon’s JSON log.
The event gives the full interval duration in `window_seconds` and its
sequence number in `window_index`. A new publisher starts at one. After
a long pause, `skipped_windows` counts additional intervals that elapsed
before the publisher resumed. The event omits hashes, paths and peer addresses.

For each of `source` and `keyword`, read the attempted and acknowledged
file counts separately. For example, `source_refresh_attempted` counts
files with a previous source clock at their first admission in the interval.
Subtract it from `source_attempted` to count files without a prior clock.
Use `source_acknowledged` and `source_refresh_acknowledged` the same way.
For keywords, the first admitted term determines the file’s group even
when a different term succeeds later. A previous clock records an attempt
that may have timed out. The event’s `counts_truncated` flag has the same
meaning as the live flag.

A file counts as acknowledged here only when the publisher admits the work
and collects a valid reply in the same interval. To check discovery, search
for the hash and a significant word from another client.

Use `completedCount` for attempts that returned a result, even if no
contact acknowledged it. Track errors separately in `failedCount`. The three `PublishedTotal` fields count files in batches
acknowledged by at least one contact. They include repeat publications.
Each `AckedContactsTotal` counts contacts per batch. For a keyword, one
contact must acknowledge every part of that batch. Partial replies from
different contacts cannot combine to complete it. For example, if two
contacts each acknowledge all three packets of the same 150-file keyword
batch, `keywordPublishedTotal` increases by 150 and
`keywordAckedContactsTotal` by two.

When `capacityLimited` persists, check `limitingFactor` before changing a
setting. For `operator`, compare the configured ceiling with available
bandwidth. For `upload` or `pressure`, check active transfers and search wait
times. A `host` or `slots` limit reflects available resources. With `contacts`,
wait for more routes. With `destinationWindow`, the one-minute traffic
budget is binding. A higher upload limit cannot create more room in it.

The daemon logs sustained changes in publication capacity at info level
after two 30-second samples agree. Debug samples include overdue time,
destination deferrals and counts for the Buddy slots you provide. These
summaries omit file names, hashes, peer addresses and Buddy identifiers.

A withdrawal stops pending advertisements for the last eligible copy.
A remote index can retain an earlier advertisement until it expires.
Other files in the same keyword batch can still be advertised.

In network diagnostics, `buddyServing` describes service for other clients.
The daemon can acquire its own Buddy independently. Check `eligible` and
`available` before assuming an offer can be accepted. `capacity` covers
both pending and attached peers. The daemon budgets one slot per 32 KiB/s
of configured upload, with a fallback of four when the rate is unspecified.
The operator limit, connection budget and hard ceiling of eight can lower this target.
`limitingFactor` reports which rule sets it. After a reduction to a positive
limit, the active and pending counts can temporarily exceed the new target.
New offers wait for headroom. A limit of zero or loss of eligibility revokes
Buddy service immediately. A connection can stay open to finish an unrelated
upload or browse request.
Per-peer and aggregate relay limits continue to apply during the transition.

## Discovery URL Import Contract

Authenticated `server.met` and `nodes.dat` URL imports retain HTTP/HTTPS,
explicit LAN/loopback destinations, ordinary proxies and permitted cross-host
redirects. The bounded-fetch contract under
[#278](https://github.com/emulebb/emulebb-rust/issues/278) limits actual response
bodies to 4 MiB and 2 MiB respectively, with one 30-second elapsed budget and
at most three redirects. Every next URL must pass its scheme policy before
contact. Automatic trusted bootstrap uses the same owner with HTTPS-only hops
and a 10-second budget. The daemon reads raw responses without decompression.

Rejected fetches and malformed documents must leave prior imported state
intact. This is a resource/scheme contract, not an SSRF or DNS-rebinding shield.
The owning item records implementation and exact-source qualification status.

## Detect gaps in recent logs

Authenticated `GET /api/v1/logs` returns the newest records first in
`data.items`. The default limit is 200 and the maximum is 1,000. The
in-memory buffer holds up to 2,000 records. Keep messages and cursor
values out of monitoring labels.

Compare consecutive successful polls in order. A changed `X-Log-Instance`
means the daemon restarted. A changed `X-Log-Clears` on the same instance
means someone cleared the buffer. In either case, start a new baseline.

Otherwise subtract the previous `X-Log-Sequence` from the current one.
The difference counts new records even when their timestamps match.
If 12 arrived and the response contains 5, the page omitted 7. If the
difference exceeds `X-Log-Retained`, the buffer has already evicted that
excess. A larger limit can only recover records still in the buffer and
within the newest 1,000.

## Report Problems Safely

Use authenticated `GET /api/v1/diagnostics/support-report` without a request
body or query. The `data` object is a limited `emulebb.support-diagnostics/2`
report. Calendar fields use Unix seconds. Review the build details and
categorised recent events before choosing what to share. The daemon reads
only the active profile's regular logs. It omits free-form text, credentials,
settings, paths and peer or content identifiers.

Read `snapshot.segmentsRead`, `readIssues`, `malformedRecordsOmitted` and
`truncated` before interpreting a gap. The reader scans at most 256 directory
entries and selects up to two log tails totalling 256 KiB. It keeps at most
200 events. An empty report can mean there are no retained logs.

Both exports use the same capture slot. On `503 SERVICE_BUSY` with
`Retry-After`, wait for the suggested number of seconds before requesting a
new report. Never use the private capture as a fallback.

Include the exact application version/source, contract version, operation and
sanitized request/response when filing an ordinary issue. Diagnostic bundles
contain private credentials and operator state. Keep them private.
Use [private vulnerability reporting](https://github.com/emulebb/emulebb-rust/security/advisories/new)
for suspected security defects.

The current client API excludes the planned indexer and automation adapters. For source changes, follow the [contributor guide](../reference/GUIDE-CONTRIBUTING.md).
