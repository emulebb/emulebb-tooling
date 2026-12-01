---
id: RUST-BUG-128
workflow: github
github_issue: https://github.com/emulebb/emulebb-rust/issues/136
title: Preserve incremental ED2K offer publication
status: DONE
priority: Major
category: bug
labels: [rust, ed2k, protocol, server, beta]
product: emulebb-rust
phase: Phase 0
milestone: rust-v0.1.0-beta.3
created: 2026-10-19
source: Lugdunum anti-republication warning and retained public-server soak evidence
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/136. This local document is retained as the durable engineering spec and evidence record.

# RUST-BUG-128 - Preserve incremental ED2K offer publication

## Closure

Unchanged wire records retain their publication state across catalog
refreshes. The server's connection-scoped budget limits new hashes
independently of the packet limit, while a changed record can refresh a
hash already offered. Removing an offered hash from the local catalog
leaves its soft-limit slot consumed until reconnect. The publication pump
stops when there are no eligible records left.

The incremental publication fix [`57cc35f8`](https://github.com/emulebb/emulebb-rust/commit/57cc35f8) and live legacy session
limit fix [`1e0b2e27`](https://github.com/emulebb/emulebb-rust/commit/1e0b2e27) shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

- The native legacy run `20261129T060913Z-emulebb-main-release-7680` used
  Rust `6cb3c52a` and Build Tests `46887297`. With 1,000 candidates and an
  advertised `ST_SOFTFILES` limit of 350, the client offered batches of
  200 then 150 in each of two epochs. The server indexed 350 per epoch
  and the client sent no additional batch during either 62-second
  observation window. The [protocol parity catalog](https://github.com/emulebb/emulebb-build-tests/blob/main/manifests/protocol-parity-catalog.json) records
  `server.offer.legacy-soft-budget`.
- Workstream loopback tests covered same-hash refresh and removal in
  both negotiated and legacy modes. A refresh uses packet capacity and
  keeps the original candidate slot. Removing a published hash does not
  free a slot for a different hash.
- The negotiated `offerfiles_v=1` campaigns established cancellation,
  pacing, and complete 100,000-record publication after reconnect. Run
  `20261021T204449Z-15648` recorded 505 batches under the 200-record and
  500 ms envelope, zero wait and oversized-packet counters, and memory
  below 512 MiB.
- [RUST-CI-005](RUST-CI-005.md) retains negotiated, fallback, reconnect,
  and scale evidence. [RUST-CI-006](../../active/items/RUST-CI-006.md)
  owns candidate-wide same-revision interoperability.

[Issue #136 closure](https://github.com/emulebb/emulebb-rust/issues/136#issuecomment-7307880218)
