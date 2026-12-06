---
id: RUST-BUG-242
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/476
title: Give inbound Kad search opcodes independent rate budgets
status: IN_PROGRESS
priority: Major
category: bug
labels: []
milestone: ""
created: 2026-12-03
source: Stock eMule 0.72a protocol audit
---

# RUST-BUG-242 - Give inbound Kad search opcodes independent rate budgets

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/476.

Stock eMule 0.72a gives each inbound keyword, source and notes search
opcode three requests per minute per sender IP. A shared search bucket
let one request family consume another family's allowance.

## Acceptance

- Give each opcode its own budget and preserve tracker population, expiry,
  ban and LAN handling. Keep the aggregate `search_req` diagnostic shape.
- Exercise the admitted requests and the next refusal for each opcode. A
  sender's port change retains the budget, while another sender IP uses its
  own budget.
- Keep correlated response admission under
  [#187](https://github.com/emulebb/emulebb-rust/issues/187),
  tracker population under [#282](https://github.com/emulebb/emulebb-rust/issues/282),
  and outbound pacing under [#395](https://github.com/emulebb/emulebb-rust/issues/395).

## Evidence

The fix is incorporated through the tree-equivalent squash recorded under
[#31](RUST-CI-006.md#retained-protocol-audit-source-reconciliation). On Rust
`fc648818`, all 102 Windows Kad networking tests passed, including mock UDP
ingress and the aggregate diagnostic assertion. The exact staged-daemon
witness and applicable [catalog admission](RUST-CI-031.md) remain open
within the existing Beta 3 stock-parity scope.
