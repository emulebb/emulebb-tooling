---
id: RUST-BUG-231
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/461
title: Require the selected Kad primary filename token in keyword results
status: IN_PROGRESS
priority: Major
category: bug
labels: [bug, rust, parallel-non-gating]
milestone: post-beta-compatibility
created: 2026-12-03
source: Stock eMule 0.72a and Rust protocol audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/461. This local document owns the durable engineering specification and evidence.

# RUST-BUG-231 - Require the selected Kad primary filename token in keyword results

Stock eMule v0.72a requires the primary keyword as a complete filename token before applying restrictive predicates. Rust at 759eb175 reapplies the restrictive predicate alone, which can admit a correlated Train.bin result for rain.

## Acceptance

Cover plain and restrictive responses, Rain.bin versus Train.bin, stock case folding and token delimiters, and a query whose selected primary term differs from its first word. Preserve secondary string matching and legitimate filename variants.

Related to #29 and #380. Use [RUST-CI-031](RUST-CI-031.md) for deterministic
coverage and [RUST-CI-006](RUST-CI-006.md) for current stock and official
aMule qualification. This parallel Client item is outside the Beta 3 release gate.

## Branch verification

Rust `fa4fe9f0` uses the primary term that was hashed for the Kad lookup
to check each result filename. The stock tokenizer applies its frozen case
folding, separators and extension rule before the existing restrictive
expression. Rejected names do not contribute search observations or AICH
votes. A result with usable alternate names remains eligible.

All 128 selected managed Windows Core search tests passed. The fixtures
cover plain and restrictive results, delimiters and case, alternate names,
and a lookup whose primary term differs from the first term. Secondary
expression terms retain their existing substring rules. Native stock
and official aMule qualification remains open under #31.
