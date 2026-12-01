---
id: RUST-REF-026
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/430
title: Consolidate accepted content identity and download lifecycle storage
status: OPEN
priority: Major
category: refactor
labels: [rust]
milestone: rust-v0.1.0-beta.3
created: 2026-12-01
source: Whole-schema review
---

# RUST-REF-026 - Consolidate accepted content identity and download lifecycle storage

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/430. This document owns the engineering specification.

- Store the accepted eD2K hash, size, AICH root and root provenance in
  `known_files`. Leave network claims and provisional job size with their
  respective owners. Accepted size and AICH root are immutable once present.
- Attach durable whole-payload verification to `known_file_id`. Keep scoped
  AICH proof for download verification and local serving and recovery. Keep
  the durable receipt for each delivered or cancelled job, with the original
  job ID, even after the execution row is deleted.
- Distinguish whole-payload verification, verified delivery, and job
  finalization. Search uses the delivery receipt, duplicate admission uses
  verified content, and native download `completedAt` uses job finalization.
- Store peer credits by the mandatory eD2K user hash with byte counters,
  timestamps and the first verified secure-ident key.
- Validate with fresh profiles. Keep native REST, OpenAPI, and settings
  representations stable. Verify metadata identity and lifecycle behavior,
  eD2K transfer and peer credits, and native REST contract conformance.
