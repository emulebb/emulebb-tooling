---
id: RUST-BUG-188
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/371
title: Honor negotiated eD2K extended filename requests
status: DONE
priority: Major
category: bug
labels: [rust, beta3-blocker]
milestone: rust-v0.1.0-beta.3
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/371. This local document owns the durable engineering specification and evidence.

# RUST-BUG-188 - Honor negotiated eD2K extended filename requests

## Closure

Standalone and multipacket filename requests follow the negotiated version
through ordinary sessions, callback handoff, file switches, and source
probes. Version 0 carries the hash, version 1 adds part status, and version
2 adds the complete-source count. Legacy eMule INFO without an overriding
tag preserves the version learned from HELLO. Version 2 keeps the count
after the zero part-count sentinel.

Stock eMule and aMule readers use the real data part count for bitmap
width and validate the advertised eD2K part count separately. Rust sends
the compact bitmap to align the complete-source count and next sub-opcode
at exact multiples of eight real parts. Incoming standalone length or the
full multipacket suffix distinguishes the older wider wire form. When both
forms parse, Rust prefers the compact form. File-status replies retain
their own bitmap layout.

The fixes landed in [PR #394](https://github.com/emulebb/emulebb-rust/pull/394) through [`f153aab7`](https://github.com/emulebb/emulebb-rust/commit/f153aab7) and
[`face9a12`](https://github.com/emulebb/emulebb-rust/commit/face9a12), and shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

- On Rust `c0bef3d5` and Build Tests `29450d0d`, stock eMule
  accepted the corrected request in EXT2 and official aMule 3.0.1
  accepted it in legacy EXT. The packet still advertises nine parts.
  Eight real parts use one bitmap byte, followed by the complete-source
  count and next sub-opcode.
- Both publishers delivered and Rust independently verified the entire
  77,824,000-byte fixture on Rust `80790e00f04e9335978f525b98d7af64613a2a81`.
  The retained receipts are under
  `reports/multi-client-p2p-matrix/20261126T082321Z-emulebb-main-release-15832/{e4,a7}`.
- [RUST-CI-031](../../active/items/RUST-CI-031.md) owns deterministic
  qualification. [RUST-CI-006](../../active/items/RUST-CI-006.md) owns
  candidate-wide same-revision interoperability. [Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655)

[Issue #371 closure](https://github.com/emulebb/emulebb-rust/issues/371#issuecomment-7307740077)
