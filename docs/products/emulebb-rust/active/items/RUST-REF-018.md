---
id: RUST-REF-018
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/240
title: Keep shared-root filesystem work outside async state locks
status: IN_PROGRESS
priority: Major
category: refactor
labels: [rust, sharing, async, io, concurrency]
milestone: post-beta-follow-ups
created: 2026-11-06
source: Operator-approved Rust async I/O and path portability review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/240. This local document owns the durable engineering specification and evidence.

# RUST-REF-018 - Keep shared-root filesystem work outside async state locks

## Summary

Own approved follow-ups 1 and 2: root-status lock scope and async root
operations. Keep slow directory probes, canonicalization, and root persistence
outside Tokio executor threads and global state locks. This is post-beta
backlog work, not a blocker for the validated stock-import workflow.

## Review findings and current state

The review used Rust main `e3372aba` and the import/root work at `43855fba`.
The original status and mutation code held Core state while inspecting and
canonicalizing paths. Root status now reads cached observations, and native
root probes and canonicalization run on bounded retained workers.

### Root availability evidence

Root health captures the current configuration epoch before probing native
paths. The retained SQL worker compares that epoch before applying all missing
roots in one transaction. Core checks the epoch again while publishing the
cached status. A completed observation for a removed root therefore leaves a
new root at the same path accessible and keeps its authorized shares intact.
Committed withdrawals still refresh the catalog. An unchanged batch releases
its clean publication fence even if the monitor stops waiting.

Rust `cde0f993` passed the 52-test Windows root-monitor group, including
replacement at the same path, simultaneous withdrawal of two missing
roots, clean publication after a repeated no-op, remount, and shutdown
while SQL was still retained.

## Representative Sites

- `crates/emulebb-core/src/shared_file_api.rs`: status, add, remove, replace,
  `canonical_shared_directory_root`, and `removable_shared_directory_root`.
- `crates/emulebb-core/src/shared_directories.rs`: root refresh, implicit
  roots, `consolidate_shared_directory_roots`, and comparison keys.
- `crates/emulebb-daemon/src/shared_directory_import.rs`: synchronous offline
  adapter to the same consolidation policy.

## Intended Shape

### A. Root status and lock scope

Snapshot root configuration and its revision under a short state lock, then
release the guard before probing. Refresh accessibility through a bounded
blocking lane. Frequent status requests should read cached observations with
explicit freshness and unknown/pending/error semantics, rather than each
request probing every configured volume.

Publish results only if the root identity and configuration revision still
match. A stale probe must not resurrect a removed root or overwrite a newer
edit. Reuse watcher/degraded-root information from RUST-REF-010 without making
watcher delivery the sole authority.

### B. Root mutations and validation

Capture owned inputs, resolve and inspect them in bounded blocking jobs, then
apply the one common recursive-root policy. Recheck the configuration revision
before committing/publishing the new state. Persistence uses RUST-REF-016;
filesystem placement and SQLite scheduling have separate ownership.

Keep add-child as a successful no-op when a shared parent covers it, collapse
existing explicit children when adding a parent, retain siblings, and preserve
mandatory Incoming/category origins. Do not copy the policy into REST handlers.

Bound queued probes and concurrent filesystem jobs. Request timeout or
cancellation must not be described as cancellation of an already-running
blocking OS call: retain its resource permit until it actually completes.

## Scope Constraints

- Synchronous filesystem helpers remain valid inside a blocking worker and
  exclusive offline commands. No async conversion of every small helper.
- No lock held across filesystem work, database wait, or worker join may be a
  global core/search/index lock.
- Preserve exact NativePath identity, no-rehash reuse, and one root policy.
- Keep native-profile schema upgrades and stock parsing outside this item.

## Acceptance Criteria

- [ ] Root status returns cached observations while an injected filesystem
      probe is blocked; unrelated REST work and executor heartbeats continue.
- [ ] Add/remove/bulk validation and implicit/effective-root preparation perform
      blocking probes off the executor without holding shared state.
- [ ] Root revisions prevent stale status publication and lost concurrent edits.
- [ ] Queue saturation and unavailable volumes have explicit bounded behavior.
- [ ] Cancellation cannot leak permits, grow replacement workers without bound,
      or publish a partially validated root set.
- [ ] Parent/child/sibling, Incoming/category, alias, and repeated-update tests
      preserve roots and hashes without payload reads for unchanged files.

## Validation and Dependencies

On 2026-12-07, Rust `26680f2b` fenced failed full-scan withdrawals by the
captured root ID, native path, ignore policy, and scan revision. The
regression replaces a root after the old pass captured it and verifies that
the old result preserves the replacement while withdrawing an unchanged
unavailable sibling. A separate regression verifies that publishing an
older catalog leaves the newer unpublished-root marker set. Its Windows Builder
run passed 51 shared-directory, 53 shared-monitor, and two shared-membership
persistence checks.

Rust `3b90c476` extends that protection in fresh-profile schema 141.
Verified direct shares and deliveries advance the root revision and stamp
their exact membership in the same SQLite transaction. A failed walk
withdraws only roots that received no newer evidence. Full scans and
watched-root recovery preserve newer verified members while still pruning
older missing paths. A later fresh scan can withdraw a path that remains
missing. Delivery exclusions continue to keep affected files out of the
peer-serving catalog.

The Windows Builder passed 52 Core shared-directory, six eD2K local
admission, and 32 Metadata checks covering memberships, watcher recovery,
delivery exclusions, and indexed Library reads. Cross-platform and live
qualification remain open.

Use deterministic slow-probe barriers, a single-worker Tokio liveness test,
concurrent-edit tests, and existing root/API/import regressions. Use synthetic
unavailable roots, never an unbounded operator-library campaign. Coordinate
database commits with RUST-REF-016, path comparison with RUST-BUG-161, and
watcher refresh with RUST-REF-010.

## Audit Release Placement

This remains parallel follow-up work and does not independently block Beta 3.
Its existing Client, Indexer, or Arr phase ownership remains unchanged;
non-gating Beta 3 placement does not bypass the separate whole-phase gates.

## Audit Reconciliation (2026-11-09)

The complete audit collection was reconciled against current source and
owning issues. The following are retained findings, corrected assumptions,
or required evidence for this owner; inspection does not replace runtime proof.

- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section scale-proof (existing): The aMule scaling wave is inspiration, not evidence of the same defect in Rust. Existing storage-domain, scan-I/O, async SQLite/filesystem/CPU and upload-performance items own the remaining work.

### Scoped Follow-up Acceptance

- [ ] Use bounded representative benchmarks and latency evidence.
- [ ] Reuse existing 100k fixture and cross-platform owners.
- [ ] Required Beta 3 Windows/Linux evidence is selected under #142; optional platforms remain parallel.

## Retained Public Issue Context

The following pre-intake context is retained for provenance. The release
placement and scope stated in this item govern current execution.

**Reviewable branch spec:** https://github.com/emulebb/emulebb-tooling/blob/fix/stock-hash-share-tree/docs/products/emulebb-rust/active/items/RUST-REF-018.md

## Watched-root recovery

Rust `936b5bcb` checks the returning directory's native identity through
the bounded root I/O worker before taking the publication fence. The
recovery uses the observed root epoch to acquire the fence and retains
the existing SQLite recovery checks.

Five focused Windows cases passed. The held-probe fixture lets a
sibling watch edit commit while the returning directory is blocked.
The older observation leaves the returning root withdrawn. A fresh
retry restores it without rescanning the sibling. The other tests
cover watch catch-up and retained I/O admission after cancellation.

## Recursive watcher registration

Rust `af9b13dc` opens and registers native watches on a blocking worker
with the monitor slot released. The retained replacement owns the
watcher lifecycle through publication or cleanup, including when
the caller is cancelled. Shutdown waits for that cleanup.

Seven focused Windows cases passed. The registration fixture holds a
native registration while a cancelled caller leaves the monitor slot
available. Shutdown waits for the registration to return and leaves
the slot empty. Other checks cover retained subscriptions, verbatim
long paths, watched-root recovery, and cancellation of a root probe.
