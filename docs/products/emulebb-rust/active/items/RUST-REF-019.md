---
id: RUST-REF-019
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/241
title: Offload remaining transfer and large-library CPU bursts
status: IN_PROGRESS
priority: Minor
category: refactor
labels: [rust, async, hashing, performance, sharing]
milestone: post-beta-follow-ups
created: 2026-11-06
source: Operator-approved Rust async I/O and path portability review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/241. This local document owns the durable engineering specification and evidence.

# RUST-REF-019 - Offload remaining transfer and large-library CPU bursts

## Comparative Measurement Acceptance

- [ ] Measure part verification and 100K-library build/sort bursts with bounded
      inputs, exact revisions and matched hardware/settings; include useful
      throughput, CPU/RSS and REST/peer-timer latency percentiles.
- [ ] Preserve transfer correctness and resume while evaluating bounded CPU
      admission. Use current official aMule for comparative measurements and
      base any performance claims on the recorded results.
- [ ] Share persistence ownership with [#155](https://github.com/emulebb/emulebb-tooling/blob/main/docs/products/emulebb-rust/history/items/RUST-REF-016.md); no competing
      SQLite actor, new scheduler, hardware program or long soak is activated.

## Summary

Own approved follow-up 4. Keep substantial part verification and large-library
index/sort work off cooperative network/API executor threads, with bounded
admission and evidence of useful latency improvement. This is post-beta backlog
work; whole-file MD4/AICH hashing is already correctly offloaded.

## Current Findings

At review commit `43855fba`, local ingest computes MD4, AICH, and recovery
material in one sequential blocking-worker read. Result persistence and media
extraction are also offloaded. Preserve those paths.

Some download piece-completion paths call `verify_piece_against_manifest`
inline after an async read; it calculates MD4 over a complete eD2K part.
The verified-local reload index builds its HashMap after the database worker
returns. The full scan also sorts, deduplicates, and inspects the returned file
vector on its async caller. These operations can be substantial at 100K+
entries, although the review did not establish a new measured latency budget.

## Representative Sites

- `crates/emulebb-ed2k/src/ed2k_transfer/piece_store.rs`: piece completion.
- `crates/emulebb-ed2k/src/ed2k_transfer/manifest.rs`:
  `verify_piece_against_manifest`.
- `crates/emulebb-ed2k/src/ed2k_transfer/reload_index.rs`:
  `verified_local_reload_index`.
- `crates/emulebb-core/src/shared_directories.rs`: `scan_shared_files`
  and reload planning.
- `crates/emulebb-ed2k/src/ed2k_transfer/ingest.rs`: existing correct model.

## Intended Shape

Move owned complete-part buffers into bounded CPU jobs without an additional
full-buffer copy. Return the digest/verdict and preserve the per-file ordering
and generation checks needed before publishing verified state. A per-file
ordering guard may span the worker wait when required; a global state lock may
not.

Build the reload index within its existing blocking fetch job where practical.
Keep large scan post-processing inside a coarse blocking boundary or bounded
chunks, avoiding a task for every file or path component. Measure before
changing already-cheap comparisons, decoding, or tiny hash operations.

Share resource admission with RUST-REF-009. A large-library hash must not
starve short transfer verification jobs. Record queue wait, execution duration,
executor heartbeat latency, peak memory, and payload read bytes.

## Accepted AICH Worker Follow-up (2026-11-07)

Review branch `58595576` still computes block comparisons in
`salvage.rs::begin_part_salvage` directly after reading a part. It also calls
ordinary MD4 verification inline in requested-block and salvage completion
paths. The async function signature and `tokio::fs` read do not offload the
subsequent digest loop. Whole-file ingest and final rehash already use
`spawn_blocking`; keep those coarse buffered workers.

Own bounded CPU placement for validated AICH salvage and the trusted dual-hash
part verification specified by RUST-BUG-165. RUST-BUG-166 must first correlate
the request and validate cheap proof constraints before expensive work is
admitted. Move owned buffers into the worker once and return an owned verdict;
recheck piece/trust generation before changing state. Do not combine this
executor refactor with an independent cryptographic acceptance policy.

Share CPU admission and storage admission with RUST-REF-009 while keeping their
budgets distinct. A metadata-only proof reconstruction need not hold a payload
disk-reader permit. Retain existing responder limits and measure SHA-1 work
before choosing a larger worker pool or a read/compute pipeline. Cancellation
of a future does not stop already-running blocking work or release its permit.

- [ ] Invalid or unsolicited answers rejected by RUST-BUG-166 never enter the
      substantial CPU lane or read payloads.
- [ ] Full-part MD4/AICH comparison leaves a single-worker executor responsive
      without an extra read or copy of the complete part buffer.
- [ ] Root/piece changes during worker execution discard stale results without
      duplicate corruption attribution or verification promotion.

## Scope Constraints

- No ED2K/AICH result, piece verification, ICH, or crash-ordering change.
- Keep one-pass whole-file MD4/AICH and buffered sequential worker I/O.
- No unbounded CPU/task fan-out or extra whole-file payload pass.
- Ingest batching and logical-I/O amplification remain in RUST-REF-008.

## Acceptance Criteria

- [ ] Complete-part verification cannot monopolize a Tokio worker and retains
      identical accepted/rejected results for existing cryptographic fixtures.
- [ ] Global async state locks are not held during CPU-job waits.
- [ ] The 100K-entry index/sort path has a measured executor-latency disposition;
      material bursts are offloaded without a second whole-tree data graph.
- [ ] CPU job concurrency and queue depth are bounded; cancellation and shutdown
      do not fabricate completion or lose required verification results.
- [ ] Existing one-pass hashing, memory bounds, and payload-read counts survive.

## Validation

Use deterministic worker barriers plus single-worker executor liveness tests,
existing part/hash/ICH regressions, and synthetic small/100K metadata cohorts.
Compare latency and memory before/after. No real-media rehash campaign is
required to prove executor placement.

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

**Reviewable branch spec:** https://github.com/emulebb/emulebb-tooling/blob/fix/stock-hash-share-tree/docs/products/emulebb-rust/active/items/RUST-REF-019.md

### Blocking shared scan path work

Rust `fb3e7564` keeps path sorting on the existing blocking scan owner
and folds escaped-display checks into the blocking planner. It carries
one file per normalized path into planning and retains the separate
root membership snapshots.

The Windows overlapping-root fixture covers final path order, independent
membership and one hash plan per file. Linux escaped-native-path and
sustained large-library runtime qualification remain open.

### Watched-file fingerprint I/O

Rust `185001cc` moves watcher fingerprint opens to the existing blocking
filesystem owner. It retains the worker through cancellation and shares its
admission with root I/O. An incremental reload uses the size from the opened
fingerprint when the file changes after the directory walk.

The Windows Builder passed the changed-file size fixture, both watched
rename fixtures, and the targeted rehash of an invalidated upload source.
Sustained executor latency and packaged filesystem qualification remain open.

Rust `d2e7d6e7` uses the same Unix nonblocking no-follow open for shared-file
reads and staging verification. This lets the opened-file type check reject a
named pipe without waiting for a writer. The Linux named-pipe fixture is queued
for the next Linux test run. A WSL system-call check separately confirmed
regular reads, immediate type inspection of a pipe with no writer, and refusal
of a terminal symlink with the same flags.
