---
id: RUST-BUG-247
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/483
title: Answer Kad UDP firewall probes consistently on established peer TCP
status: IN_PROGRESS
priority: Minor
category: bug
labels: [parallel-non-gating]
milestone: ""
created: 2026-12-03
source: Stock eMule and official aMule protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/483. This local document owns the durable engineering specification and evidence.

# RUST-BUG-247 - Answer Kad UDP firewall probes consistently on established peer TCP

The listener, established download session and dedicated outbound helper
share the Kad UDP firewall responder. Its replies mark a known Kad
contact or an established transfer relationship as biased. This is the
responder path. #468 covers the legacy TCP helper requester fallback.

## Acceptance

- Use consistent responder behavior for accepted and established download connections. Account for active upload or download relationships and known Kad contacts when classifying bias.
- Verify fresh and biased requesters in both connection roles, including a session carrying verified file data. Register the focused witness under #164 and peer-role evidence under #31.

## Placement

Parallel Client follow-up outside the Beta 3 release gate.

## Responder scope

The responder uses the requester's IPv4 socket address and each distinct advertised
UDP port. It applies the announced sender key to each destination. UDP
send failures stay local to the probe, so the established TCP transfer can
continue. Official aMule also marks existing transfer or routing relationships
as biased. [Official aMule source](https://github.com/amule-org/amule/blob/f95b28756d01c0b592c4bc15759da1642eb7eb20/src/BaseClient.cpp#L5944)

## Branch evidence

Rust `835f097c` passed three focused Windows checks. A fresh peer
received successful replies on both advertised ports. The same listener
connection received biased replies after joining the upload queue. An
established downloader received biased replies and completed its verified
payload. A zero internal port still produces no reply. The staged
peer-role witness remains under #31 and #164.

### Ticket-bound callbacks during metadata negotiation

Rust `87e3341c` uses the established firewall reply helper after HELLO
when a ticket-bound inbound callback is temporarily owned by the metadata
reader. The local Windows fixture checks a biased reply, then completes
metadata on the same TCP connection. The established-download fixture also
passed. This is loopback protocol evidence. Provider and packaged-daemon
reachability runs remain open.

### One-shot receiver key

Rust `74aea271` captures the announced receiver key once for both advertised
ports under the current public IPv4 binding. A zero announcement uses
plaintext. Both responses leave the cached peer key intact. Three focused
Windows eD2K cases passed, including a keyed reply and a zero-key reply on
each advertised port.
