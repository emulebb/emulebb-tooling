---
id: RUST-BUG-222
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/453
title: Keep distinct eD2K peers behind shared NAT from banning each other
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Official aMule shared NAT review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/453. This local document owns the durable engineering specification and evidence.

# RUST-BUG-222 - Keep distinct eD2K peers behind shared NAT from banning each other

Two legitimate peers can share one observed IPv4 and advertise the same TCP port while presenting distinct user hashes. Rust can reject the second connection and ban the shared address. Current official aMule addressed this case in amule-org/amule#2486. [Reference](https://github.com/amule-org/amule/pull/2486)

## Acceptance

Exercise separate sockets sharing an observed IP and advertised TCP port. Keep both identities and credit records distinct. Preserve refusal of hash changes on an already bound socket and document the disposition of the cross-reconnect policy in #82.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for native stock and current official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
