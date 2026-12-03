---
id: RUST-FEAT-162
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/448
title: Assess paced eviction of full-queue eD2K sources
status: OPEN
priority: Minor
category: feature
labels: [enhancement, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and eMule-Rust source review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/448. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-162 - Assess paced eviction of full-queue eD2K sources

Rust retains the explicit remote queue-full state derived from correlated client UDP. On a capped file, retaining every full-queue source can limit discovery. Stock uses a shared purge timestamp and removes at most one eligible full-queue source after a minute when source count reaches 80% of the file cap. eMule-Rust `930d690` also consumes this evidence during source maintenance.

## Acceptance

Compare stock-paced eviction with current retention at the same source cap. Verify the explicit `OP_QUEUEFULL` and rank ACK transitions, retain sources below the threshold, and keep leases and source state consistent on release. Preserve ordinary queued sources and useful rare-part routes. Measure new source admissions, time to first payload, churn and reask traffic.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
