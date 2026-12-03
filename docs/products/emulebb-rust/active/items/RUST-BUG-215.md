---
id: RUST-BUG-215
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/445
title: Validate Kad bootstrap responders and referred contacts
status: IN_PROGRESS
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

## Branch verification

Rust `78eda151` checks the correlated responder's endpoint, known identity,
version and current key binding before its bootstrap reply can teach routing
or transport metadata. A valid receiver-key proof can verify the responder.
Bootstrap and lookup share the endpoint admission rules. Referrals enter as
unverified dial candidates and cannot refresh or replace existing routes.

Stock assumes cold-table referrals are verified to speed up startup. Rust
keeps the existing requirement for direct verification before referring a
route to other peers. The retained bootstrap-only seed test and the local
swarm both pass with this policy.

Managed Windows passed 166 DHT tests after the final binding-lock change.
The transport suite passed 100 tests. The Core suite passed 776 unit and 36
integration tests, including seven Kad swarm cases. The new socket tests
cover receiver-key proof, filtered and obsolete referrals, a known identity
mismatch, and attempts to move or downgrade an existing route. Native stock
and official aMule qualification remains under RUST-CI-006.

Kad PONG reports an observed UDP port. FIREWALLED_RES can supply an observed
IPv4 address, but the current check counts distinct responders and retains
only the latest address. It does not establish agreement on the address.
The UDP key binding still follows the existing public-IP authority. A
Kad-only address candidate needs an agreement and expiry policy under
RUST-BUG-174 before it can establish a binding.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
