---
id: RUST-BUG-247
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/483
title: Answer Kad UDP firewall probes consistently on established peer TCP
status: OPEN
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/483. This local document owns the durable engineering specification and evidence.

# RUST-BUG-247 - Answer Kad UDP firewall probes consistently on established peer TCP

Rust answers OP_FWCHECKUDPREQ on its listener path. Its established download path has no matching handler, and the listener bias check covers routing membership alone. Stock also accounts for an already-active transfer peer. This is separate from the legacy TCP helper requester fallback in #468.

## Acceptance

- Use consistent responder behavior for accepted and established download connections. Account for active upload or download relationships and known Kad contacts when classifying bias.
- Verify fresh and biased requesters in both connection roles, including a session carrying verified file data. Register the focused witness under #164 and peer-role evidence under #31.

## Placement

Parallel Client follow-up outside the Beta 3 release gate.
