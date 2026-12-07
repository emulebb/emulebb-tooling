---
id: RUST-FEAT-148
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/376
title: Serve and browse eD2K peer shared-file lists
status: IN_PROGRESS
priority: Major
category: feature
labels: [rust, beta3-blocker]
milestone: rust-v0.1.0-beta.3
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/376. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-148 - Serve and browse eD2K peer shared-file lists

Rust serves and browses peer shared-file lists over established eD2K sessions. It supports flat and directory views, with Everyone as the fresh-profile default, verified Friends, and Off. Qualification covered capability advertising, virtual directory names, and a 100,000-file Rust catalog. [Rust PR #394](https://github.com/emulebb/emulebb-rust/pull/394)

## Peer contract

- Serve on listener and established outbound sessions. Filter the live
  shareable catalog by negotiated encoding and large-file capabilities. Use
  virtual directory labels and resolve requests only against advertised labels.
  Include eligible verified partials in the flat view, and use the stock
  `!Incomplete Files` label for the partial-directory view.
- Everyone is the approved Rust fresh-profile default. Friends requires an
  enrolled key and its matching verified session proof. A manually added hash
  requires trusted enrollment before it can authorize a browse. First contact
  alone cannot authenticate an existing friend. Off sets the no-view bit.
  The operator can supply the SHA-256 fingerprint of the trusted peer's DER
  key when creating or updating the friend. Removing the friend revokes it.
- Match stock access denials. A prohibited flat request returns an empty list.
  Prohibited directory requests receive the shared-list denial. An authorized
  request for an unknown directory echoes the label and returns zero entries.
- Serve the complete list when the flat result fits the peer frame. For an
  oversized flat result, explicitly signal denial and retain the directory
  alternative. Stock browse has no continuation packet. Directory groups must
  fit the common 2,000,000-byte payload limit at supported library scale.
- Reuse the existing download-source browse action. Prefer directory browsing
  when the peer supports it and accept a flat list from a legacy peer. Allow
  one browse per connection, correlate directory replies to requests, and
  expose bounded status and paged results separately from global search.

## Qualification

The Peers WebUI exposes Known Clients and Friends and reuses the same browse
panel as Downloads. It reads the latest successful saved list with the
Indexer disabled. Refresh failures keep the last successful list available.

Network settings `peerBrowsing.autoBrowseEnabled` and
`peerBrowsing.autoBrowseIntervalDays` default to off and seven days. The
interval accepts whole days from 1 through 30. A future capable connection is
eligible after the same interval following any dispatched outcome. The daemon
uses established sessions with a two-request concurrency limit and a rolling
six-starts-per-minute budget. Manual requests bypass the cooldown and use the
existing network admission.

The Client roster keeps up to 10,000 non-friends observed over 30 days.
Friends remain visible independently of recent contact. SQLite keeps one
successful browse snapshot per retained peer within a 256 MiB logical budget.
Files remain remote claims until normal download verification.

Prove both directions against each oracle. Cover empty, denied, unsupported,
timeout and disconnected responses, Friends enrollment and revocation,
Unicode names, and legacy large-file capability. A 10,000-file catalog per
reference client is sufficient for interoperability. Qualify Rust catalog
capacity separately at 100,000 files.
Verify that no real filesystem paths leave the daemon and normal transfers
remain responsive during browse activity.

Verify the implementation against stock eMule `ac3d52e` and amule-org aMule `c5989ec4a`. Use stock eMule for supported wire behavior where the peers differ.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic fixtures and
[RUST-CI-006](RUST-CI-006.md) to retain same-revision interoperability
evidence when the feature is in the release scope.

The exact PR head `6ba4662f` qualified all four native requester and publisher
directions at 9,964 rows against stock eMule and the official frozen aMule
3.0.1 build. File bytes progressed on the shared connection during browsing
and the completed transfers matched their expected hashes. The Rust 100,000-row
TCP test and stock publisher run are separate capacity evidence.
[Retained interoperability results](https://github.com/emulebb/emulebb-rust/issues/376)

## Follow-up Acceptance

Rust `e12291bb` adds browse-on-demand for remembered directly reachable
IPv4 sources. The registered Windows browse suite passed 39 tests, including
exact canary data, duplicate requests, a banned peer, and refused and silent
connections. The WebUI tests cover the action for a stopped download.
Build Tests `b60e7fd9` adds the native fixture and Builder `55e972b` exposes
`test rust-native-peer-browse --disconnected`. The fixture checks that the
canary matches the expected name, hash, and size and that the associated
download keeps its stopped intent and unchanged progress.

The registered `test rust-native-peer-browse --disconnected` campaign passed
both native publisher scenarios on Rust `df70f146`, Build Tests `02cb01ad`,
and Builder `55e972b`. It used the stock Community 0.72a baseline
`c547b7cf`, official aMule `a9d94c9c`, and the published eD2K server fork
`fee7ccc8` containing official upstream `26829c75`.
[Server update](https://github.com/emulebb/ed2k-server/pull/22)

Both sessions began with the source disconnected. Rust returned the expected
name, 138,412,032-byte size, and eD2K hash while the same job stayed stopped
with unchanged progress. Start then returned HTTP 207 with an accepted item
for that job, and both deliveries passed payload verification against the
fixture. The retained matrix result is
`reports/multi-client-p2p-matrix/20261201T153957Z-emulebb-main-release-1512/multi-client-p2p-matrix-result.json`.

The Client WebUI campaign passed both disconnected publisher scenarios on
Rust `4b1d3c9a`, with the same stock and upstream publisher revisions. The
packaged WebUI displayed the exact fixture from SQLite via Known Clients.
Each browse left its job stopped and both downloads verified all 138,412,032
bytes after Start. The matrix report is
`reports/multi-client-p2p-matrix/peer-browser-client-4b1d3c9a/multi-client-p2p-matrix-result.json`.

The registered `test rust-native-peer-browse --automatic` campaign passed on
Rust `aa837742`, Build Tests `f0595611`, and Builder `29faa4b`. Stock eMule and
official aMule each started a normal transfer and triggered a successful
automatic browse as a non-friend. The expected file appeared in SQLite before
any manual browse request. Both 32 MiB downloads passed payload verification.
The matrix report is
`reports/multi-client-p2p-matrix/peer-browser-automatic-aa837742/multi-client-p2p-matrix-result.json`.

The Windows retest at Rust `ec6618935d560419f15f73eb9b91cc970d922c6d`
passed both automatic and disconnected browse scenarios for each publisher.
It used stock eMule `c547b7cf`, current official aMule `0d215efa`, and
published server fork `fee7ccc8` containing upstream `26829c75`.
Automatic browsing found the canary during the transfer and both
33,554,432-byte deliveries passed verification. With a remembered
disconnected source, the canary appeared before either transfer was
started, and both 138,412,032-byte deliveries passed verification.

- `reports/multi-client-p2p-matrix/peer-browser-automatic-ec661893/multi-client-p2p-matrix-result.json`
- `reports/multi-client-p2p-matrix/peer-browser-disconnected-ec661893/multi-client-p2p-matrix-result.json`

- [x] Allow a user to browse a known reachable source whose eD2K session is
      closed. Stock eMule and upstream aMule initiate a connection on demand.
      Reuse normal peer admission and the existing session when present.
      Verify an exact canary filename, size and eD2K hash from both stock
      publishers. Exercise duplicate requests, banned peers and unreachable
      peers within the existing bounds.
      [Rust entry point](https://github.com/emulebb/emulebb-rust/blob/df70f14679cc587b24b86eb0bec662ef216e20c6/crates/emulebb-core/src/transfer_control_api.rs#L9) · [Stock eMule](https://github.com/irwir/eMule/blob/ac3d52e/srchybrid/BaseClient.cpp#L1785) · [aMule](https://github.com/amule-org/amule/blob/c5989ec4a/src/BaseClient.cpp#L3557)
- [ ] Compare one outstanding directory request with a small bounded window
      using both native publishers and an active transfer. The aMule baseline
      spent about 116 seconds on the wire across 30 requests, with a
      3.915-second median per reply. Compare exact rows, browse time, transfer
      throughput and pending memory. Keep the catalog and frame bounds, match
      replies to outstanding raw labels, and cover duplicate, unmatched and
      late replies. Adopt a window only after repeatable improvement.


## Browse capability consistency

Apply the same visibility capability to ordinary, buddy, and firewall-helper HELLO exchanges. Verify Off on each path and keep the serving authorization independent. For flat and directory replies, project available ratings and verified media through the typed metadata shared with RUST-FEAT-040. Compare with a stock reply for a rated synthetic audio file.

## Legacy directory negotiation

Test Hybrid peers and legacy eMule peers whose supported INFO version enables
directory browsing. Exercise the directory request, raw label handling, and
stock denial response in both directions.

Retain the four 9,964-row native receipts from `6ba4662f`. Repeat the four
roles on the [current qualification head](RUST-CI-006.md) after the legacy
directory negotiation change. Compare the exact rows, directory fallback
and verified file transfer on the same connection. Assess bounded
pipelining separately.

## Current checkpoint

The managed Phase 2 source incorporates bidirectional browse, bounded
pagination tests and the retained legacy directory negotiation. The
maintained harness includes stock and official aMule reverse observers.
Register the connected four-role case and repeat it on the selected native
artifacts under [PX-04 and #31](RUST-CI-006.md). Preserve distinct receipts for
the disconnected and automatic paths and the Rust capacity test.

## Saved browse snapshots

Rust `d050d67a` prepares saved lists from borrowed result chunks outside
the registry and SQLite locks. The existing save budget includes normalized
UTF-8. A completed browse that exceeds it records completion and preserves
the previous successful saved list and timestamp. Generation ordering and
cache eviction stay within the existing database transaction.

Windows Builder passed five Metadata browse checks, one Unicode
normalization check, and two eD2K persistence checks. The four-role native
PX-04 run remains open on selected artifacts.
