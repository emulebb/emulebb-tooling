---
id: RUST-BUG-248
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/484
title: Decode incoming eD2K server metadata consistently
status: OPEN
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/484. This local document owns the durable engineering specification and evidence.

# RUST-BUG-248 - Decode incoming eD2K server metadata consistently

Rust gates TCP server identity decoding on the Unicode capability, while current aMule handles valid UTF-8 from servers that omit the flag. Scope this to incoming server metadata. #286 owns the general legacy encoding policy.

## Acceptance

- Accept valid UTF-8 in received server name and description metadata. Preserve the existing legacy decode path when the byte sequence is invalid UTF-8.
- Cover winning pre-login metadata, post-login identity, tagged UDP descriptions and consistency with imported server.met names. Keep the first authoritative negotiation snapshot independent of string decoding.
- Leave the historical untagged UDP field order to #478. [aMule identity decoder](https://github.com/amule-org/amule/blob/80fe3e6e6f45dc7e816c4ed3664a5001d21e4388/src/ServerSocket.cpp#L742)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.
