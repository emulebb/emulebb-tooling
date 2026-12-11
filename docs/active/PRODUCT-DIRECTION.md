# Product Direction

Status: current organization-wide product direction. Updated 2026-12-08.

This document is the single current lifecycle and direction authority for the
eMuleBB organization. Product-specific scope and engineering detail remain in
the owning product sections.

## Current Focus

`emulebb-rust` is the only active product-development lane. It is the universal
eMule daemon for eD2K and Kad, designed for long-running downloads and seeding
from large libraries on hardware ranging from small ARM systems to desktops
and servers. A browser console and authenticated REST API control the
headless daemon. Nightlies provide packages for Windows, Linux, macOS and
Android, as well as Linux container images. Qualification remains specific to
the source, platform, architecture and deployment that passed.

It is an active beta led by CI-gated nightly prereleases from `main`; users
should choose the newest dated nightly from GitHub Releases. Beta 3 promotion
remains on hold. No implementation or release date is implied by this direction.

eMuleBB Rust, its WebUI, product documentation, and release notes are
English-only. The organization website may localize its homepage and FAQ, but
those pages are not product translations.

The current production phase is the eD2K/Kad Client, `/api/v1` control plane,
and embedded operations console. The delivery focus is reliable unattended
transfers, restart recovery, and large-library operation on constrained systems.
The [Rust roadmap](../products/emulebb-rust/README.md#roadmap) introduces the
future Indexer and Arr phases. [Rust Release Scope](../products/emulebb-rust/RELEASE-SCOPE.md)
owns their gates. Optional distribution channels and additional environments
retain explicit owners and stay outside the phase-advancement gate. This scope
classification does not remove any required CI or selected release check.

## Product Lifecycle

| Repository or product | Lifecycle | Current role |
|---|---|---|
| `emulebb-rust` | Active beta | Universal headless eD2K/Kad daemon; nightly builds are the public testing path |
| `emulebb` (MFC) | Archived | Retained as a diagnostics and parity reference |
| `ed2k-server` | Harness / reference | Deterministic local eD2K server kept close to upstream; not a public service |
| `amule-org/amule` | Reference | Interoperability and protocol-parity input; not an eMuleBB product |
| Build, test, and tooling repositories | Infrastructure | Workspace orchestration, validation, policy, and documentation |
| TrackMuleBB and former product-family experiments | Archived | Historical source and provenance only |

## MFC Archive

Use `emulebb-main` for diagnostics and parity support under the
[MFC agent policy](../products/emulebb-mfc/reference/AGENT-POLICY.md). The frozen
`emulebb-community-baseline` supplies stock-derived comparisons. Product
evolution and public releases belong to Rust. The
[MFC archive](../products/emulebb-mfc/README.md) collects the published releases,
manuals, and frozen contract. MFC's GitHub Nightly and release publisher are disabled.
Run hosted MFC smoke or workspace validation manually when a Rust
compatibility investigation needs it.

Keep `ed2k-server` close to upstream and limit changes to deterministic
harness capability and generic upstreamable fixes.

## Planning Rules

- Project #3, **eMuleBB Roadmap**, contains current GitHub-primary work.
- Rust Beta 3 work and its Client gate take precedence over inactive future
  phases and legacy product proposals.
- Track accepted distribution work and its qualification on
  [Project #3](https://github.com/orgs/emulebb/projects/3) and the
  [distribution roadmap item](../products/emulebb-rust/active/items/RUST-FEAT-157.md).
- MFC diagnostics or parity work becomes active through a current owning issue and
  explicit roadmap placement; the archived MFC Project #2 is provenance only.
- Parked, ownerless, completed, and superseded work is archive material, not an
  active backlog.

Related: [eMuleBB Rust](../products/emulebb-rust/README.md),
[Rust Release Scope](../products/emulebb-rust/RELEASE-SCOPE.md),
[MFC Archive](../products/emulebb-mfc/README.md), and
[Workspace Policy](../WORKSPACE-POLICY.md).
