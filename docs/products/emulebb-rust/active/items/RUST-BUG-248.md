---
id: RUST-BUG-248
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/484
title: Decode incoming eD2K server metadata consistently
status: IN_PROGRESS
priority: Minor
category: bug
labels: [bug, parallel-non-gating]
milestone: ""
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/484. This local document owns the durable engineering specification and evidence.

# RUST-BUG-248 - Decode incoming eD2K server metadata consistently

TCP server identity now decodes valid UTF-8 ahead of the legacy fallback,
including when the server omits the Unicode flag. Tagged UDP descriptions
and `server.met` names use the same decoding policy. #286 owns the general
legacy encoding policy.

## Acceptance

- Accept valid UTF-8 in received server name and description metadata. Preserve the existing legacy decode path when the byte sequence is invalid UTF-8.
- Cover winning pre-login metadata, post-login identity, tagged UDP descriptions and consistency with imported server.met names. Keep the first authoritative negotiation snapshot independent of string decoding.
- Leave the historical untagged UDP field order to #478. [aMule identity decoder](https://github.com/amule-org/amule/blob/80fe3e6e6f45dc7e816c4ed3664a5001d21e4388/src/ServerSocket.cpp#L742)

## Placement

Parallel Client follow-up outside the Beta 3 release gate.

## Branch verification

Rust `79351f93` passed 21 focused Windows tests. They cover the winning
pre-login identity, post-login UTF-8 name and description, the legacy byte
fallback, tagged UDP, server.met import, and first-advertisement handling.
Live interoperability qualification remains open. The official aMule fix
is present in release 3.2.0 and current master.
[Upstream fix](https://github.com/amule-org/amule/commit/c0788e969)

On 2026-12-07, Rust `d3584c63` passed all eight focused Windows
`server.met` cases. The reader retains the first nonempty decoded name.
The fixtures cover a lossless BOM UTF-8 name followed by its legacy copy,
an empty first tag, and malformed or truncated tag framing. Server-list
bootstrap and user-initiated imports share this reader.
[Rust change](https://github.com/emulebb/emulebb-rust/commit/d3584c63cb0863de768af650788f9b3723c20793)

aMule writes the lossless name first and the legacy copy second. Both aMule
and stock eMule keep the first nonempty name when reading the file.
[aMule writer](https://github.com/amule-org/amule/blob/139409b56ca739d69fab4cf947736431d733ec0d/src/ServerList.cpp#L729) ·
[aMule reader](https://github.com/amule-org/amule/blob/139409b56ca739d69fab4cf947736431d733ec0d/src/Server.cpp#L164) ·
[Stock reader](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Server.cpp#L116)

## Correlate reordered tagged metadata replies

SERVER-04 tracks the shared detached receive boundary with
[RUST-BUG-239](RUST-BUG-239.md). Keep the pending tagged description and its
original deadline until a reply matches the current endpoint, operation,
generation and challenge. A delayed reply from the same endpoint must leave
the current request pending. Exercise an old valid response followed by the
current response, ordinary success, no current response, and replacement
generation. Keep tagged field decoding separate from poll cadence.
[Rust receive path](https://github.com/emulebb/emulebb-rust/blob/d4247e1ecb319124c3c05f3ecd11617f1bfd0a8a/crates/emulebb-ed2k/src/ed2k_server/server_description_poll.rs#L439-L478) · [#471](https://github.com/emulebb/emulebb-rust/issues/471) · [#164](https://github.com/emulebb/emulebb-rust/issues/164)

SERVER-06 keeps historical untagged field order under #478. The live pinned
stock and aMule branches read description first, while the reviewed Rust
decoder and legacy server writer use name first. The modern tagged path
cannot settle the older order. Require an agreed legacy counterpart and
distinct source name and description values before changing interpretation.
[#478](https://github.com/emulebb/emulebb-rust/issues/478)
