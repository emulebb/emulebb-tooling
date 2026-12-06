---
id: RUST-FEAT-167
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/495
title: Complete Overview and sharing operations in the phone WebUI
status: OPEN
priority: Major
category: feature
labels: [rust, enhancement]
milestone: ""
created: 2026-12-06
source: Phone WebUI audit MOB-07 and WORK-0025
---

# RUST-FEAT-167 - Complete Overview and sharing operations in the phone WebUI

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/495.
> Project #3 owns placement.

Deliver after the [unattended seeding witness](RUST-CI-052.md#unattended-seeding-witness)
and combined Search and Queue work. Make Overview the phone landing page, with
Overview, Downloads, Search and More for phone navigation. Share typed requests,
mutation state and authorization with desktop.

## Acceptance

- Complete Overview, Sharing, Library and Uploads on the phone and desktop.
  Preserve deep links, reload, browser history, layout preference, keyboard
  focus and draft state across rotation.
- Show fresh, stale, idle and unavailable observations distinctly. Keep native
  daemon status, cached root scan progress, local publication, independent
  discovery and actual serving separate.
- Support affected-root drill-down, one filtered keyset page at a time, and
  exact file or upload details. Cover root and ignore changes, rescans,
  metadata, tags, bounded sharing batches and upload actions. Verify mixed
  outcomes, request interruption, expiry and retry.
- Scope refresh to the visible workflow. Overview performs no eager library
  sweep, exact library count, full queue walk or broad log read. Measure the
  initial packaged payload and active-view read cost on the 100,000-file
  fixture while verified serving progresses.
- Retain exact Chromium and mobile WebKit coverage and physical iOS Safari
  and Android Chrome receipts at 320 and 390 CSS pixels as applicable. Test
  labels, keyboard, rotation, focus, interrupted reads and supported eD2K
  handoff. Keep [device proof](RUST-FEAT-056.md) and the [native contract](RUST-REF-027.md)
  with their existing owners.

### Workflow acceptance

| Workflow | Required witness |
| --- | --- |
| Overview | Inspect lifecycle, network, scan and serving. Show partial failure, stale observations and idle state independently. Open the affected root or upload. |
| Sharing | Change roots, watching, ignore rules and tag definitions. Queue a scan, see progress, and reopen the affected root. Exercise mount loss and scan recovery, and verify unrelated roots stay intact. |
| Library | Filter and page, then open a known hash for its locations and publication. Edit metadata and tags and run a bounded sharing batch. Retain same-query stale rows and newer drafts. Verify mixed per-file outcomes and ordinary paging without exact counts. |
| Uploads | Page active uploads and waiting peers, open exact file detail, and exercise supported peer and slot controls. Identify current-page scope. If a live row expires, keep feedback tied to its lane and ID. |

At 320 and 390 CSS pixels, exercise distinct long filenames with a common
prefix and confirm users can inspect and act on the intended item. Reuse the
case in the existing Downloads and Search qualification. After a healthy
overview read, interrupt the next refresh and verify that last-good rows
remain identifiable as stale. Check recovery without false removal or
duplicate failure feedback, using the current REST and status surfaces.
[Narrow filename layout](https://github.com/amule-org/amule/pull/2706) ·
[Refresh failure](https://github.com/amule-org/amule/pull/2414) ·
[Repeated refresh failure](https://github.com/amule-org/amule/pull/2416)
