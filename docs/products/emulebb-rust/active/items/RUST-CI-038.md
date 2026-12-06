---
id: RUST-CI-038
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/291
title: Report bundled SQLite version in build evidence
status: OPEN
priority: Minor
category: ci
labels: [rust, audit]
milestone: post-beta-follow-ups
created: 2026-11-09
source: Operator-authorized audit reconciliation and Windows/Linux Beta 3 prioritization
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/291. This local document owns the durable engineering specification and evidence.

# RUST-CI-038 - Report bundled SQLite version in build evidence

## Summary

Cargo.lock identifies rusqlite/libsqlite3-sys but not a user-facing SQLite runtime version report. Include the exact bundled SQLite version in safe CI/SBOM evidence and define an update review trigger.

## Release Placement

Parallel follow-up; this item does not block Beta 3.

Priority: Minor. Delivery lane: supply-chain-evidence.

## Current Findings

Static source/spec review; no validation executed.

- `repos/emulebb-rust/Cargo.toml:70`
- `repos/emulebb-rust/tools/ci_environment.py:175`

## Audit Provenance

- `emulebb-rust-prompt_audit_findings_dependencies.md` section sqlite-provenance

## Acceptance Criteria

- [x] Report the SQLite version from the resolved native runtime in fresh build evidence.
- [x] Link advisory review to the normal dependency-update process.

## Dependencies And Coordination

- Parent reserves shared contracts and file ownership before assignment.

## Validation

Add a meaningful regression for the affected behavior. Run scoped required checks and Linux/Windows validation appropriate to the change. Record exact source revisions and evidence; do not claim audit inspection as runtime proof.

## Engineering Evidence

Rust commit `8142d078d1dfa8c645a9c9159f1391e791ac69e0` queries the
SQLite library loaded by each freshly built daemon. Fresh CI emits
`reports/ci-environment/linked-runtime.json` for Debug, Release, and Release
packet diagnostics. Each row contains the build profile, executable basename,
SHA-256, and observed SQLite runtime version. A build using a different SQLite
linkage reports the version that executable actually loads.

The Windows native daemon regression exercised the executable probe and
verified that it did not create the supplied profile directory. Producer
tests covered invalid version data, a changing executable, and receipt
publication.

The Windows Release and Release diagnostics binaries at
`ec6618935d560419f15f73eb9b91cc970d922c6d` both reported SQLite 3.54.1
through the actual probe. The regular executable matched the staged REST
report SHA-256. The fresh-build Python tests also ran under standard-library
`unittest` on Windows and Linux, including receipt validation and the
Windows staging-name fixtures.

During normal dependency updates, compare the previous and new linked SQLite
versions for each shipped build. When the runtime version, `rusqlite`, or
`libsqlite3-sys` changes, review the upstream changes and security advisories
as part of that dependency update.

- [SQLite release history](https://sqlite.org/changes.html)
- [SQLite security advisories](https://sqlite.org/cves.html)
