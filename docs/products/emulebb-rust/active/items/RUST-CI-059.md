---
id: RUST-CI-059
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/433
title: Offload pre-PR Rust builds and validation to GitHub Actions
status: OPEN
priority: Minor
category: ci
labels: [rust, parallel-non-gating]
milestone: post-beta-polish
created: 2026-12-02
source: Operator-requested daytime workstation availability
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/433. This local document owns the engineering specification and evidence.

# RUST-CI-059 - Offload pre-PR Rust builds and validation to GitHub Actions

Use the existing Rust `CI` workflow's manual dispatch to run broad builds
and validation on a pushed topic branch while workstation development
continues. Ordinary topic-branch pushes already run lightweight branch
checks. Use the [local validation schedule](../../../../reference/PM-COORDINATION-POLICY.md#local-validation-schedule)
for the remaining workstation work.

## Acceptance

- Demonstrate manual dispatch before PR creation on a representative code
  checkpoint. Record the exact Rust SHA, pinned Builder, Harness and Tooling
  revisions, run URL, and applicable Windows, Linux, and REST results.
- Document how the agent selects a checkpoint, verifies that the expected
  jobs ran, and reports passes, failures, or superseded results. A newer
  checkpoint requires its own evidence.
- Keep the five-minute daytime target with Windows first and focused WSL
  checks as needed. Reserve overnight workstation time for evidence that
  depends on the local environment, including the Windows catalog
  reproduction and controlled low-memory comparisons.
- Preserve required local pre-PR receipts and ready-PR qualification.
  Keep dispatch agent-managed and retain the existing approvals for PR
  creation and publication.

[#258](https://github.com/emulebb/emulebb-rust/issues/258) owns selective
local checks. [#142](https://github.com/emulebb/emulebb-rust/issues/142)
owns unpublished release-candidate qualification.
