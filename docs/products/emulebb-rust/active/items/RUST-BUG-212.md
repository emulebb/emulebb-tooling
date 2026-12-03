---
id: RUST-BUG-212
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/442
title: Keep canonical eD2K server identity across TCP transports
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/442. This local document owns the durable engineering specification and evidence.

# RUST-BUG-212 - Keep canonical eD2K server identity across TCP transports

Associate login feedback, server metadata, and learned TCP crypt capability with the configured server rather than its physical connection port.

## Acceptance

Prove one directory entry with distinct clear and obfuscated ports, a reconnect using the learned capability, and the applicable source request form.

## Branch verification

Rust `465e3747` uses the configured host and ordinary port as the
directory key and the resolved ordinary endpoint for callback provenance.
The crypt socket address remains available to transport diagnostics.
An accepted obfuscated session supplies the TCP crypt capability even
when IDCHANGE omits the bit. It records the proven port in the existing
server row. A short UDP status without TCP port evidence preserves it.

Managed Windows passed 304 eD2K server tests and 61 Core server tests.
The encrypted socket fixture verifies login feedback, server identity,
and the `OP_GETSOURCES_OBFU` wire request with distinct configured and
dialed ports. The Core fixture verifies one persisted row and projects the
learned port into reconnect configuration. The transport selector exercises
the encrypted first attempt and clear fallback with this evidence. A
native reconnect with stock and official aMule remains pending.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
