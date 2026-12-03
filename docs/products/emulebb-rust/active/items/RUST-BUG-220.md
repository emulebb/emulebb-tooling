---
id: RUST-BUG-220
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/451
title: Honor disabled obfuscation on inbound eD2K peer TCP
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and Rust parity review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/451. This local document owns the durable engineering specification and evidence.

# RUST-BUG-220 - Honor disabled obfuscation on inbound eD2K peer TCP

Rust advertises obfuscation as disabled but the listening TCP transport can still negotiate an incoming RC4 handshake using the local user hash. Stock disables recognition of the encrypted prefix with that setting. [Reference](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/EncryptedStreamSocket.cpp#L116)

## Acceptance

Clear HELLO succeeds in both settings. With the setting disabled the same encrypted attempt gets no negotiation response. With it enabled a stock peer completes the handshake and HELLO. Keep the peer UDP and server UDP decisions independent. Related to #443.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native stock and current official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `9caffd64` checks the listener's advertised crypt support before
recognizing an incoming obfuscation prefix. With obfuscation off, the
listener closes without sending negotiation bytes. Clear peer TCP remains
available in both settings. Peer UDP and server UDP use their existing
independent policies.

The Windows run passed all 377 selected eD2K TCP tests. The socket fixture
sends the same stock-shaped opening in both settings and proves disabled
silence, enabled encrypted HELLO, and clear HELLO after each attempt.
Native stock eMule and official aMule verification remains open under #31.
