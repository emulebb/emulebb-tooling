---
id: RUST-FEAT-169
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/497
title: Show connection route and discovery source in Downloads
status: OPEN
priority: Minor
category: feature
labels: []
milestone: post-beta-follow-ups
created: 2026-12-06
source: Official aMule download route evidence review
---

# RUST-FEAT-169 - Show connection route and discovery source in Downloads

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/497.

Show how Rust discovered a source for a download job and which route the
current connection actually used. Present both facts in the existing
Downloads source detail on desktop and phone. aMule supplies the design
reference. [Upstream route evidence](https://github.com/amule-org/amule/pull/2561)

## Acceptance

- Keep discovery evidence per job even when two jobs share a peer. Show
  the admitted connection route with explicit unknown and idle states.
- Verify a failed route, fallback and subsequent successful connection
  while preserving the original discovery provenance.
- Bound work to the existing source page and selected detail. Reuse the
  authenticated REST and WebUI contract on both layouts.

Follow the Search and Queue workflow proof. Use [#432](RUST-REF-027.md)
for contract coordination, [#469](https://github.com/emulebb/emulebb-rust/issues/469)
for source identity, and [#387](RUST-FEAT-155.md) and [#389](RUST-CI-057.md)
for route semantics. Keep this in post-beta Client follow-up scope.
