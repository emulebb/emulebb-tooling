---
id: RUST-BUG-216
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/446
title: Preserve stock buddy ID order in eD2K UDP reasks
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and Rust parity review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/446. This local document owns the durable engineering specification and evidence.

# RUST-BUG-216 - Preserve stock buddy ID order in eD2K UDP reasks

Stock publishes the raw Kad buddy ID through `TAG_BUDDYHASH`. It reverses the bytes within each four-byte word before writing the eD2K `OP_REASKCALLBACKUDP` buddy prefix. Rust `e2726d9e` carries raw Kad bytes across the reask wire and compares them directly with the registered Kad ID. An ordinary ID can fail in both stock/Rust directions. The present diagnostic fixture starts from a seeded ID and does not exercise the conversion.

## Acceptance

- Use the existing word-order codec at the eD2K UDP boundary. Keep the Kad registry in Kad order.
- Start from a real Kad source publication and buddy registration with a non-symmetric ID. Verify an `OP_REASKCALLBACKTCP` and an applied queue reply with stock and Rust in both requester and relay roles.
- Reject an unrelated buddy ID and preserve stock's separately encoded Kad `0x52` callback.
- Reference #200 for relayed reask processing, #385 for queued upload promotion, and #440 for version and obfuscation negotiation.

## Branch verification

Rust `b8a73b65` converts the buddy ID between Kad and eD2K at the
`OP_REASKCALLBACKUDP` boundary. The deterministic fixture takes the eD2K
prefix shared with the stock client fixture and stores the corresponding
Kad ID. Reask diagnostics report the eD2K prefix for packet correlation.

The managed Windows `buddy` run passed 45 tests. The focused regressions
parse a non-symmetric ID from stock-shaped source tags, check exact outgoing
bytes, and relay a stock UDP datagram after decoding the Kad registration.
They also reject wrong-order and unrelated IDs and check the Kad callback
layout. The diagnostics-only fixture and native requester and relay roles
still need an exact-head run.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
