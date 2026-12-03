---
id: RUST-BUG-245
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/481
title: Refresh Kad source advertisements after a verified Buddy route change
status: OPEN
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/481. This local document owns the durable engineering specification and evidence.

# RUST-BUG-245 - Refresh Kad source advertisements after a verified Buddy route change

Rust can make a source advertisement due early when the Buddy IPv4 changes. Start with the same-IP UDP port change that official aMule handles. #450 owns endpoint choice and #388 owns publication fairness.

## Acceptance

- Detect a verified Buddy UDP port change at the same IP and make affected source work due through the existing paced scheduler. Keep pending work bounded through repeated changes. Prior-route acknowledgements cannot settle the replacement route.
- Prove independent stock or aMule discovery of the new route and measure publication progress alongside ordinary work at 100,000 files. Keep keyword and notes cadence independent.
- Measure whether verified public endpoint changes and a transition to direct reachability justify extending refresh. [aMule #1831](https://github.com/amule-org/amule/pull/1831)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.
