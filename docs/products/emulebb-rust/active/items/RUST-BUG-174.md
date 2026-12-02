---
id: RUST-BUG-174
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/276
title: Require authenticated or corroborated public-IP evidence for VPN Guard
status: OPEN
priority: Major
category: bug
labels: [rust, audit]
milestone: post-beta-polish
created: 2026-11-09
source: Operator-authorized audit reconciliation and Windows/Linux Beta 3 prioritization
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/276. This local document owns the durable engineering specification and evidence.

# RUST-BUG-174 - Require authenticated or corroborated public-IP evidence for VPN Guard

## Summary

Plain HTTP is unauthenticated. The startup guard now requires an allowlisted
address from each bound STUN and HTTP probe when public IPv4 CIDRs are configured.
The two addresses may differ when the tunnel uses different TCP and UDP exits.
An unattempted or unavailable leg keeps the guard closed. Native VPN remains
experimental.

## Release Placement

Parallel follow-up; this item does not block Beta 3.

Priority: Major. Delivery lane: vpn-experimental.

## Original Audit Findings

The original audit was based on source inspection.

- `repos/emulebb-rust/crates/emulebb-ed2k/src/public_ip_probe.rs:120`
- `repos/emulebb-rust/crates/emulebb-ed2k/src/public_ip_probe.rs:153`
- `repos/emulebb-rust/crates/emulebb-core/src/vpn_guard.rs:83`
- `repos/emulebb-rust/crates/emulebb-core/src/vpn_guard.rs:118`

## Audit Provenance

- `emulebb-rust-prompt_audit_findings_reachability.md` section 2.1 / 4.1

## Acceptance Criteria

- [x] A forged HTTP answer alone cannot establish a verified configured egress verdict.
- [x] Use authenticated pinned-interface HTTP evidence or corroboration with an independent successful leg; preserve explicit failure classification.
- [ ] Exercise STUN failure plus forged HTTP, disagreeing successes and real allowed evidence without weakening interface binding.

## Dependencies And Coordination

- Parent reserves shared contracts and file ownership before assignment.

## Networking startup checkpoint

The daemon waits for the CIDR verdict before automatic P2P startup. Manual
starts use the same decision. The monitor checks the binding independently of
the external probes and discards a result from an older binding or probe.
Focused Windows tests exercise pending, failure and recovery, both directions
of probe disagreement, and stale completions.
[Startup and verification](https://github.com/emulebb/emulebb-rust/commit/02f5d3604cab18ce1420dad89eae6d3888a01b59)

Runtime revocation must still cover starting and peer-only runtimes. Startup
with a missing adapter must keep local REST available and re-admit the exact
selected route when it becomes usable. Verify forward DNS egress separately
and prove route-loss handling with the existing live harness.

## Validation

Add a meaningful regression for the affected behavior. Run scoped required checks and Linux/Windows validation appropriate to the change. Record exact source revisions and evidence; do not claim audit inspection as runtime proof.
