---
id: RUST-REF-027
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/432
title: Unify native contract tokens and persisted state
status: OPEN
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
separate persistence budget code. The existing release and CI pins still
select the older bytes. Advance their pins through the normal delivery flow
after the updated Tooling commit is available remotely.

Exercise the registered staged daemon with the existing REST/OpenAPI harness under
[RUST-CI-059](RUST-CI-059.md). Include a bodyless operation with unexpected
body data, both size boundaries, and ordinary success and validation controls.
The Windows x64 regular staging and REST lane budget is approximately
45 minutes before any focused scenario changes. Exact daemon evidence is open.

### Ordinary Library paging candidate

At Rust `89866fb6`, the embedded Library view sends `countTotal=true` on
initial load, navigation, query changes and refresh after a write. The native
route defaults the flag to false. With the flag enabled, SQLite counts every
match before reading the keyset page in the same admitted read. The
[100,000-file campaign](RUST-CI-052.md) already exercises a separate exact
count. Its historic 10.031-second cold timeout includes admission, projection
work and page construction.

Keep ordinary page requests free of the total flag. Use a separate explicit
count request with `limit=1&countTotal=true` and the same committed membership
filters, without a cursor. Reuse the WebUI's coalescing and cancellation
helper. Keep last-good pages, age and retry within the same query scope, and
reconcile selection when the query or cursor changes.

Estimate three to five hours for the WebUI slice and focused checks. In the
separate Windows campaign, time first and deep pages while verified serving
and hashing continue. Keep the exact-count result and its 10-second limit
separate. PR inclusion still needs the Phase 2 scope decision.

- **Request limits.** Thirteen operations with `requestBody` omit an
  explicit 413 response. Preserve `PAYLOAD_TOO_LARGE` for transport body
  limits, including 1 MiB generally and 256 KiB on `/settings`. Keep
  persistence payload and oversized read-result errors distinguishable.
  Qualify the pinned contract on an authorized disposable daemon at the
  boundary and above it, with an unexpected body on a bodyless operation,
  normal requests and typed errors. Use the maintained #15 harness and
  #433 for exact-artifact CI proof.
- **Ordinary Library pages.** The current WebUI requests an exact count on
  every page. Native keyset paging already supports omitting that count.
  Separate the active-filter exact count from ordinary pages. Keep
  last-good evidence for the same query with age and retry, coalesce
  superseded reads, and reconcile actions when the selected scope changes.
  Measure first and late pages while verified serving progresses. Preserve
  the separate 100,000-file and 10-second cold-count check under
  [#351](RUST-CI-052.md).
- **Delayed Library save.** Rust `fc648818b7524fe9c960a719be82ba1ae60c82ed`
  binds acknowledgement to the submitted hash and draft revision. A held
  response preserved a newer draft on the same file and edits after a file
  switch. Tests checked focus, file-specific feedback, duplicate submission,
  retry and logout. The local WebUI gate passed 128 unit and 55 browser tests,
  type-checking and the production build. The evidence is
  `reports/audit-consolidation/library-save-webui-test.json` under the
  workspace output root.

The operator selects the PR scope at the delivery checkpoint. Combined
candidate and native runtime qualification remain open.
