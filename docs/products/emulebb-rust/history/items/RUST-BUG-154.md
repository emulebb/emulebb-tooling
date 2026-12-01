---
id: RUST-BUG-154
workflow: github
github_issue: https://github.com/emulebb/emulebb-rust/issues/221
title: Admit Kad datagrams before learning sender state
status: DONE
priority: Major
category: bug
labels: [rust, kad, protocol, security, state-machine, beta]
product: emulebb-rust
phase: Phase 0
milestone: rust-v0.1.0-beta.3
created: 2026-11-04
source: stock eMule Kad UDP listener audit against Rust receive ordering
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/221. This local document owns the durable engineering contract.

# RUST-BUG-154 - Admit Kad datagrams before learning sender state

## Implementation And Evidence

Kad UDP checks correlation without consuming it, applies ban and flood
admission before learning sender metadata, and then consumes the matching
pending request once. Spoofed replies leave pending requests and the
legitimate sender's flood allowance intact. Source port 53 requires a
nonzero effective verify key.

The fix landed in [PR #225](https://github.com/emulebb/emulebb-rust/pull/225) through [`1bd02678`](https://github.com/emulebb/emulebb-rust/commit/1bd02678) and shipped in the [November 30 nightly from Rust `ab3ba9ae`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae).
The exact-release CI log includes the admission, sender-state, correlation,
spoof, and zero-key regressions. The full workspace suite had also passed
on Windows and Linux GNU amd64 at Rust `c4d064e1005f7446970ca97182aec2783b25a6bd`.
[Release-source CI](https://github.com/emulebb/emulebb-rust/actions/runs/46529953655)

The mixed campaign on Rust `6cb3c52a`, MFC `e8541504`, and Build Tests
`4c3558c2` observed anti-flood drops while both clients continued to answer
the control peer. Both dropped plaintext and encrypted zero-key probes from
source port 53 and answered the nonzero-key probe. Rust tests establish the
pending-request and sender-metadata guarantees independently. The [protocol parity catalog](https://github.com/emulebb/emulebb-build-tests/blob/main/manifests/protocol-parity-catalog.json)
records executable revisions and digests for `kad.ingress.admission` and
`kad.ingress.port53-verify-key` in receipt
`rust-mfc-kad-ingress-20261129t060005z`.

[Issue #221 closure](https://github.com/emulebb/emulebb-rust/issues/221#issuecomment-7307763304)
