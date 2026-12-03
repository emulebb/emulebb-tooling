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
milestone: post-beta-compatibility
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
