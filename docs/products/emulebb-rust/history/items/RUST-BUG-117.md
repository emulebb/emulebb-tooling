---
id: RUST-BUG-117
workflow: github
github_issue: https://github.com/emulebb/emulebb-rust/issues/103
title: Expire silent Kad buddy links from received activity
status: DONE
priority: Major
category: bug
labels: [rust, kad, buddy, liveness, callback, reliability]
product: emulebb-rust
phase: Phase 0
milestone: rust-v0.1.0-beta.3
created: 2026-10-13
source: aMule buddy-liveness fix #1831 and emulebb-rust static audit 2026-10-13
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/103. This local document is retained as the durable engineering spec and evidence record.

# RUST-BUG-117 - Expire silent Kad buddy links from received activity

## Current State

Accepted inbound and outbound Kad buddy links expire after 25 minutes
without a valid received frame. The ten-minute ping cadence continues
independently. Outbound writes, malformed signatures, partial frames, and
unknown traffic leave the receive deadline intact. Held inbound buddy
connections bypass the upload-queue timeout. On link loss the existing
buddy manager wakes once for a new search and preserves any replacement link.

The original outbound fix landed on 2026-10-13. Issue #103 reopened on
2026-11-04 after accepted inbound sockets could close at the generic
upload timeout after roughly 30 seconds. The inbound lease and malformed
signature follow-up landed in [PR #408](https://github.com/emulebb/emulebb-rust/pull/408) through [`b4e359bb`](https://github.com/emulebb/emulebb-rust/commit/b4e359bb) and
[`96a7dc71`](https://github.com/emulebb/emulebb-rust/commit/96a7dc71), and shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

- Focused tests cover receive-based expiry, valid refresh, malformed traffic,
  shutdown, identity-safe replacement, retry cooldown, and rejection of an
  unrelated buddy callback.
- Native callback run `20261129T061410Z-emulebb-main-release-17180`
  confirmed relay through a held connection on Rust `6cb3c52a` and Build
  Tests `46887297`. The [protocol parity catalog](https://github.com/emulebb/emulebb-build-tests/blob/main/manifests/protocol-parity-catalog.json) records
  `peer.buddy.receive-liveness` and the related relay evidence.
- The release-source workspace CI and Nightly passed. Candidate-wide
  interoperability remains under
  [RUST-CI-006](../../active/items/RUST-CI-006.md). [Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655)

[Issue #103 closure](https://github.com/emulebb/emulebb-rust/issues/103#issuecomment-7307775584)
