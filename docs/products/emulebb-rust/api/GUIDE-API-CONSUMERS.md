---
description: Authenticate to the eMuleBB Rust REST API and integrate using its OpenAPI contract and event stream.
---

# Use The REST API

The Rust daemon and its embedded browser console share the native `/api/v1`
contract. Start the daemon through [first launch](../reference/GUIDE-GETTING-STARTED.md)
and obtain its private API key. The canonical
[OpenAPI document](REST-API-OPENAPI.yaml) and [contract notes](README.md) define
exact routes, fields and errors; the MFC contract is separate.

## Make A First Request

In Bash, prompt privately for the key instead of placing it in shell history:

```bash
read -r -s -p "API key: " API_KEY
printf '\n'
curl --fail-with-body --include \
  -H "X-API-Key: $API_KEY" \
  http://127.0.0.1:4711/api/v1/capabilities
```

In PowerShell:

```powershell
$secret = Read-Host 'API key' -AsSecureString
$headers = @{ 'X-API-Key' = [System.Net.NetworkCredential]::new('', $secret).Password }
$response = Invoke-WebRequest -UseBasicParsing -Headers $headers -Uri 'http://127.0.0.1:4711/api/v1/capabilities'
$response.Headers['X-Contract-Version']
($response.Content | ConvertFrom-Json).data
```

These are client-side variables, not daemon configuration. They do not alter
workspace environment variables. Clear them when finished (`unset API_KEY` in
Bash; `Remove-Variable secret,headers,response` in PowerShell). The header value
necessarily exists in client memory; do not log it or include it in screenshots.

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
have their documented shapes; do not assume every successful request is a JSON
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
conflict; do not blindly replay mutating requests.

`GET /healthz` is a separate, unauthenticated readiness probe outside `/api/v1`:
empty 204 while running, 503 while shutting down. It is not API discovery and
does not expose private application state.

## Explore Without Guessing DTOs

Start with authenticated GETs to `/api/v1/app`, `/status`, `/network` and
`/downloads` under the same API prefix. After network connection, a search can use:

```bash
curl --fail-with-body \
  -H "X-API-Key: $API_KEY" -H 'Content-Type: application/json' \
  --data '{"query":"Sample File","method":"automatic"}' \
  http://127.0.0.1:4711/api/v1/searches
```

Creation returns HTTP 201, session metadata and its `Location`. Live sessions
start empty; configured searches can queue while their backend connects.
`automatic` selects the backend from current network state. Read session metadata
with `GET /searches/{searchId}` and cursor-paged summaries with
`GET /searches/{searchId}/results`. Results default to sources descending; all
twelve documented sorts support both directions with claim ID as tie-breaker.
Unknown sizes and ratings sort first ascending and last descending. The
summary rating is the highest reported value, or null when unreported.
Use the returned opaque cursor with the same session/sort/direction. Pages are
limited to 1..200 rows and a byte budget, so `hasMore` controls continuation.
If the API returns HTTP 409 with `CURSOR_EXPIRED`, request the first page of
that session with the same sort and direction and omit `cursor`.

To link a new session, send optional `parentSearchId` with the ordinary
`POST /searches` body and your chosen criteria. It is an exact decimal ID string;
null or omission creates an unlinked session. The parent supplies provenance.
The new session starts empty and collects its own network results. An absent
parent returns HTTP 404 without creating a session. Deleting a parent clears
its children's link while preserving the children, criteria and results.

Stop collection with `POST /searches/{searchId}/stop` and no body. HTTP 204
confirms that collection is frozen and execution cancellation is requested.
The session and collected results remain browsable; repeated stops are
idempotent, existing terminal sessions stay unchanged, and an unknown ID returns
HTTP 404. Stopped sessions expose status
`stopped`, null `completedAt` and null active progress.

Select a summary with `GET /searches/{searchId}/results/{resultId}`. Raw provenance
has its own `/observations` cursor page, preserving unknown values as null and
session-local occurrence counts. Set `scope=notes` to read retained Kad notes
and ratings for that exact claim. Note counts describe corpus receipts, and a
reported zero rating is distinct from an unreported rating. Start from the first
page when changing scope. Metadata timestamps are Unix seconds. Traversal
is weakly consistent while a live session changes; retained terminal membership
and summaries are frozen. No client-side full-history sort or per-client snapshot
is needed. Select the result’s permanent `id`, then download that exact hash/size claim
through `POST /searches/{searchId}/results/{resultId}/download`. A null
`sizeBytes` admits a download waiting for metadata. Admission returns
`DOWNLOAD_CONFLICT` if the selected size or advertised AICH root conflicts
with accepted content or an active job. The advertised root is a consistency
check and does not establish a new job's AICH root. Search results retain
known zero-byte observations. A known size must be positive and within the
supported eD2K bounds to create a download.
For direct admission, use `POST /downloads` with the documented
`DownloadCreateRequest` source. Both creation routes return a `DownloadSummary`.
A new job returns HTTP 201 with its resource URI in `Location`. An existing
active job returns HTTP 200. Read `GET /downloads/{id}` for verification,
delivery and failure details. Open a delivered file using the exact Unicode
spelling in `delivery.path`, including any recorded Windows verbatim prefix.
Use `delivery.displayPath` in the interface. It may omit that prefix or
escape native code units that cannot be represented as Unicode. In the latter
case `delivery.path` is null. Both fields are null before path selection.

A Search result can contain both `local.downloadId` and
`local.lastCompletedAt` while a verified file has reached its destination
and the job is still finalizing. Follow the download ID for the current
job state. The delivery timestamp remains after the job finalizes.

An eD2K file link can carry IPv4 and hostname sources. The daemon saves the
hostname hints when it creates the job. It resolves them when the job is
eligible for source acquisition and exposes accepted IPv4 results through the
same source endpoint as numeric hints.

A download-control batch can report `PERSISTENCE_COMMITTED` for an item after
its change is saved. When the item's `error.details.committed` is true, read
`GET /downloads/{id}` before issuing another control. A completed removal
returns HTTP 404 when the client reads that ID.

Read source rows from `GET /downloads/{id}/sources` and use the row's decimal-string
`id` as `{sourceId}` for that download. Browse a connected peer with
`POST /downloads/{id}/sources/{sourceId}/operations/browse`. Poll with `GET`
and `/{browseId}` appended until collection finishes. Use `offset` and `limit`
to page the retained files. See the
[peer browse contract](README.md#browse-peer-shared-files) for status and friend
enrollment.

When using `GET /library/files/{hash}/locations` to find a local copy, a
present row with a string `path` has a last-verified native filename. A null
`path` can still be present. Use its `displayPath` for display and skip it in
operations that need to open an exact filename.

Root management uses the bounded `/library/roots` collection and immutable
`/library/roots/{id}` resources. Creation rejects duplicate and overlapping
paths; deletion preserves payload files. Patch `watchEnabled` to opt in to
native monitoring; it defaults off, including managed roots. Managed roots
cannot be deleted. Use `/library/scan` for explicit scans and cached progress,
and `/library/ignores` for ignore rules. A changed rule schedules a scan after
it is saved. If an error returns `PERSISTENCE_COMMITTED` with
`error.details.committed` set to `true`, the edit was saved. Read the current
rules or scan status before retrying.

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

## Discovery URL Import Contract

Authenticated `server.met` and `nodes.dat` URL imports retain HTTP/HTTPS,
explicit LAN/loopback destinations, ordinary proxies and permitted cross-host
redirects. The bounded-fetch contract under
[#278](https://github.com/emulebb/emulebb-rust/issues/278) limits actual response
bodies to 4 MiB and 2 MiB respectively, with one 30-second elapsed budget and
at most three redirects. Every next URL must pass its scheme policy before
contact. Automatic trusted bootstrap uses the same owner with HTTPS-only hops
and a 10-second budget. Responses remain raw; no decompression is introduced.

Rejected fetches and malformed documents must leave prior imported state
intact. This is a resource/scheme contract, not an SSRF or DNS-rebinding shield.
The owning item records implementation and exact-source qualification status.

## Report Problems Safely

Include the exact application version/source, contract version, operation and
sanitized request/response when filing an ordinary issue. Diagnostic bundles
contain private credentials and operator state; do not upload them unreviewed.
Use [private vulnerability reporting](https://github.com/emulebb/emulebb-rust/security/advisories/new)
for suspected security defects.

Future Indexer, Torznab and qBittorrent-compatible adapter plans are separate
gated work. They do not add undocumented routes to this current native client
API. For source changes, follow the [contributor guide](../reference/GUIDE-CONTRIBUTING.md).
