---
id: RUST-BUG-243
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/477
title: Match stock Kad contact refresh lifetimes by grade
status: IN_PROGRESS
priority: Major
category: bug
labels: []
milestone: ""
created: 2026-12-03
source: Stock eMule 0.72a protocol audit
---

# RUST-BUG-243 - Match stock Kad contact refresh lifetimes by grade

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/477.

Stock eMule 0.72a refreshes contacts in grades 2, 1 and 0 for 60, 90 and
120 minutes respectively. Using 120 minutes for every grade kept younger
contacts eligible longer than the stock policy.

## Acceptance

- Check the grade boundaries with controlled time and verify expiry at the
  exact deadline for each stock lifetime.
- Exercise a successful refresh on the accepted HELLO path and verify that
  [stale referral protection](https://github.com/emulebb/emulebb-rust/issues/436)
  still applies. Keep MFC weak-contact replacement and Rust's verified
  referral policy as independently owned routing decisions.

## Evidence

The fix is incorporated through the tree-equivalent squash recorded under
[#31](RUST-CI-006.md#retained-protocol-audit-source-reconciliation). On Rust
`fc648818`, all 66 Windows Kad routing tests passed, including the
fixed-clock boundaries and the accepted HELLO deadline assertion. The
exact staged-daemon witness and applicable [catalog admission](RUST-CI-031.md)
remain open within the existing Beta 3 stock-parity scope.
