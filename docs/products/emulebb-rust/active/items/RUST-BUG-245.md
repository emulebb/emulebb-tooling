---
id: RUST-BUG-245
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/481
title: Refresh Kad source advertisements after a verified Buddy route change
status: IN_PROGRESS
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: ""
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/481. This local document owns the durable engineering specification and evidence.

# RUST-BUG-245 - Refresh Kad source advertisements after a verified Buddy route change

Rust compares the full verified Buddy UDP endpoint when deciding whether a
source advertisement is due. A port change at the same IPv4 address can
refresh source listings through the existing paced scheduler. #450 owns
endpoint choice and #388 owns publication fairness.

## Acceptance

- Detect a verified Buddy UDP port change at the same IP and make affected source work due through the existing paced scheduler. Keep pending work bounded through repeated changes. Prior-route acknowledgements cannot settle the replacement route.
- Prove independent stock or aMule discovery of the new route and measure publication progress alongside ordinary work at 100,000 files. Keep keyword and notes cadence independent.
- Measure whether verified public endpoint changes and a transition to direct reachability justify extending refresh. [aMule #1831](https://github.com/amule-org/amule/pull/1831)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.

## Source-attempt ownership

Each source publish admission records the selected Buddy endpoint and a
runtime attempt ID. Only the current attempt can update publication status
or roll back the persisted clock. A retired Buddy lease invalidates its
queued outcome before it can record a successful publication.

Restoring a persisted source timestamp starts without an admitted relay
endpoint. The first verified Buddy makes that source due on the regular scan.
Keyword and note intervals remain independent.

Official aMule compares both the current Buddy IP and port against the
previous route. [aMule source](https://github.com/amule-org/amule/blob/f95b28756d01c0b592c4bc15759da1642eb7eb20/src/KnownFile.cpp#L1529)

Rust `d43c0511` passed 50 focused Windows Core checks. They cover
repeated same-address port changes, stale acknowledgements and busy replies,
and an acknowledgement queued before a relay was retired. The replacement
retains its SQLite timestamp and publication state under stale replies.
Independent stock and aMule discovery and the 100,000-file publication
workload remain candidate qualification.
