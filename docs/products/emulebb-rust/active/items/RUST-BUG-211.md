---
id: RUST-BUG-211
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/441
title: Use stock tags and UTF-8 names for eD2K server offers
status: OPEN
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-02
source: Stock eMule 0.72a and official aMule protocol review
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/441. This local document owns the durable engineering specification and evidence.

# RUST-BUG-211 - Use stock tags and UTF-8 names for eD2K server offers

Select the legacy writer for all offer tags when NEWTAGS is absent and preserve stock raw UTF-8 server offer names.

## Acceptance

Compare exact stock offer bytes for independent tag, compression, Unicode and large-file flags. Retain both legacy and negotiated offer pacing.

Use [RUST-CI-031](RUST-CI-031.md) for deterministic coverage and
[RUST-CI-006](RUST-CI-006.md) for stock and current official aMule evidence.
This parallel Client item is outside the Beta 3 release gate.
