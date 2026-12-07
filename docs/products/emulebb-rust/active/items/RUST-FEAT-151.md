---
id: RUST-FEAT-151
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/382
title: Apply bounded Smart ID to automatic eD2K selection
status: IN_PROGRESS
priority: Minor
category: feature
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-11-25
source: Stock eMule and amule-org aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/382. This local document owns the durable engineering specification and evidence.

# RUST-FEAT-151 - Apply bounded Smart ID to automatic eD2K selection

After a previous HighID, prefer a bounded number of alternate attempts before allowing a LowID winner. Preserve eventual acceptance and stock's explicit manual-server behavior.

This is a parallel Client follow-up. Record the exact stock eMule and
amule-org aMule revisions and retain the relevant fixtures with
[RUST-CI-031](RUST-CI-031.md).

## Smart ID acceptance

Cover cold-start LowID, prior HighID followed by LowID or zero, a competing HighID
with Safe Connect off, bounded eventual LowID acceptance, and a manually selected
LowID. During automatic selection, zero leaves the pending login and both
nonzero LowID deferrals intact. Accept the next valid LowID after both
deferrals if no HighID wins. A directed valid LowID is accepted immediately.

Measure whether one refresh of an existing owned UPnP mapping restores
reachability in a controlled failure. Compare recovery with and without the
refresh and cover the unavailable-provider case. Keep control with the
existing NAT owner and use the results to decide whether to wire up the
login-triggered refresh. Keep the established zero-ID case in #454.
