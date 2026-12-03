---
id: RUST-BUG-221
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/452
title: Retain eD2K credits after successful reauthentication
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and Rust parity review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/452. This local document owns the durable engineering specification and evidence.

# RUST-BUG-221 - Retain eD2K credits after successful reauthentication

Stock refreshes peer-credit age on HELLO processing. Rust can verify a pinned key without advancing credit age if the session moves no payload. A restart can then expire the recently seen key and credits. [Reference](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/ClientCredits.cpp#L271)

## Acceptance

Start with old totals and a pinned key. Authenticate the same key without exchanging file payload, reopen the store, and retain the key and original totals. Keep expiry for an untouched row. A mismatched key cannot extend retention. Keep the existing peer credit identity and document the unpinned legacy case. Related to #439.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native stock and current official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `146f6260` advances the stored last-seen time after a successful
secure-ident exchange with the pinned key, even when the peer transfers
no file bytes. The transaction preserves the first-seen time, key and
both credit totals. A different key leaves the row untouched. An unpinned
legacy peer keeps the existing credit-traffic and first-bind behavior.
An unauthenticated HELLO alone supplies no new retention evidence.

The managed Windows run passed 26 metadata peer-store tests and 16
listener startup tests. The socket fixture reauthenticates a peer with
200-day-old credits and sends no file traffic. After reopening SQLite and
running expiry, it retains the matching key and original totals and drops
the untouched and mismatched-key rows. Native stock eMule and official
aMule verification remains open under #31.
