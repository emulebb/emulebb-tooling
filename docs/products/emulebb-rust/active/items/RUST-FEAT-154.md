---
id: RUST-FEAT-154
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/386
title: Support stock and aMule eD2K link source hints
status: OPEN
priority: Minor
category: feature
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/386. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-154 - Support stock and aMule eD2K link source hints

Compare stock hostname and expiry behavior with the distinct aMule crypt-option field order. Validate explicit fixtures, bounded resolution and ordinary source admission.

This is a parallel Client follow-up. Record the exact stock eMule and
amule-org aMule revisions and retain the relevant fixtures with
[RUST-CI-031](RUST-CI-031.md).

## IPv6 link source hints

After [RUST-FEAT-149](RUST-FEAT-149.md) qualifies direct IPv6 peer TCP,
evaluate eMule Qt's typed `s6=` source hints as an additional bounded route
source. Prove a supplied IPv6 route can transfer a verified file and keep the
same file and source identities as other discovery paths.

## IPv4 links emitted by aMule

Rust `8876af0b` reads IPv4 hints in aMule's output order. A plain source
uses `ip:port`. The crypt form places the decimal options after the port
and includes the peer user hash when bit `0x80` is set. An explicit options
value of zero represents a source with crypt disabled. An all-zero or
marker-only peer hash leaves the source anonymous, and a later usable
hint for that endpoint supplies its hash together with its own options.

Eight Windows parser tests passed. Local fixtures also exercised source
persistence, duplicate endpoint enrichment, and the REST source route using
the stored source identity. Hostname resolution, the stock expiry form, and
live cross-client exchange remain open.
[aMule `139409b56` link generator](https://github.com/amule-org/amule/blob/139409b56/src/amuleAppCommon.cpp#L420) ·
[Stock eMule `ac3d52ea` link generator](https://github.com/irwir/eMule/blob/ac3d52ea/srchybrid/AbstractFile.cpp#L434)
