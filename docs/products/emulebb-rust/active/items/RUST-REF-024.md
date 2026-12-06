---
id: RUST-REF-024
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/292
title: Replace unchecked AICH geometry narrowing with bounded conversions
status: OPEN
priority: Minor
category: refactor
labels: [rust, audit]
milestone: post-beta-follow-ups
created: 2026-11-09
source: Operator-authorized audit reconciliation and Windows/Linux Beta 3 prioritization
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/292. This local document owns the durable engineering specification and evidence.

# RUST-REF-024 - Replace unchecked AICH geometry narrowing with bounded conversions

## Summary

Plain u64-to-usize casts remain. The audit establishes a hardening opportunity, not a reachable Windows/Linux 64-bit failure. Avoid adding a new supported 32-bit product target merely for this cleanup.

## Release Placement

Parallel follow-up; this item does not block Beta 3.

Priority: Minor. Delivery lane: portable-hardening.

## Initial Audit Findings

The initial source review retained these locations.

- `repos/emulebb-rust/crates/emulebb-ed2k/src/ed2k_transfer/aich_recovery.rs:136`
- `repos/emulebb-rust/crates/emulebb-ed2k/src/ed2k_transfer/aich_recovery.rs:252`
- `repos/emulebb-rust/crates/emulebb-ed2k/src/ed2k_transfer/aich_cache.rs:158`

## Audit Provenance

- `emulebb-rust-prompt_audit_findings_multi-platform.md` section aich-width

## Acceptance Criteria

- [x] Geometry conversions return an explicit error when not representable.
- [x] Boundary tests cover the arithmetic without huge allocations.
- [ ] An optional 32-bit compile lane is evaluated separately.

## Dependencies And Coordination

- existing AICH integrity work
- Parent reserves shared contracts and file ownership before assignment.

## Validation

Add a meaningful regression for the affected behavior. Run scoped required checks and Linux/Windows validation appropriate to the change. Record exact source revisions and evidence; do not claim audit inspection as runtime proof.

## Checked geometry and boundary evidence

Rust validates one nonempty part range before reading, writing, or extracting
an AICH proof. The same checked hash count drives both wire directions.
Payload indexing converts both offsets to the native width and verifies the
slice bounds. A 16-bit wire identifier must fit its field before bytes are
written.

The [cached-proof fixture](https://github.com/emulebb/emulebb-rust/blob/5eb50a580a877ac00cf403587ed3d83614c00b87/crates/emulebb-ed2k/src/ed2k_transfer/aich_cache.rs)
verifies both the 16-bit record layout at 4,294,967,295 bytes and the 32-bit
layout at 4,294,967,296 bytes. It verifies the returned leaves for the first
and last data parts using cached hash metadata. Additional tests cover the
exact EOF position, an overflowing part index, and an offset at the 32-bit
boundary on a two-byte input.

Windows x64 Builder passed all 81 AICH-focused tests, including the existing
wire and verification fixtures. A musl x64 workspace run at Rust
`aa5dce30` passed all four new recovery boundary fixtures.

The framing reference is [stock eMule c547b7cf](https://github.com/emulebb/emulebb/blob/c547b7cf2b6b59d971600111e425330ec8d2944d/srchybrid/SHAHashSet.cpp#L574).
