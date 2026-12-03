---
id: RUST-BUG-229
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/460
title: Exhaust encrypted eD2K servers before automatic plaintext fallback
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule 0.72a and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/460. This local document owns the durable engineering specification and evidence.

# RUST-BUG-229 - Exhaust encrypted eD2K servers before automatic plaintext fallback

Stock eMule v0.72a waits for the encrypted automatic candidate sweep to exhaust before starting plaintext. Rust at 759eb175 can fall back per server and select a plaintext session while another candidate would accept encryption.

## Acceptance

Use two servers. A rejects encryption but accepts plaintext. B accepts encryption. Verify B wins with Safe Connect enabled and disabled. Verify plaintext starts only after encrypted candidates and pending attempts are exhausted. Explicit server selection keeps its same-target fallback. Keep required-encryption and cancellation behavior.

Related to #382, #454 and #457. Use [RUST-CI-031](RUST-CI-031.md) for deterministic
coverage and [RUST-CI-006](RUST-CI-006.md) for current stock and official
aMule qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `8486fc21` uses separate encrypted and plaintext passes when connecting
to any eligible server. Safe Connect permits one candidate at a time and
the normal setting permits two. The plaintext pass starts only after the
encrypted candidates, DNS and pending logins have drained. Requiring
encryption ends the sweep without a plaintext pass. An explicitly selected
server retains its same-target fallback.

All 311 focused managed Windows eD2K server tests passed. Socket fixtures
cover the later encrypted winner with both Safe Connect settings, an
encrypted login waiting for its assignment, plaintext fallback after
exhaustion, directed fallback, and required encryption. Native stock and
official aMule qualification remains open.
