---
id: RUST-BUG-217
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/447
title: Refuse mismatched extended filename part counts without disconnecting
status: IN_PROGRESS
priority: Minor
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and Rust parity review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/447. This local document owns the durable engineering specification and evidence.

# RUST-BUG-217 - Refuse mismatched extended filename part counts without disconnecting

A well-formed extended filename request for a known file can declare a nonzero part count that disagrees with the offered file. Stock eMule returns `OP_FILEREQANSNOFIL` with the requested hash and retains the connection. Rust `e2726d9e` propagates a decode error and ends the session. This follows the negotiated framing correction in #371.

## Acceptance

Exercise standalone `OP_REQUESTFILENAME` and the three `MULTIPACKET` envelopes with the negotiated extended request versions. Require the exact refusal, suppress any aggregate answer, and accept a subsequent valid request on the same socket. Preserve truncated-frame handling.

## Branch verification

Rust `367cdce9` distinguishes a complete part-count mismatch from truncated
extended data. The shared request handler sends one file-not-found reply,
discards the rejected file's request metadata, and retains the connection.

All 17 focused Windows filename tests passed. The socket regression uses a
multipart file with a verified part and exercises versions 1 and 2 across
standalone, classic multipacket, EXT, and EXT2 requests. It checks the exact
refusal and the next valid reply on the same socket. Native stock and aMule
qualification remains pending.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native interoperability evidence.
This parallel Client item is outside the Beta 3 release gate.
