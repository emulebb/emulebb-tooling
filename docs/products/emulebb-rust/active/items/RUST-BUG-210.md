---
id: RUST-BUG-210
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/440
title: Honor negotiated eD2K UDP reask version and obfuscation
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/440. This local document owns the durable engineering specification and evidence.

# RUST-BUG-210 - Honor negotiated eD2K UDP reask version and obfuscation

A UDP port does not establish a reask version and the previous TCP transport does not determine UDP encryption.

## Acceptance

Cover versions 1–4, unsupported-version TCP fallback, and a clear TCP startup that negotiates a valid keyed UDP reask.

Use the negotiated peer version for packet tails. A port without a nonzero
version stays on the TCP path. Derive UDP encryption preference from the
local and negotiated peer capabilities, then check the public IP and peer
hash when constructing the datagram. Keep reask cadence, the TCP lease key,
and the rule for LowID peers without a buddy identity.

Windows Builder passed 61 focused reask tests. They cover the TCP fallback
for version zero, the plaintext wire sizes for versions 1–4, and a clear
TCP queue session whose HELLO capabilities produce a decryptable UDP reask.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.

## UDP reply encryption

The existing witness covers download-side reask selection. On the upload side,
verify that a waiting peer gets stock-shaped keyed ACK or file-not-found based on
the local preference, negotiated peer capabilities, usable hash and public address,
including after clear TCP. Keep unknown-peer replies clear. Track exact-part UDP
geometry independently in #455.
