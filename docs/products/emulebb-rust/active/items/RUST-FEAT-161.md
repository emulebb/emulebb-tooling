---
id: RUST-FEAT-161
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/431
title: Accept eD2K links with unknown size
status: OPEN
priority: Minor
category: feature
labels: [rust, enhancement]
milestone: client-usability
created: 2026-12-01
source: File identity and link input review
---

# RUST-FEAT-161 - Accept eD2K links with unknown size

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/431. This document owns the engineering specification.

- Accept an empty size field on eD2K file link input, with separators, optional
  AICH root and source hints preserved. Emit standard sized links for export.
- Reuse accepted content size or queue the same durable job for metadata
  discovery. Allow the existing size update where the job size is unknown.
- Align download creation and size updates with the supported download size
  range. Preserve content identity, conflict checks and payload verification.
- Verify browser handoff, fresh-profile restart, later size resolution and
  native REST/OpenAPI conformance.
