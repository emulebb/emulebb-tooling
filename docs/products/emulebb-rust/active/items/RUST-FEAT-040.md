---
id: RUST-FEAT-040
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/29
title: Carry ED2K and Kad search metadata end to end
status: OPEN
priority: Minor
category: feature
labels: [rust, ed2k, kad, search, metadata, interoperability]
milestone: post-beta-follow-ups
created: 2026-10-03
source: Stock compatibility review against eMule 0.72a and current aMule 3.1
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/29. This local document is retained as the durable engineering spec and evidence record.

# RUST-FEAT-040 - Carry ED2K and Kad search metadata end to end

## Summary

Complete the remaining notes and rating projection, cross-origin merge rules,
and decoder-to-API evidence. Current aMule attaches available notes and ratings
to public search results.

## Current State

- Sharing/publishing paths extract and emit media metadata.
- The server decoder retains media fields, and the eD2K and Kad projections
  carry media, file type, and AICH evidence into search observations.
- Kad keyword replies carry no rating. The selected-result observations panel
  exposes individual Kad note ratings, comments, and provenance from the
  exact claim's retained evidence. Keyword summaries are a separate projection.
- Rust checks the original note filename and description against stock eMule's
  filters, then caps accepted descriptions at 128 UTF-16 code units. Official
  aMule `c5989ec4a` retains the incoming text and filters displayed comments
  (`Search.cpp:1738`, `KnownFile.cpp:246`).

## Why This Matters

Metadata is part of practical cross-client search behavior even when it does
not change packet compatibility. Dropping information makes Rust results less
useful than the same result viewed in stock clients and prevents consumers from
making informed choices without starting a download.

## Representative Sites

- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-rust\crates\emulebb-ed2k\src\ed2k_server\result_decoder.rs`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-rust\crates\emulebb-core\src\search_query.rs`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-rust\crates\emulebb-kad-dht\src\types.rs`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-rust\crates\emulebb-core\src\lib.rs`
- `EMULEBB_WORKSPACE_ROOT\repos\amule\src\kademlia\kademlia\Search.cpp`

## Intended Shape

- Define typed optional fields for media artist, album, title, length, bitrate,
  codec, file type, rating/note summary, and AICH candidate.
- Decode the standard server and version-gated Kad tags strictly, preserving raw
  unknown tags where useful without making them public API accidents.
- Carry origin/provenance so server, Kad responder, publisher, and notes sources
  can be reconciled without pretending conflicting observations are identical.
- Persist enough normalized metadata for result replay and indexing.
- Evolve the Rust-native OpenAPI/REST model to the clean canonical search-result
  shape with absence represented explicitly and no MFC API-shape constraint.

### Numeric search evidence

Support the full unsigned size tag and the separate 32-bit low and high
words carried by eD2K. Current official aMule `b78299be` reads both forms,
and eD2K Server `26829c7` emits the split form for the relevant client
capability. A high word outside the 32-bit range must leave the split size
unknown. Otherwise an invalid report can alias a different durable claim.

Preserve reported zero values in observations. Unsupported or
unrepresentable optional numeric fields remain absent while valid results
in the same page continue to the caller. Kad keyword availability has its
own bounded reported count. Complete-source counts remain absent on
keyword replies that carry total counts only.

Prove decoder output, persisted observation membership after reopen, and
the native summary and observation responses. Summary media selects
individual fields across reports. Use the observations resource for
original reported fields and their provenance.

## Scope Constraints

- Bound string/tag sizes and reject malformed numeric encodings safely.
- Do not trust a remote rating count as independent local observations.
- RUST-BUG-104 owns AICH consensus/trust; this item owns the end-to-end field
  transport and API surface.
- The beta API and schema may break. Update all owned consumers atomically and
  reject stale API fields or incompatible profiles rather than adding aliases,
  migrations, or fallback reads.

## Acceptance Criteria

- [ ] ED2K server results retain every supported standard media field through
      decoder, internal model, persistence, and API serialization.
- [ ] Kad results retain file type, rating/note metadata, and one provenance-
      bearing AICH candidate when valid for the peer version.
- [ ] Apply stock's case-insensitive substring filter to the original Kad
      note filename and description before persistence and rating aggregation.
      Use the stock default filters and a UTF-16-aware 128-unit description
      cap for accepted notes. Cover mixed case, supplementary Unicode, and a
      filtered note that also carries a rating.
- [ ] Conflicting observations retain provenance and use documented merge rules.
- [ ] Malformed/oversized tags are bounded without losing an otherwise valid
      result.
- [ ] OpenAPI, generated/handwritten clients, embedded WebUI, and the exact
      current persistence schema remain synchronized.
- [ ] A stock/current-aMule fixture produces materially equivalent visible
      metadata for the same server and Kad search results.

## Validation

- Golden packet fixtures covering all supported server/Kad tags, missing tags,
  conflicts, wrong types, malformed values, and size bounds.
- Storage and API round-trip tests against the exact current schema, plus a
  startup failure test for an incompatible prior schema.
- Local stock/current-aMule result comparison and WebUI/API witness.

## Notes

The external API should remain Rust-native. Compatibility here means preserving
standard network semantics, not copying the MFC presentation layer.

## Audit Release Placement

This remains parallel follow-up work and does not independently block Beta 3.
Its existing Client, Indexer, or Arr phase ownership remains unchanged;
non-gating Beta 3 placement does not bypass the separate whole-phase gates.

## Audit Reconciliation (2026-11-09)

The complete audit collection was reconciled against current source and
owning issues. The following are retained findings, corrected assumptions,
or required evidence for this owner; inspection does not replace runtime proof.

- `emulebb-rust-prompt_audit_findings_indexer.md` section passive-file-type (existing): Passive indexed rows currently hardcode unknown. Reuse canonical type classification and metadata merge rules, while keeping live search metadata ownership in #29 and autonomous Indexer work behind its phase gate.
- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section A2-search-metadata (existing): Standard media tags, type, note/rating and provenance-bearing AICH metadata already belong to RUST-FEAT-040. Verify which decoders/storage/API fields still drop data rather than create a second metadata project.

### Scoped Follow-up Acceptance

- [ ] Classify available standard metadata or filename-derived types with provenance.
- [ ] Type-filtered queries remain consistent across origins.
- [ ] Do not create a second result model.
- [ ] Bound malformed fields and define cross-origin merge rules.
- [ ] Update decoders, storage, REST and WebUI consistently.

## Retained Public Issue Context

The following pre-intake context is retained for provenance. The release
placement and scope stated in this item govern current execution.

Priority: Minor
Milestone: post-beta-compatibility

Carry standard media, type, note/rating, and provenance-bearing AICH metadata from ED2K server/Kad decoders through storage and the Rust-native API. Bound malformed data, define merge rules, and keep API consumers/migrations synchronized.

## Kad note admission and retained evidence

The [stock eMule filter](https://github.com/emulebb/emulebb/blob/c547b7cf2b6b59d971600111e425330ec8d2944d/srchybrid/kademlia/kademlia/Search.cpp#L979)
checks the original filename and description before accepting the note.
[Official aMule 0d215efa](https://github.com/amule-org/amule/blob/0d215efa647ebf1f945188ac05b1dfc6b6e8f06b/src/KnownFile.cpp#L246)
applies its optional comment filter when building the rating list. Rust uses
the stock default substrings for admission. Every matching original tag
rejects the entire note, including its rating. Accepted descriptions are
capped at 128 UTF-16 units on a Unicode scalar boundary and ratings are checked
in the range zero through five.

The note's reported size determines its claim. A nonzero requested size
screens conflicting reported sizes before publisher deduplication. Notes with
missing or zero reported size use the unresolved claim. The same claimed
publisher can independently contribute an unresolved and an exact-size
observation. The filename, publisher, responding endpoint, and rating are
recorded as remote evidence in the existing observation store.

The [native fixtures](https://github.com/emulebb/emulebb-rust/blob/a13778e210fa256200c2ed97fa0bc9b76613cf58/crates/emulebb-kad-dht/src/search.rs)
cover duplicate-publisher admission after a filtered or mismatched reply,
UTF-16 limits and malformed tags. The
[passive persistence fixture](https://github.com/emulebb/emulebb-rust/blob/a13778e210fa256200c2ed97fa0bc9b76613cf58/crates/emulebb-core/src/kad_passive_replay/tests.rs)
covers the exact and unresolved claims, repeated receipts, and isolation from
operator ratings and search membership. The
[local Kad swarm](https://github.com/emulebb/emulebb-rust/blob/a13778e210fa256200c2ed97fa0bc9b76613cf58/crates/emulebb-core/tests/kad_swarm.rs)
proves that the decoder receives filename, size, and reporter provenance over
UDP.

### Selected-result Kad notes

Native REST accepts `scope=notes` on the selected result's `/observations`
resource. The same observation ID and representation carry the reporter,
claimed publisher, comment, rating, and receipt count. Notes use the exact
hash-and-size claim, including a separate claim for an unknown size.
An explicit zero rating stays distinct from an unreported rating.

Notes report corpus receipts. The default membership scope keeps the search's
own occurrence accounting and cursor. The desktop WebUI opens notes on demand
in Result details. The read uses retained notes and keeps local Library
ratings and the search summary independent. SQLite schema 138 uses a partial
claim-and-observation index for these pages.

Rust `9f335dca` passed the Windows seek test over 100,000 keyword variants,
plus the passive-note isolation test. Fourteen focused WebUI tests and
TypeScript passed. The WebUI tests cover scoped pagination and a late
membership response during a switch to notes.

### Summary ratings and indexed order

Search summaries retain the highest reported result rating in the range
zero through five. The REST field is null when no result observation carries
a rating. Notes and operator ratings have their own evidence. An unreported
result rating retains the same name-selection rank as zero.

SQLite schema 139 indexes a generated rating key. Unreported ratings sort
first ascending and last descending, with the claim ID breaking ties.
The desktop results table renders a reported zero as `0/5`.

Rust `ca452d81` passed 50 Windows search-store checks, including late
indexed seeks over 100,000 ties. The Windows REST check covers null, zero,
and both sort directions. Fourteen focused WebUI tests and TypeScript passed.
The updated Build Tests fixture stages an unrated result. Its SQLite fixture
test passed, and the staged-daemon assertion is ready for candidate
qualification.

## Shared browse metadata

Coordinate the typed projection with RUST-FEAT-148 so flat and directory peer browse can carry available stock rating and verified media tags under the same metadata contract.
