---
id: RUST-BUG-191
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/374
title: Return stock eD2K metadata replies for partial and unknown files
status: DONE
priority: Major
category: bug
labels: [rust, beta3-blocker]
milestone: rust-v0.1.0-beta.3
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/374. This local document owns the durable engineering specification and evidence.

# RUST-BUG-191 - Return stock eD2K metadata replies for partial and unknown files

## Closure

A known incomplete multipart download returns a correctly sized all-zero
standalone availability bitmap. For filenames and classic, EXT, and EXT2
multipackets, Rust follows stock eMule's threshold of one part's received
bytes in aggregate, including sparse progress across several partial parts.
Upload and payload reads remain gated on verified parts. Unknown files
receive the stock filename and status sequence.

The metadata fixes landed in [PR #394](https://github.com/emulebb/emulebb-rust/pull/394) through [`96361954`](https://github.com/emulebb/emulebb-rust/commit/96361954)
and [`ebed53c6`](https://github.com/emulebb/emulebb-rust/commit/ebed53c6), and shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).

## Evidence

- The Rust TCP fixture observes standalone filename silence and multipacket
  file-not-found replies at 9,727,999 bytes. At 9,728,000 bytes, all three
  multipacket forms return the filename and zero availability. Standalone
  status stays at the two-part zero bitmap and uploads remain ineligible at
  both points. [Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655)
- The stock native probe matched those filename outcomes. Its part.met
  gaps established the one-byte transition on Rust `6ba4662f`, Build Tests
  `fb8c0803`, and eD2K-server `9a9c0824`. Receipt
  `reports/multi-client-p2p-matrix/20261126T115352Z-emulebb-main-release-12684/e4`
  retains the evidence.
- Official aMule 3.0.1 returned a filename at both points, consistent with
  its total-file-size check. Its bounded payload verified both totals on
  the same Rust and server revisions with Build Tests `1ca2d5d3`.
  Both native clients reported bitmap `020000` and refused uploads at
  both points. aMule receipt
  `reports/multi-client-p2p-matrix/20261126T121957Z-emulebb-main-release-11396/a7`
  retains the evidence.
- [RUST-CI-031](../../active/items/RUST-CI-031.md) owns deterministic
  qualification. [RUST-CI-006](../../active/items/RUST-CI-006.md) owns
  candidate-wide same-revision interoperability.

[Issue #374 closure](https://github.com/emulebb/emulebb-rust/issues/374#issuecomment-7307741658)
