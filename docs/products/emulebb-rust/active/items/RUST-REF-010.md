---
id: RUST-REF-010
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/98
title: Bound watcher reconciliation I/O for large shared libraries
status: IN_PROGRESS
priority: Major
category: refactor
labels: [rust, sharing, watcher, io, concurrency, portability]
milestone: post-beta-follow-ups
created: 2026-10-03
source: 2026-10-03 large-library I/O and portability review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/98. This local document is retained as the durable engineering spec and evidence record.

# RUST-REF-010 - Bound watcher reconciliation I/O for large shared libraries

## Summary

Prevent ordinary watcher bursts from repeatedly walking a 100k-file tree and
route live ingestion through the same storage-domain scheduler as manual/startup
reloads. Keep overflow recovery authoritative without turning every multi-file
copy into an unbounded sequence of full reconciliations.

## Current State

- Watcher events settle for two seconds, queued actions are coalesced by path,
  and paired renames relocate metadata without rehashing unchanged content.
- On Windows, any settled batch with two catalog actions appends a full
  reconciliation because the native watcher buffer can overflow silently.
- The consumer waits for reconciliation to finish. Events accumulated during
  that scan can form another qualifying batch and trigger another full walk.
- Direct watcher shares are consumed serially through one global queue. Linux
  and macOS bursts spanning independent devices do not use the per-domain hash
  workers.
- An unwatchable Linux root degrades to manual scan with a log message, but the
  degraded state is not a first-class API/UI status and no bounded periodic
  reconciliation repairs missed changes automatically.
- The macOS end-to-end delete leg is ignored because FSEvents delivery is not
  deterministic within the test timeout.

## Representative Sites

- `crates/emulebb-core/src/shared_dir_monitor.rs`
  `actions_for_events`, `coalesce_actions`, `run_consumer`, and
  `auto_share_monitored_path`
- `crates/emulebb-core/tests/shared_dir_monitor_e2e.rs`
- `crates/emulebb-core/src/shared_directories.rs` `hash_reload_targets`

## Intended Shape

Lead with a readable root whose watcher misses changes. Prove that a bounded
per-root reconciliation repairs the index and that monitoring returns to normal.
Expose watch coverage separately from filesystem accessibility in diagnostics
and the existing root status response.

- Track one dirty/reconcile generation across a burst and schedule at most one
  trailing authoritative reconciliation after quiescence.
- Prefer explicit overflow/`need_rescan` evidence. Where Windows requires a
  defensive heuristic, make it time/burst bounded and observable.
- Route direct watcher hashing into the storage-domain queues from
  `RUST-REF-009`, while preserving final-intent coalescing per path.
- Expose closed per-root `watchState` values for disabled, starting, watching,
  degraded, and reconciling coverage. Keep `scanRequired` as the durable
  record of event loss or an observation gap.
- Add a bounded periodic reconciliation for degraded roots so missed changes are
  repaired without continuous full-tree polling.
- Define and prove macOS delete/rename recovery even when FSEvents delivery is
  delayed or coalesced.

### Degraded coverage recovery

A watched, readable root with failed native registration retries on the
existing health cadence with per-root backoff. Automatic recovery queues one
targeted pass on the existing scan owner and preserves healthy sibling
subscriptions and their scan revisions. Capture the immutable root ID and
loss watermark before the walk. A failed or incomplete walk preserves
memberships and remains eligible for retry. Return to watching after native
coverage is installed and the gap is reconciled.

Prove the transition from degraded through reconciliation to watching. Show
that the targeted pass repairs missed creates and deletes while a sibling's
scan revision stays fixed. Use a later native event to prove coverage has
resumed. Verify the same status contract on create, update, item and list.

## Scope Constraints

- Never trust watcher delivery as the sole authority after overflow or an
  unwatchable-root condition.
- Preserve metadata-only rename behavior and do not hash files that are still
  being written.
- Keep one active payload reader per mechanical storage domain.
- Do not solve watcher loss by continuously polling the complete tree.

## Acceptance Criteria

- [ ] A synthetic multi-file burst causes a bounded number of full-tree scans,
      with an explicit maximum proved in tests.
- [ ] Events arriving during reconciliation collapse into at most one required
      trailing reconciliation.
- [ ] Live files on independent storage domains can ingest concurrently without
      same-domain overlap.
- [ ] Rename-only bursts preserve hashes and perform no payload reads.
- [ ] Degraded roots are visible through diagnostics/REST and eventually repair
      missed changes through a bounded fallback.
- [ ] Windows, Linux, and macOS watcher create/modify/rename/delete behavior has
      platform-specific integration evidence.

## Validation

- Deterministic action/coalescing state-machine tests.
- Instrumented 1-, 2-, 100-, and 1,000-file watcher bursts recording scan count,
  payload bytes, metadata operations, and convergence time.
- Windows overflow/recovery, Linux inotify-limit degradation, and macOS delayed
  delete/rename tests.
- Cross-device watcher tests through the storage-domain seam.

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

### aMule watcher and availability follow-up

Prove three cases on native watchers: a root missing at startup, a
top-level directory move or disappearance with stale descendant watches,
and a real mount that returns. Check withdrawal and republication,
re-registration of descendant events, and sibling roots remaining intact.
Measure targeted recovery and unchanged-file reads. Cover macOS nested
watch registration in the native platform lane. Use
[the coupled workload](RUST-CI-052.md) for serving and REST responsiveness.
[Missing roots](https://github.com/amule-org/amule/pull/2737) ·
[Nested watcher recovery](https://github.com/amule-org/amule/pull/2735) ·
[macOS watch registration](https://github.com/amule-org/amule/pull/2733)

### Returning watched root

Rust `ea665a13` extends targeted recovery to roots that return after losing
availability. The catalog keeps the root offline until the scan verifies the
observed directory and commits the new membership revision. A failed walk
keeps the previous revision and retries with per-root backoff. Roots outside
the active watch owner still use full reconciliation.

Four focused Windows Core checks passed. The returning-root fixture replaces
the directory while its scan is queued and verifies that the restored root
rejoins without scanning a healthy sibling. The existing native event fixture
verifies delivery after rearming a degraded registration. Actual mount return
and the Linux and macOS watcher runs remain open.

### Rename with immediate source-path reuse

Rust `b803cacb` retains a source-path event that follows a paired rename.
On Windows, a deterministic batch with a real file rename and a replacement
at the original path left both files present in the Library under their
respective content hashes. Five coalescer tests and two rename tests passed.
The fixture supplies the event order directly. Native watcher event delivery
and removable mount campaigns remain separate.

### Watched rejoin after a verified file arrives

Rust `1412ad20` keeps a returning root eligible for its reconciliation
scan when one verified file has already restored the root's accessibility.
Reconciliation still requires current health evidence and the expected
directory identity and scan revision.

Three focused Windows recovery tests passed. The new fixture rejects the
stale health observation, discovers a missed file after a fresh observation
and lets the next degraded root take the subsequent recovery slot.
