---
id: RUST-FEAT-152
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/383
title: Use validated MD4 part hashes from eD2K file links
status: OPEN
priority: Minor
category: feature
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/383. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-152 - Use validated MD4 part hashes from eD2K file links

Parse and verify the stock and aMule p= link field through the existing MD4 hashset verifier. Preserve peer hashset acquisition when a link hashset is unusable.

This is a parallel Client follow-up. Record the exact stock eMule and
amule-org aMule revisions and retain the relevant fixtures with
[RUST-CI-031](RUST-CI-031.md).

## Branch Evidence (2026-12-07)

Rust `8b6982fa` verifies the optional `p=` field against the file's
eD2K root and known size, and stores valid part hashes with the new job in
one transaction. Malformed, duplicate, or inapplicable hints follow normal
peer acquisition. A duplicate request leaves the existing job's evidence
alone. An explicit redownload can seed the new job. The existing
2,048-character native API limit still applies. The OpenAPI update
`7dc9e901` documents the behavior without changing the request or response
shape.

Rust `dc7d77d7` also requests the peer hashset when the file is exactly
one 9,728,000-byte data part. That hashset includes the empty terminal
hash. The exact-size upload status still has one data part.

The Windows Builder passed the two peer-acquisition cases (exact-size and
larger files), the two Core parsing and job-ownership cases, and eight
download-availability persistence checks. The maintained static OpenAPI
route, metadata, and schema checks passed on the updated contract.
Live peer and cross-platform qualification remain open.

- Stock eMule file-link parsing and hashset geometry at
  `ac3d52eafd88e9f6d9e0c2204c6dbead18db750b`.
  [Link parser](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/ED2KLink.cpp#L173) ·
  [Hashset verifier](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/FileIdentifier.cpp#L179) ·
  [Peer request](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/DownloadClient.cpp#L296)
- aMule file-link parsing and hashset geometry at
  `139409b56ca739d69fab4cf947736431d733ec0d`.
  [Link parser](https://github.com/amule-org/amule/blob/139409b56ca739d69fab4cf947736431d733ec0d/src/ED2KLink.cpp#L243) ·
  [Known file](https://github.com/amule-org/amule/blob/139409b56ca739d69fab4cf947736431d733ec0d/src/KnownFile.cpp#L538) ·
  [Peer request](https://github.com/amule-org/amule/blob/139409b56ca739d69fab4cf947736431d733ec0d/src/DownloadClient.cpp#L314)
