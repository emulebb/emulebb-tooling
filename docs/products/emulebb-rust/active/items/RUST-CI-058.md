---
id: RUST-CI-058
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/391
title: Assess negotiated extended eD2K source exchange
status: OPEN
priority: Minor
category: ci
labels: [rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-11-25
source: Stock eMule, amule-org aMule and eMuleAI protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/391. This local document owns the durable engineering specification and evidence.

# RUST-CI-058 - Assess negotiated extended eD2K source exchange

Compare the classic fixed-record SX2 from stock eMule `ac3d52e` with
the tagged records negotiated by amule-org aMule `c5989ec4a` and
eMuleAI `a2f05dc`. aMule's extended capability changes the meaning of
the SX2 version byte 1. Its skip-tags capability controls which
additional route tags are safe to send.

Evaluate tagged IPv4 relay records first. Measure whether a relayed source
enables a verified transfer that the classic lookup alone did not produce.
Qualify both capability combinations, bounded unknown-tag
handling, and classic v2/v4 fallback. Keep one canonical route identity.
Use [RUST-CI-031](RUST-CI-031.md) for deterministic fixtures.

The IPv4 assessment follows [classic route preservation](RUST-BUG-189.md)
and [alternate-route retention](RUST-FEAT-155.md). Evaluate tagged IPv6
records after [IPv6 peer discovery](RUST-FEAT-149.md) qualifies.


## Canonical route projection

Use the same peer/source identity for classic and tagged exchange. Preserve typed route kind, provenance, and transport outcome independently of file identity. The Indexer can retain observation provenance and Arr reads the shared search and transfer contract. Do not introduce adapter-owned route storage.

## Current aMule tagged SX2 interoperability

Compare classic v2 and v4 with negotiated tagged records, all supported
skip-tag combinations, and bounded unknown-tag behavior. Require one stable
peer identity across advertised route kinds. The classic INFO capability
correction belongs to [RUST-BUG-189](RUST-BUG-189.md).
Require a negotiated IPv4 relay hint to lead to a verified transfer. Include
an unreachable hint and prove classic SX2 and the existing IPv4 route remain
usable. The later IPv6 assessment needs its own verified transfer evidence.
Use eMuleAI as an additional witness for the shared tagged record format.
Keep the classic SX2 v1–4 fallback and canonical route identity in both stages.
