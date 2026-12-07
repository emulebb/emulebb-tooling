---
id: RUST-BUG-171
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/273
title: Reject degenerate server Diffie-Hellman public values
status: DONE
priority: Minor
category: bug
labels: [rust, audit]
milestone: post-beta-compatibility
created: 2026-11-09
source: Operator-authorized audit reconciliation and Windows/Linux Beta 3 prioritization
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/273. This local document owns the durable engineering specification and evidence.

# RUST-BUG-171 - Reject degenerate server Diffie-Hellman public values

## Closure

The server validates the remote fixed-width public value before key derivation.
The regression covers invalid values and both valid boundary values. The
accepted encoding and key derivation for valid exchanges were preserved.

Rust `7ab22a490a0b2516d8e063b34f991b20fcc9d721` landed through PR #408 at
`cdc6410c41b19d42d787b6ed9be4dcbbf69fde17`. The implementation and regression
remain in current main `27d5902a29c125005b27e3b5771d05ce88454a55`. The merged
revision passed CI and optional platform CI. This closeout uses the landed
change and existing regression evidence.
[PR #408](https://github.com/emulebb/emulebb-rust/pull/408) ·
[Main CI](https://github.com/emulebb/emulebb-rust/actions/runs/46212905873) ·
[Optional platform CI](https://github.com/emulebb/emulebb-rust/actions/runs/46212905878) ·
[Recorded regression evidence](https://github.com/emulebb/emulebb-rust/issues/273#issuecomment-7290726623)

The original placement was a parallel protocol-hardening follow-up outside
the Beta 3 gate.

## Audit Provenance

- `FND-0078` from `SRC-0019`, `emulebb-rust-prompt_audit_findings_obfuscation.md` section 2.1.
