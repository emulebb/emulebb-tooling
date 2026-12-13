---
id: RUST-REF-021
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/254
title: Reduce delivery verification reads without weakening publication authority
status: IN_PROGRESS
priority: Major
category: refactor
labels: [rust, delivery, io, integrity, performance]
milestone: post-beta-follow-ups
created: 2026-11-07
source: Operator-approved AICH and physical-drive I/O review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/254. This local document owns the durable engineering specification and evidence.

# RUST-REF-021 - Reduce delivery verification reads without weakening publication authority

## Summary

Measure and reduce avoidable complete-payload reads between verified download
completion and durable delivery. Preserve the final completion barrier,
independent destination ownership, no-clobber publication, native identity,
mutation detection, and recovery/deletion safety. This is a performance item,
not permission to remove integrity checks merely because adjacent passes
usually see cached bytes.

## Revalidated Findings and Read Accounting

On branch `fix/stock-hash-share-tree` at `58595576`, a normal bitmap download
reads a completed part back for MD4 verification. The final completion barrier
then rereads the complete payload, computing MD4 and AICH in one pass.
`deliver_payload_file` creates a durable attempt, copies the source into an
independent staging file, hashes the staged file through
`open_verified_staging_file`, atomically installs it, and calls
`capture_published_fingerprint`. That last function hashes the same retained
file handle again and verifies its final native-path identity.

For that simple non-retry path the code therefore exposes approximately five
payload-equivalent logical read passes across the download lifecycle: summed
part verification, final combined verification, source copy, staged MD4, and
published MD4. This is a source-path accounting example, not a measured fivefold
physical read claim. Cache hits, sparse extents, short files, alternate receive
paths, retries, and filesystem behavior change actual physical I/O. The copy
also writes a complete destination and performs required durability operations.

RUST-BUG-158's latest recovery changes remove a separate AICH payload pass and
reuse delivered-file fingerprints on later library reload. Preserve both
improvements. The delivery source/staging/publication structure also exists on
main `e3372aba`; revalidate current main and platform semantics before changes.

### Delivery I/O counters

Local DEBUG events now report successful copy bytes and elapsed time for
source-to-stage and direct-copy work. Verification events separate the
staging, published target, direct target, and existing artifact phases.
They report completed MD4 passes and bytes, the priming read, elapsed time,
and the outcome. The counts cover completed logical reads. Physical
reads, partial failed copies, and filesystem sync latency need the host
measurement campaign.

Rust `f66c4f1f` passed 18 focused Windows checks covering normal and direct
delivery, disk-full retry, and the verification pass count with and without
timestamp drift. The integrity checks and retained-handle verification
remain part of the measured path.

Build Tests `d938537e` adds those counters to the existing coupled
shared-library and transfer report. It aggregates complete records from
the receiver's observation window and retains the phase, outcome, and
numeric totals. It excludes arbitrary log fields from the report.
The 186 focused Python checks passed. The coupled runtime measurement
and physical disk baseline remain open.

## Representative Sites

- `crates/emulebb-ed2k/src/ed2k_transfer/requested_block.rs`: normal completed
  part readback and verification.
- `completion_rehash.rs`: mandatory whole-file completion barrier.
- `deliver.rs`: `materialize_completed_payload`, `deliver_payload_file`,
  `stage_delivery_payload`, `open_verified_staging_file`,
  `capture_published_fingerprint`, and restart artifact classification.
- `fs_durability.rs`: no-replace moves and file/directory sync ownership.
- `tests/deliver_runtime.rs` and `tests/completion_rehash.rs`: race, mutation,
  replacement, collision, restart, and ownership regressions.

## Intended Shape

First label/count each logical read/write phase and measure physical I/O per
source/destination storage domain under RUST-REF-008's existing harness. Include
same-disk and cross-disk delivery, cold/warm cache, and a file larger than the
controlled test cache when feasible. Record checksum CPU, queue wait, fsync,
copy throughput, and verification bytes independently. Do not tune the digest
buffer or replace the file API before identifying the actual dominant cost.

Evaluate combining digest calculation with bytes already read for copy and
carrying an opened, verified staging object's identity through publication.
Hashing the source copy stream proves source bytes, not independently that
destination bytes were durably stored correctly. Document which checks still
require a destination read and which repeated read can be replaced by a proven
retained-handle/native-generation invariant. On platforms without sufficient
write exclusion or trustworthy change evidence, retain the necessary read.

An atomic rename preserves object identity but does not by itself prove no
concurrent writer changed the object. Preserve handle-based verification,
before/after metadata checks, final path-to-handle binding, and platform-specific
mutation protection. A failed identity or digest check cannot be treated as a
successful installation or grant deletion ownership of a foreign object.

Keep source/destination resource admission in RUST-REF-009. Preserve sequential
bursts on a shared HDD and independent-disk concurrency, with deadlock-free
multi-resource copies and foreground service. Keep required FULL metadata
commits and file/directory syncs; RUST-REF-016 owns their execution boundary.
RUST-REF-019 owns digest offloading. Cache retention and async offloading do not
alone establish fewer physical reads.

Do not silently replace the independent destination copy with a hard link to a
mutable piece store, or delete source bytes before crash-safe ownership and
retirement are committed. A move/reflink strategy requires its own demonstrated
identity, independence, crash, and cross-filesystem contract within this item;
it is not a shortcut around existing safety tests.

## Acceptance Criteria

- [ ] Phase counters and a current-head bounded baseline account for source,
      staging, published, part, and finalizer reads separately from physical I/O.
- [ ] The normal delivery path demonstrably reduces redundant logical read or
      checksum work on supported platform paths, with measured physical-I/O
      disposition and explicit retained checks where no safe reduction exists.
- [ ] MD4 remains mandatory; trusted AICH enforcement from RUST-BUG-165 is not
      weakened or replaced by metadata-only acceptance of changed bytes.
- [ ] Retained-handle, same-size overwrite, replacement, rename/unlink, and
      concurrent-write tests reject changed/foreign objects before publication
      or ownership is committed.
- [ ] Crash injection at prepared, copied, staged, installed, published, and
      retired boundaries remains idempotent with no data loss or foreign deletion.
- [ ] Existing-destination collisions and same-/cross-volume delivery preserve
      no-clobber semantics, independent output ownership, and native paths.
- [ ] Later unchanged library reload/import still reuses the delivered hashsets
      and fingerprint without payload hashing.
- [ ] Resource/latency evidence covers shared and independent disks with bounded
      buffers and no CPU work on cooperative network/API threads.

## Validation and Dependencies

Exercise an unmounted destination whose pathname still exists on the backing
filesystem. The current recovery path can sync that visible parent and
release a reservation when the output is missing. Retain the reservation and
verified source if the admitted destination is unavailable. Verify that an
exact remount resumes delivery once, and a different filesystem or replacement
directory at the same pathname requires explicit re-admission. Use native
volume and directory identity where available and keep legacy attempts safe
when they lack that evidence.

Extend existing delivery and completion tests rather than introducing a second
materialization implementation. Use injected copy/read counters and deterministic
mutation barriers, then capability-gated native Windows/Unix filesystem tests.
Extend the persisted shared-library I/O harness with bounded synthetic delivery
cohorts; no unbounded real-media run is authorized. RUST-BUG-159 owns filename
allocation and RUST-REF-022 owns partial recheck selection. Keep those scopes
separate while preserving the same publication and verification authorities.

## Audit Release Placement

This remains parallel follow-up work and does not independently block Beta 3.
Its existing Client, Indexer, or Arr phase ownership remains unchanged;
non-gating Beta 3 placement does not bypass the separate whole-phase gates.

## Audit Reconciliation (2026-11-09)

The complete audit collection was reconciled against current source and
owning issues. The following are retained findings, corrected assumptions,
or required evidence for this owner; inspection does not replace runtime proof.

- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section A17-integrity-proof (existing): Corrupt-part nonadvertisement and nonserving proofs must compose with existing trusted MD4/AICH verification and upload invalidation. Do not assume the aMule Verify-Local-Data feature is entirely absent.

### Scoped Follow-up Acceptance

- [ ] Prove corrupt ranges are not advertised or served.
- [ ] Retain durable verification state and trusted digest agreement.
- [ ] Avoid redundant payload rereads when proof can reuse an authorized pass.

## Retained Public Issue Context

The following pre-intake context is retained for provenance. The release
placement and scope stated in this item govern current execution.

**Reviewable branch spec:** https://github.com/emulebb/emulebb-tooling/blob/fix/stock-hash-share-tree/docs/products/emulebb-rust/active/items/RUST-REF-021.md

## Direct-copy destination ownership

Rust `1832be59` records the destination directory's native identity in
fresh-profile schema 143. Exclusive creation and absence checks use a
retained directory handle. The worker binds the output's own identity
before its first write, so a displaced partial stays excluded from the
serving catalog.

Recovery and removed-job output cleanup require proof of the original
directory before an absent name can settle a reservation. A replacement
directory keeps the reservation pending. Restoring the original
directory permits normal recovery. Final MD4 verification still gates
publication.

Windows Builder passed six reservation, two cleanup, 60 eD2K delivery,
and one Core sharing check. The fixtures replace and restore the
destination directory and verify that the catalog excludes a displaced
partial by file identity. Linux and Android runtime qualification remain
open.
