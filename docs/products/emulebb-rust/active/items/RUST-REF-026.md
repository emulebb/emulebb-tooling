---
id: RUST-REF-026
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/430
title: Consolidate accepted content identity and download lifecycle storage
status: IN_PROGRESS
priority: Major
category: refactor
labels: [rust]
milestone: rust-v0.1.0-beta.3
created: 2026-12-01
source: Whole-schema review
---

# RUST-REF-026 - Consolidate accepted content identity and download lifecycle storage

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/430. This document owns the engineering specification.

- Store the accepted eD2K hash, size, AICH root and root provenance in
  `known_files`. Leave network claims and provisional job size with their
  respective owners. The eD2K hash is immutable, as are accepted size and AICH
  root once present. Use typed AICH provenance at the metadata boundary and
  restrict network consensus to the job.
- Attach durable whole-payload verification to `known_file_id`. Keep scoped
  AICH proof for download verification and local serving and recovery. Both
  verification tables require an accepted size and a canonical root for AICH
  proof. Use the supported eD2K download size range for job sizes and receipts.
  Keep the durable receipt for each delivered or cancelled job, with the original
  job ID, even after the execution row is deleted.
- Distinguish whole-payload verification, verified delivery, and job
  finalization. Search uses the delivery receipt, duplicate admission uses
  verified content, and native download `completedAt` uses job finalization.
- Store peer credits by the mandatory eD2K user hash with byte counters,
  timestamps and the first verified secure-ident key.
- Validate with fresh profiles. Keep native REST, OpenAPI, and settings
  representations stable. Verify metadata identity and lifecycle behavior,
  eD2K transfer and peer credits, and native REST contract conformance.

## Branch qualification

The selected branch stores accepted identities and verification evidence by
known file, retains job receipts after runtime cleanup, and requires a user
hash for peer credit. The Windows workspace suite at Rust `02d77e93`
passed 382 metadata and 1,637 eD2K tests. The registered REST campaign
`20261201T090925Z` passed against the same Rust source with a fresh profile.
The native Linux amd64 musl run at Rust
`46ba64a7f482c7371b99d29d29a40e74a38b0af7` passed 393 metadata and 1,644
eD2K unit tests. The non-root package lifecycle passed in the same run
(`reports/local-linux-ci/1c4e02688d6944579735e1bf6fdaa533/results.json`).
The Windows fresh-profile REST campaign `20261202T010518Z` passed against
that same Rust source. Integration remains open.


## Absent eD2K peer identity

Probe legacy upload and download credit attribution for the all-zero HELLO user hash. Compare current stock behavior and Ember's eD2K credit guard. Prevent unrelated anonymous peers from sharing a credit identity while preserving payload accounting and normal credit. Cover both directions and durable state.

## Credit units and pinned identity

Compare clear and compressed upload and download accounting against stock
eMule. Specify the durable credit byte units separately from verified file
progress and the payload-limit counters. Keep key verification under
[RUST-BUG-209](RUST-BUG-209.md).

Rust `2c528a8e` credits all file-data bytes in an accepted overlapping
clear reply and stores only the new tail. The identified-peer Windows
fixture verifies 8,192 useful bytes and 10,240 credited bytes in SQLite
after flush. The adjacent clear, split-compressed and upload checks passed.
[Stock download accounting](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/DownloadClient.cpp#L983)

## Retained download temp paths

Rust `0215c9b4` lists the fixed temp path of each download that still owns
internal storage, including stopped jobs and jobs awaiting retirement.
Fresh-profile schema 142 adds a partial index for distinct retained
paths. Diagnostics uses a bounded SQLite snapshot and keeps the existing
`temp` role. A category edit changes future allocation while existing
files stay on their assigned paths through retirement.

Windows Builder passed the indexed ownership check and two REST storage
checks. The route fixture changes the category temp directory, observes
the old path for a stopped job, and observes its removal after retirement.
The unavailable-directory fixture retains the location with null sizes.

## Durable download events

Rust `1343fb9b` emits `download.changed` after the first terminal
finalization commit. The retained worker owns the event even if its caller
disconnects. Later removals are ordered after the completion event.
Retirement retries retain the job's original completion timestamp.

Rust `6a5b4eb6` also emits the existing event when native preparation
learns a job size or commits a storage fault. Subscribers receive the same
job ID and can read the current detail. The event contract keeps its
bounded stream and reset behavior.

Windows fixtures cover generation fencing, the interrupted completion
receipt, the completed detail and subsequent removal, first size
discovery, storage failure, cancelled preparation, stale callbacks, and
repeated requests. The staged REST and cross-platform campaign remains open.

### Shared change history and latest job

Rust `a23e3f34` retains up to 1,024 download identity events under the existing
publisher lock, including periods with no SSE subscribers. A polling consumer
gets changes after its known revision or receives a baseline for a fresh
projection. The Windows Builder passed seven history and stream-owner tests,
one committed control test, and three authenticated REST tests. The committed
control fixture verifies that streaming and polling see the same event even
when a later catalogue publication fails.

Rust `1c998069` reads the current job for a content hash in one SQLite statement.
The query plan uses the unique hash index and the job primary key. The Windows
Builder passed 30 job-store tests, including head ownership, pending removal,
and admission of a new attempt.

Rust `fb2e9c2f` resolves a poll delta through live rows or durable outcomes,
then reads the exact current job for each affected eD2K hash in one bounded
snapshot. Windows passed 31 job-store tests and one Core control fixture.
The job-store fixture covers duplicate IDs, lookup after physical retirement,
a newer attempt for the same hash, removal of the newer attempt, and a missing
identity. The Core fixture observes the current head after a start and a
removal after committed cleanup. SQLite's query plan uses primary-key seeks
for jobs, outcomes, and content IDs, and the unique index for content hashes.

Rust `d4d43d70` provides the initial paged read for a polling consumer.
The bounded bootstrap captures the event baseline before the highest current
job ID, then pages the index with an exclusive lower and inclusive upper bound.
Each page contains at most 200 current content heads. SQLite used the existing
latest-job index for both the ceiling and the range lookup. Windows passed
31 metadata tests and a Core fixture that removes two rows between pages,
adds a new attempt beyond the ceiling, and reconciles both hashes on the next
poll.

### Progress publication during active downloads

Rust `bf5e638f` publishes identity changes at committed progress checkpoints
and payload-verification verdicts. The retained worker finishes publication
after caller cancellation. The content guard orders a checkpoint notification
before a Stop or Remove for the same content. Clients can read checkpointed
progress during an active download through the existing event publisher.

Windows passed four checkpoint and three verdict-publication checks. The
checkpoint fixture verified the content guard at notification time after
cancelling the caller. The Core loopback fixture observed a progress event
while output delivery was held. Packaged and cross-platform qualification
remain open.

Rust `bb48be4c` orders scheduler refreshes with durable controls.
The scheduler refresh verifies the captured active generation under the same
content lock used by Stop and Remove. It holds that lock through the Core
cache update and change event. The projection reads the current category
under the category fence and reuses the resident execution metadata.
The focused Windows Core fixture verified a refresh while active, then
Stop and Remove, with no additional event from the old execution after
either control.

Rust `ccd4612e` orders storage wait publication with durable controls.
Temporary storage waits and renewed reservations publish only while the exact
durable generation is still started. The disk probe runs before the content
lock. The completed scheduler path drops the old execution before notifying
clients so they can read the waiting state. The focused Windows fixtures
cover probe refusal, a matching successor after execution release, and stale
successors after both Stop and Remove.
Seven disk-guard checks and the scheduler refresh fixture passed on Windows.

### Category deletion and subscribers

Rust `d9ea8e64` emits one bulk-change reset when a committed category
deletion clears assignments on visible downloads. The category writer
publishes persisted and runtime state before the reset, including when
the caller cancels after queue admission. The existing stream epoch
continues and the reset consumes one event ID.

Focused Windows checks cover the SQLite transaction, runtime category
cache, event sequence, cancelled waiter, and REST readback. WebUI
TypeScript and 139 unit cases passed. The staged campaign remains open.

### Journal path ownership and committed controls

Rust `e1deb2bd` and `45da6b86` reclaim unowned generated
retirement, delivery-staging and output-cleanup paths when their exact
SQLite journals settle. Path ownership and verification references
protect live paths. Clearing scan failures matches the native path in
the delete statement.

Rust `878fd512` preserves the committed outcome when a download
control writes SQLite and later publication fails. The batch item
returns PERSISTENCE_COMMITTED with details.committed set to true.
Read current download state before retrying that item.

Focused Windows fixtures cover stale journal receipts, transaction rollback,
ROWID reuse, delivered destinations, durable job outcomes, and the
committed control error. Staged cross-platform proof remains open.

Rust `c27bf1b6` publishes Start, Stop and Remove events at the durable job
transition even if catalogue publication later fails. Stop cancels only
through the captured execution generation. Repeated or upgraded
destructive deletion requests preserve the original visibility event.
Focused Windows Core, eD2K, Metadata and REST tests cover the durable
receipt, generation fencing and repeated deletion.

Rust `983e78a9` emits the first download change event when a direct or
search-result admission commits. Catalogue publication still owns the
scheduler wake. The Windows eD2K fixture verifies that a failed publication
preserves the committed job and its source hint and that a duplicate
admission does not emit another creation event.

Rust `e7754a07` updates the selected live transfer only when its file hash
and job token match the committed download edit. The Windows Core fixture
uses the runtime-selected entry and verifies publication after the client
disconnects.

### Delivery after a destination change

Rust `d5d1e21b` finalizes a verified delivery already written to its
recorded path if a category change moves the configured incoming root.
Sharing still follows the current roots. The daemon rechecks the file at
the recorded path before completing the job.

Rust `4f658e5e` checks the recorded output when Verify is requested during
the interval between delivery and job finalization. Focused Windows
Core and eD2K fixtures cover changed roots, damaged and missing outputs,
and stale verification requests. The checks preserve download history
and avoid reopening internal transfer storage for a delivered file.

### Library root withdrawal during a scan

Rust `376fb1cf` records a root withdrawal at the same SQLite transition
that hides its memberships. A scan captured before that loss cannot
restore stale file entries. The reload still publishes unaffected roots.
The existing watcher or availability monitor handles recovery.

Focused Windows tests cover withdrawal, repeated unavailable observations,
restoration by a fresh scan, root replacement and exhausted revision
counters. Eleven Metadata scan tests passed alongside the direct stale
membership fixture and two Core recovery fixtures.

### Typed source scheduling

Rust `c65c3ae7` uses `Ed2kHash` throughout the active transfer
map, source registry, dead-source list and source batches. The scheduler
keeps file identity distinct from the download job token, which still
fences each live execution. Source callbacks use the typed file key to
find the current transfer before checking its job token.

Focused Windows tests passed for the source registry (16), dead sources
(8), source batches (8), source policy, transfer preparation, scheduler
retirement and publication of download edits.

### Ignored delivery verification

Rust `ef4d8418` reopens an ignored output with the existing delivery
fingerprint check before finalization. An ignore rule still keeps the
file out of the sharing catalogue. The Windows fixtures verify that
a matching ignored file can complete and that a replacement at the
same path fails the final evidence check.

### Restart recovery for recorded deliveries

Rust `2cf5cbf1` verifies the recorded output before preparing
temporary storage for a new delivery. An intact output can be
finalized after restart even if the temporary storage is unavailable.
The Windows Core fixtures passed for that restart, for an unfinished
delivery that requires explicit Start after failure, and for exactly-once
finalization after the category destination changes.

### Automatic retry after storage pressure

Rust `8a86be4d` checks storage before reserving native transfer backing
for a peer ready to send payload. When storage is unavailable the job
returns to queued resources, releases its peer and retries automatically.
The next probe runs before acquiring another peer. Only active jobs
that passed admission contribute payload reservations. An actual storage
execution failure still requires explicit Start.

The focused Windows Builder run passed two scheduler pressure cases,
20 attempt ownership cases, one persisted write-failure case and one
eD2K retirement and reselection case. The new loopback regression
restores an unavailable storage path and checks that the original job
finishes without a Start request. Platform and staged daemon proof
remain open.

Rust `dbc17e44` gives the scheduler eight seconds to acquire its
storage admission gate and obtain a capacity result. An elapsed deadline
leaves the job waiting for resources. A native call that is still blocked
continues to own its filesystem capacity until it returns. Five Windows
disk guard tests and both scheduler pressure cases passed, including
expired admission and prompt cancellation.

Rust `9a3c4956` also treats native storage-inspection admission limits
as resource waiting. This covers the first check after acquiring a peer
and the later storage-only recheck. Eight focused Windows cases passed.
The new case exhausted the native byte budget while leaving room to read
the job. The probe deferred without reserving space or recording a
durable failure.

### Uncertain finalization

Rust `3cdd3bd3` uses the same commit-outcome handling for finalization as
for Stop and Remove. A failed SQLite commit invalidates cached sharing
authority under the content fence and closes mutation admission. The
caller receives an uncertain outcome and no completion event.

Three focused Windows finalization tests passed. The new fixture forces
a deferred foreign-key failure at commit and confirms that the existing
delivery and payload survive while the finalization timestamp and retirement
journal roll back. Native lifecycle qualification remains pending.

Rust `d665e3b7` fences native write admission before the caller can receive
the uncertain retirement receipt. The Windows finalization case confirms that
a following Stop is refused immediately, before drain.

### Search cancellation evidence

Rust `f4c3de79` adds the cancelled attempt's optional AICH root to its
durable receipt in fresh-profile schema 148. Search returns the greatest
compatible cancellation job ID for the selected hash. Known size or root
values must agree when both sides report them. The original cancellation
timestamp survives job retirement and database reopen.

Windows passed 429 Metadata unit checks, four integration checks, and the
focused native REST request. The indexed lookup fixture keeps its bound
with 20,000 incompatible receipts for the same hash. Delivered-outcome
evidence still comes from verified delivery and accepted content identity.

### Private download storage under sharing roots

Rust `c3526bc6` keeps daemon-owned job directories out of local sharing
when they fall within a configured root. Fresh-profile schema 149 indexes
live directory identity. The allocation reservation covers the interval
before that identity is recorded. Scans, watch recovery, restored catalog
copies and local uploads verify ownership before admitting a complete share.

The Windows Core regression covers an overlapping category, an ordinary
neighbor with the same filename, database reopen, a retirement-style rename
and the original job's verified partial ranges. Ten Windows eD2K cases cover
the final reader behavior, including ordinary stale-copy withdrawal.

### First storage allocation and capacity admission

Rust `f3735d2d` fixes the first temp directory in the SQLite activation
transaction using the job's current persisted category. Categories with no
override use the daemon's startup-effective temp directory. Discovery can
run without storage, and fixed paths and their markers survive stop and reopen.

The scheduler compares the actual temp and incoming paths with the paths
covered by its first disk-space check. Equal paths reuse the result. Changed
paths require a fresh check before the first payload, and a second path
change defers the attempt. One Windows Metadata case and eight Core
disk-guard cases passed, including both path changes and the fast path.

Rust `61c57fc3` validates the running temp fallback before activation.
The existing restart case confirms that an invalid relative fallback leaves
the job's stored fault and fixed storage intact. All 430 Windows Metadata
unit cases passed on fresh schema 149.

### Retired storage path reclamation

Rust `fef8c384` reclaims an unowned internal storage path in the transaction
that purges its retired job. The focused Windows Metadata case verifies that
the live retired job keeps its path until purge, another category reference
keeps it afterward, and both the configured temp root and durable cancellation
outcome survive.

Rust `5eddf52e` applies the same ownership boundary when a category replaces
or clears its temp directory. The edit or deletion and any reclamation share
one SQLite transaction. Thirteen Windows Metadata cases passed, including
retention for fixed jobs, other category owners, session verification and
retired destination roots. A missing-category update creates no path rows.

### First delivery destination

Rust `9a6ee440` selects the current native category path from SQLite, using
the running incoming directory when the category has no override. The
first journal insert checks that path in its write transaction. A stale
preflight error can set a storage fault only while its path and job
generation still own the next delivery. Existing journals and recorded
outputs keep their selected paths.

The focused Windows Metadata regression passed, along with 36 Core transfer
lifecycle cases and 14 eD2K delivery-attempt cases. The checks cover changed
destinations, genuine disk faults, and retained journal recovery.

### Download metadata commit errors

Rust `e1debc72` fences profile persistence and native transfer mutations
when SQLite cannot establish the outcome of a changed download PATCH.
The Windows regression injects a deferred constraint failure at commit
and verifies that the saved job survives with its original values, the
failed update publishes no event, and a later start is refused.
Eleven focused Core and Metadata patch cases passed.
