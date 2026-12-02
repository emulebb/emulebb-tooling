---
id: RUST-BUG-225
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/456
title: Select Kad request encryption from the route and negotiated version
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/456. This local document owns the durable engineering specification and evidence.

# RUST-BUG-225 - Select Kad request encryption from the route and negotiated version

A direct published-buddy callback or a known v2–v5 contact can inherit cached
encryption. Stock sends those requests clear and separately allows encryption for
negotiated v6+ traversal.

## Acceptance

Capture direct 0x52 with stale node identity and same-IP key state. Cover v2–v5
ordinary requests with a cached key, and preserve v6+ FINDSOURCE and the
packet-derived reply paths in #444.

## Branch verification

Rust `74f88607` sends the direct callback to the published buddy endpoint in
plaintext even if its address has cached transport metadata. Normal Kad
requests use plaintext for a known v2–v5 destination. A v6+ lookup can
still select the negotiated obfuscation mode. Replies using current packet
evidence use the existing explicit path.

Managed Windows passed 101 transport tests, 166 DHT tests, and six
focused Core callback tests. The transport fixture seeds a key at a
different port on the same IP, confirms clear v2–v5 requests and decodes
the encrypted v6 control. The Core socket fixture observes exact clear
0x52 bytes despite a cached node identity and same-IP key. Native stock
and official aMule qualification remains open.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.
