---
id: RUST-BUG-223
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/454
title: Preserve an established eD2K server session on zero IDCHANGE
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a, official aMule, and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/454. This local document owns the durable engineering specification and evidence.

# RUST-BUG-223 - Preserve an established eD2K server session on zero IDCHANGE

A zero ID is a pending-login event. After login, dropping the assignment on zero
also leaves the socket without the already-cleared login deadline.

## Acceptance

Cover initial zero then timeout, initial zero then valid assignment, and established
login then zero followed by correlated server work. Keep the valid assignment and
reachability in the established case. Related to #76 and #382.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for current stock and official aMule
qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `2991a0a1` retains the accepted identity and public IP on a late zero ID.
It applies supplied capability flags and retains the current flags if the frame
omits them. Initial zero still leaves the login deadline active.

All 306 managed Windows eD2K server tests passed. The new socket fixture sends
a valid assignment, late zero frames with and without flags, and a status
frame. It checks the retained state and completes a correlated keyword search
on that same connection. The initial-zero timeout and initial-zero followed
by a valid assignment remain covered. Native stock and aMule qualification
remains open.

## One-shot login roles

The persistent login fixture already covers initial zero. Keyword search,
source lookup and targeted callback also need a zero-to-valid sequence on the
same connection. Require exactly one dispatched request per role. Repeated
zero frames must respect the original login deadline and cancellation.

## One-shot branch verification

Rust `8e5ab8a7` shares a single pending-login path for one-shot keyword,
source lookup and targeted callback sessions. A zero ID leaves the existing
socket waiting within the original connect deadline. Cancellation interrupts
negotiation and the pending socket read. Accepting a valid ID allows exactly
one role request, and later ID frames cannot dispatch it again.

All 313 focused managed Windows eD2K server tests passed. The three role
fixtures exercise zero followed by a valid ID on the same socket and a
duplicate assignment after dispatch. Separate fixtures cover deadline expiry
under repeated zeros and cancellation while waiting. Native stock and
official aMule qualification remains open under #31.
