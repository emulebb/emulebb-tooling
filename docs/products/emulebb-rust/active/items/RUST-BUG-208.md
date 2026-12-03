---
id: RUST-BUG-208
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/438
title: Use the helper receiver key for Kad TCP firewall checks
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/438. This local document owns the durable engineering specification and evidence.

# RUST-BUG-208 - Use the helper receiver key for Kad TCP firewall checks

Keep locally derived sender proof separate from the receiver key learned from the remote helper.

## Acceptance

Qualify an obfuscated request through the production driver against an independent helper, then correlate its accepted TCP callback. Keep unsupported and unkeyed helper handling bounded.

The driver sends through the current Kad lifecycle and address binding. The
transport derives the sender proof and selects the learned receiver key.
Leave helper eligibility and the threshold of two independent accepted
callbacks unchanged.

The helper should consume the peer's HELLOANSWER before sending the TCP
acknowledgement. This gives the receiver a chance to complete the handshake
and avoids closing over unread HELLO data. The deterministic fixture must
exercise the production driver and listener on the same round.

The focused Windows fixture decoded the request with the helper-derived
receiver key and the separate requester-derived sender key. The listener
then recorded the accepted TCP callback against that helper's reserved
round entry. The fixture uses one helper, so it verifies an accepted
observation without settling an open verdict.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.

## Inbound modern helper role

Validate receiver proof before responding to an inbound modern
`FIREWALLED2_REQ` or attempting its TCP connect-back. Exercise keyed and
unverified requests through production paths in both Rust/aMule directions.
Require the matched TCP connect-back as success evidence. Keep the legacy
requester fallback under [#468](https://github.com/emulebb/emulebb-rust/issues/468).
[aMule receiver proof](https://github.com/amule-org/amule/pull/2536)
