---
id: RUST-CI-055
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/354
title: Qualify Kad checkpoint cadence and import-only lifecycle
status: OPEN
priority: Major
category: ci
labels: [rust]
milestone: post-beta-follow-ups
created: 2026-11-23
source: Public Foundation Round One backlog cutover
---

# RUST-CI-055 - Qualify Kad checkpoint cadence and import-only lifecycle

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/354. Project #3 owns placement.

SQLite owns the bounded Kad routing snapshot, and compatibility met files are import inputs. Existing tests cover changed-state persistence, race handling, and restart. This issue qualifies the periodic and import-only lifecycle end to end.

## Acceptance

- Verify dirty state on the 15-minute cadence and no write for a clean interval.
- Verify stopped and running URL imports commit immediately, then restart with the expected identity and contact fields.
- Verify automatic seed, import, checkpoint and final shutdown never write either compatibility met file.
- In controlled Gluetun, verify that an initialized profile rejoins Kad after
  a daemon restart while its `nodes.dat` source is unavailable. Repeat with
  an empty initialized routing snapshot and confirm the old contacts stay
  cleared. Keep the changed-tunnel and lease evidence with [RUST-BUG-174](RUST-BUG-174.md).

On 2026-12-07, the local native Linux x64 Debian run passed both SQLite cases
with VPN Guard `off` and `block`. The restarted daemon reached the normal
Kad readiness threshold through the isolated peers while the `nodes.dat`
source returned unavailable. Restarting after deliberate fixture contact
and endpoint clears left the initialized routing state empty. Hosted
qualification and the separate checkpoint cadence cases remain open.

Predecessors [#233](https://github.com/emulebb/emulebb-rust/issues/233). [Foundation contract](../../design/PUBLIC-FOUNDATION.md)
