---
id: RUST-BUG-224
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/455
title: Use stock part geometry in version-4 eD2K UDP reasks
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/455. This local document owns the durable engineering specification and evidence.

# RUST-BUG-224 - Use stock part geometry in version-4 eD2K UDP reasks

Rust advertises the physical piece count while stock declares an extra virtual part
at exact ED2K part boundaries.

## Acceptance

Cover direct and buddy-relayed reasks at exact two- and eight-part boundaries.
Verify stock bitmap widths and align nonzero complete-source counts and ACK ranks.
Related to #440 and #447.

## Branch verification

Rust `ab7997bb` threads known file size from the scheduled download and shared
catalog into direct reask, buddy reask and upload ACK encoding. The encoded
count includes virtual EOF at exact part boundaries. The outgoing bitmap
uses the physical-width layout consumed by stock and aMule so the next
complete-source count or queue rank stays aligned.

The receive codec accepts the wide layout and the compact EOF layout while
keeping the advertised count distinct from available data bits. A compact
ACK bitmap is applied only when its data width matches the pending
request's geometry. The buddy preserves the reask tail verbatim.

All 63 focused Windows reask tests passed. The new fixture checks exact
two- and eight-part packets with nonzero suffix fields and covers both
incoming widths at the eight-part boundary. Native stock and aMule
qualification remains open.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.

## Incoming requester state

After a direct or buddy-relayed reask with an incorrect nonzero declared part
count, verify that the waiting peer can still receive the stock ACK and
refresh its queue timer. Reject the invalid bitmap and complete-source count
and verify that stale availability state is cleared.
