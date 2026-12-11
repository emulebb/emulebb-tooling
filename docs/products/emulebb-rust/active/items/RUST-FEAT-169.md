---
id: RUST-FEAT-169
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/497
title: Show connection route and discovery source in Downloads
status: IN_PROGRESS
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

## Discovery checkpoint

Rust `06ba2f12` uses schema 137 to store the first known discovery mechanism
on each job's source row. Later endpoint and callback information can update the source while
its discovery record stays fixed. The source list and detail expose the
required nullable `discoverySource` field. Desktop and phone display it
through the same paged source resource.

The aMule design change is on official master after release 3.2.0.
[Upstream merge](https://github.com/amule-org/amule/commit/aeaa01cfbe2c717bf21e7e249620815e1d071213)

Thirteen focused Windows tests, TypeScript checking, and the OpenAPI enum
check passed. The SQLite reopen case covers a shared peer with distinct
origins on two jobs and a later route update.

## Live route checkpoint

Rust `b44e0344` adds the required `connectionRoute` field to the
existing Downloads source resource alongside `discoverySource`.
Both WebUI layouts show the route held by the admitted session for the
exact job and remembered source.
A socket shared across files retains its connection route while the active
source row follows the file being used. Pending or retired work reads as
`idle`. A session whose dispatch evidence is missing or ambiguous reads as
`unknown`. eD2K callbacks through the server share one route value across
TCP and UDP dispatch.

The local Windows run passed 134 eD2K tests and the REST serialization
fixture. The socket fixture checks the server callback route after a file
switch. The ownership test checks that closing an older session preserves
the replacement route. TypeScript and the OpenAPI enum check passed.

End-to-end qualification of a failed route followed by a successful fallback
with unchanged discovery provenance remains open.
