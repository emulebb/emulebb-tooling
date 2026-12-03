---
id: RUST-FEAT-057
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/227
title: Publish portable Linux musl builds for x64 and ARM64
status: DONE
priority: Major
category: feature
labels: [rust, linux, musl, packaging, portability, arm64]
milestone: post-beta-polish
created: 2026-11-04
source: operator-approved universal-platform expansion 2026-11-04
---

# RUST-FEAT-057 - Publish portable Linux musl builds for x64 and ARM64

## Closure

The November 30 nightly from Rust `ab3ba9ae` published static musl daemon
archives for native x64 and ARM64. Each archive has a per-file manifest,
checksums, SBOM, exact build provenance, embedded WebUI, and license and
release-scope documentation. The release asset SHA-256 matches both the
package manifest and the native smoke report on each architecture.
[Published nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae)

## Evidence

- Both Alpine build lanes ran native workspace tests and VPN egress checks.
  The package ELF audits found neither a program interpreter nor a required
  shared library. Each lane passed the non-root package lifecycle.
  [x64 build and lifecycle](https://github.com/emulebb/emulebb-rust/actions/runs/46538480109/job/142271435271)
  · [ARM64 build and lifecycle](https://github.com/emulebb/emulebb-rust/actions/runs/46538480109/job/142271435245)
- Each native smoke used a fresh profile, authenticated REST, served WebUI
  assets and their API endpoints, and a verified 12 MiB local transfer. Restart
  retained the same 9,728,000 verified bytes before resume. The daemon shut
  down cleanly. Rendered browser interaction and minimum GNU distribution
  baselines have separate qualification.
  [x64 smoke](https://github.com/emulebb/emulebb-rust/releases/download/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae/emulebb-rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae-package-smoke-linux-x64-musl.json)
  · [ARM64 smoke](https://github.com/emulebb/emulebb-rust/releases/download/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae/emulebb-rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae-package-smoke-linux-arm64-musl.json)
- Candidate assembly, native asset publication, and the existing native
  package and container lanes passed on the same source revision.
  [Nightly run](https://github.com/emulebb/emulebb-rust/actions/runs/46538480109)

[Issue #227 closure](https://github.com/emulebb/emulebb-rust/issues/227#issuecomment-7310874887)

The [original specification](https://github.com/emulebb/emulebb-tooling/blob/904b0343483d60b1b6ed8e2a88c8d15c505e1cd0/docs/products/emulebb-rust/active/items/RUST-FEAT-057.md)
retains the preceding candidate evidence and distribution scope.
