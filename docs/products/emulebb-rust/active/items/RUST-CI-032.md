---
id: RUST-CI-032
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/258
title: Add dependency-aware early Rust checks without weakening pre-push coverage
status: IN_PROGRESS
priority: Major
category: ci
labels: [rust, ci, tests, workflow]
milestone: post-beta-follow-ups
created: 2026-11-07
source: Operator-approved local and GitHub CI parity follow-up
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/258. This local document is retained as the durable engineering spec and evidence record.

# RUST-CI-032 - Add dependency-aware early Rust checks without weakening pre-push coverage

## Current Developer-Feedback Scope

This item owns dependency-aware selective developer checks, not the hosted
Clippy/WebUI preflight delivered under [#323 / RUST-CI-048](https://github.com/emulebb/emulebb-tooling/blob/main/docs/products/emulebb-rust/history/items/RUST-CI-048.md).
Keep both outcomes and their evidence distinct. Major priority and the existing
milestone remain owned by GitHub; neither item silently weakens qualification.

Preserve complete applicable hooks, explicit full-local validation and required
hosted checks under the [Delivery Policy](../../../../reference/DELIVERY-POLICY.md).
Partial developer feedback cannot claim a full pass. The parent coordinates
integration batches; this item creates no scheduler, queue, cache/capacity
program or additional machine. Beta 3 promotion and APK/signing remain held;
separate nightly authorization follows the current PM mandate.

## Summary

Add faster developer feedback before complete applicable qualification. Reuse the
canonical Rust check definitions and Cargo's dependency metadata to select
changed workspace crates and their dependants. This is follow-up backlog work;
current delivery keeps complete applicable pre-push and hosted validation.

## Affected-package developer checks

Run through the managed Builder worktree.

```powershell
python -B -m emule_workspace test rust-unit --workstream distribution-phase-2 --affected-since origin/main
```

The comparison includes committed differences from the supplied ref, staged
and unstaged changes, and non-ignored untracked paths. It selects the changed
packages and their transitive dependants from Cargo's declared workspace
dependencies. Shared build inputs, explicit feature selection, and uncertain
ownership use the workspace Rust test set. An empty change set reports that
no tests ran. The mode reports partial developer feedback and uses the
existing workspace lock and scratch directory.

Builder `e96a6bb` passed 136 focused Python cases and the CLI help and flag
conflict checks. A representative change in `emulebb-kad-proto` selected 11
of 18 packages from the locked Cargo workspace graph. Full same-revision
qualification remains open.

For a focused Rust library fixture, use the explicit Cargo target selector
added by Builder `bc56082`.

```powershell
python -B -m emule_workspace test rust-unit --workstream distribution-phase-4 --package emulebb-core --lib --filter library_metadata
```

This mode compiles and runs library unit tests. The default test command
continues to use all applicable targets. Twenty focused Builder checks
and the CLI help smoke passed.

Builder `f09c406` fails an explicit filter when no selected executable
reports a match. It streams one Cargo invocation and counts matches across
its executables, including ignored tests. A wrong filter can no longer
produce a successful zero-test checkpoint. All 165 focused Python checks
passed. The registered Windows runner accepted a real Core fixture and
rejected a deliberately unmatched filter with the diagnostic.

Builder `9f8e219` accepts repeated `--package` options for one Cargo build,
scratch directory and filter result.

```powershell
python -B -m emule_workspace test rust-unit --workstream distribution-phase-4 --package emulebb-core --package emulebb-rest --lib --filter shared_file_ignore
```

All 290 focused Builder Python checks passed. This Windows invocation built
both libraries in 2 minutes 19 seconds and passed one Core and two REST cases.

### Static OpenAPI validation

Build Tests `2932550d` shares a bounded, content-keyed parser between the
route and response checks. Each caller gets an independent document so
mutation cannot make later checks pass against stale data. On 2026-12-07,
275 focused Python cases passed, and the full static route, metadata, and
schema check ran in 1.07 seconds on the local Windows workstream. This run
covered the contract description for eD2K file-link part hashes.

### WebUI unit feedback

The managed Builder can run the locked TypeScript and jsdom unit checks.

```powershell
python -B -m emule_workspace test rust-webui --workstream distribution-phase-2 --unit-only
```

Builder `09ee641` delegates to the Rust runner in `19c29b91`, using its
own staged source directory and the pinned Python, Node and npm versions.
Twelve runner checks and six Builder checks passed. The Windows run passed
TypeScript and 135 WebUI unit cases when qualifying the Settings session
fix. The default WebUI lane continues to run the full Playwright suite
and produce the browser bundle.

## Acceptance Criteria

- [x] An explicit developer check mode validates changed crates and affected
      workspace dependants using the existing orchestration and workspace lock.
- [ ] Shared manifests, lockfiles, toolchains, build scripts, feature selection,
      and uncertain change ownership expand to the full relevant validation set.
- [x] Package selection has regression coverage for cross-crate changes and
      dependency changes; unknown inputs cannot silently omit checks.
- [ ] Complete applicable pre-push and required GitHub coverage remains intact, including
      doctests, diagnostics, observed-egress tests, UI, and REST conformance.
- [ ] Reports distinguish partial developer feedback from complete validation.
      No prior-pass receipts or automatic retries hide failures.
- [ ] Evaluate an alternative runner such as nextest only with demonstrated
      benefit and equivalent coverage, including explicit doctest execution and
      resource-sharing test serialization. Adoption is a separate decision.

## Constraints And Validation

Use supported feature combinations rather than blanket `--all-features`;
`egress-audit` remains test-only. Keep generated output external and operator
environment unchanged. Validate representative dependent-crate changes and the
complete gate on the same source revision before claiming equivalent coverage.

### Standalone fuzz dependency evidence

On 2026-12-06 the registry marked the standalone fuzz workspace's
`pin-project-lite` 0.2.17 as yanked. Rust `89866fb6` updated only
`fuzz/Cargo.lock` to the unyanked 0.2.19 already resolved by the main
workspace. Locked metadata, the standalone Cargo Deny advisory check and
normal branch checks passed. The hosted parser campaign has its own proof.
Keep standalone lock coverage explicit when selecting affected checks.

Broader Rust structure and runtime safety work remains in RUST-REF-005 and
RUST-REF-006; deterministic protocol test quality remains in RUST-CI-031.

### Local WebUI npm selection

Builder `fccd4c88` selects the npm version declared by the Rust
toolchain for the WebUI child process. It checks the existing managed
launcher when the session's executable has a different version.

Seven focused Builder unit checks passed. A Windows run with npm 12.2.3
on the session PATH selected npm 11.20.0 for the lane. TypeScript and
139 WebUI unit checks passed.
