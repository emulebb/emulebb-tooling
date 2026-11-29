---
id: RUST-FEAT-156
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/409
title: Evaluate verified release discovery and opt-in updates
status: OPEN
priority: Minor
category: feature
labels: [rust, distribution-expansion]
milestone: ""
created: 2026-11-29
source: Community feedback in emulebb-rust issue 236
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/409. Project #3 owns placement.

# RUST-FEAT-156 - Evaluate verified release discovery and opt-in updates

The [original report](https://github.com/emulebb/emulebb-rust/issues/236)
describes intermittent access to GitHub Releases and proposes eD2K links,
background downloads, and optional unattended installation. This assessment
owns the optional distribution work.

## Scope

- Evaluate a release index with eD2K links for exact published package bytes,
  indexed by version, platform, and architecture. Authenticate the release
  metadata and verify the package checksum before installation. Include an
  eMule collection only if it helps readers find the right package and guides.
- Evaluate update notification and explicit download independently of
  installation. Package managers own updates for managed installs. See
  [Scoop #324](https://github.com/emulebb/emulebb-rust/issues/324).
- Gate unattended installation on supported profile compatibility and proven
  rollback. Evaluate an opt-in Python companion for portable installs with
  graceful shutdown, staged replacement of the daemon and WebUI, startup
  verification, and recovery after interruption. Preserve the old profile if
  the next release requires a fresh one.

Any new channel or installer requires maintainer review before implementation.
