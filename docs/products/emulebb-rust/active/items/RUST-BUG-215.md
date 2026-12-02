---
id: RUST-BUG-215
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/445
title: Validate Kad bootstrap responders and referred contacts
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/445. This local document owns the durable engineering specification and evidence.

# RUST-BUG-215 - Validate Kad bootstrap responders and referred contacts

Share contact admission rules between bootstrap and lookup, preserve direct responder proof, and reject stale endpoint replacement.

## Acceptance

Cover cold and warm bootstrap, valid and invalid responder identity, current and older contact updates, and the liveness and verification constraints from #436.

Compare stock's initial empty-table referral treatment with the verified
promotion path before changing trust. Assess whether corroborated Kad-only
address evidence can establish the key binding when eD2K and STUN are absent.
Keep the VPN Guard evidence policy under
[RUST-BUG-174](RUST-BUG-174.md).

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
