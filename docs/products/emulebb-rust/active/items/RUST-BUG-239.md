---
id: RUST-BUG-239
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/471
title: Preserve eD2K server UDP poll cadence across reconnects
status: IN_PROGRESS
priority: Minor
category: bug
labels: [rust, parallel-non-gating]
milestone: ""
created: 2026-12-07
source: Stock eMule and official aMule protocol reconciliation
---

> Workflow status is tracked in GitHub at https://github.com/emulebb/emulebb-rust/issues/471. Project #3 owns placement.

# RUST-BUG-239 - Preserve eD2K server UDP poll cadence across reconnects

Keep periodic status pacing per canonical server through ordinary reconnects
within the running daemon. The branch change in `68ffeff8` shares the
deadline across runtime replacement. Exact-head reconnect and public
address-change proof remains pending.
[Rust cadence change](https://github.com/emulebb/emulebb-rust/commit/68ffeff8)

## Acceptance

- Measure a fresh login, reconnect to the same server and switch to another
  server. Apply the selected server's cadence without rescheduling work from
  the previous connection generation.
- Change the public address during an existing connection. Select only valid
  address-bound keys, retain the permitted fallback and reject stale replies.
- For SERVER-04 preserve one original deadline when a delayed valid-status
  reply precedes the response to the outstanding challenge. Include a
  single-reply success and a missing-current-reply timeout. Coordinate
  the shared helper with [tagged metadata](RUST-BUG-248.md).
  [Rust status path](https://github.com/emulebb/emulebb-rust/blob/d4247e1ecb319124c3c05f3ecd11617f1bfd0a8a/crates/emulebb-ed2k/src/ed2k_server/server_description_poll.rs#L333-L380) · [#164](https://github.com/emulebb/emulebb-rust/issues/164) · [#31](https://github.com/emulebb/emulebb-rust/issues/31)

## Detached UDP sender evidence

Rust `a5af3580` binds detached UDP metadata replies to the polled server's
recognized plain, crypt-ping or advertised obfuscation endpoint. Only a reply
with the current challenge can finish a challenged request. Six focused
Windows eD2K cases passed, including unrelated same-IP ports, stale
challenges, fallback from crypt ping, the original timeout and generation
replacement. Independent server interoperability remains open.
