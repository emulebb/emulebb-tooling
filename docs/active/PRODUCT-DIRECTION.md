# Product Direction

Status: current organization-wide product direction.

This document is the single current lifecycle and direction authority for the
eMuleBB organization. Product-specific scope and engineering detail remain in
the owning product sections.

## Current Focus

`emulebb-rust` is the only active product-development lane. It is the universal
eMule daemon for eD2K and Kad, designed for long-running downloads and seeding
from large libraries on hardware ranging from small ARM systems to desktops
and servers. A browser console and authenticated REST API control the
headless daemon. Stable releases provide packages for Windows, Linux, macOS and
Android, as well as Linux container images. Qualification remains specific to
the source, platform, architecture and deployment that passed.

Use Transmission's role in BitTorrent as the decision rule for this eD2K/Kad
daemon. Prefer improvements that keep transfers progressing unattended,
recover after network or process failures, protect operator data, or reduce
the cost of running on constrained hardware. Keep one headless client with
a small operations console. Desktop presentation features alone do not
justify added services, resource costs or parallel state.

Aim to run on every practical Rust target, from low-memory, single-core
devices to large servers. Preserve the previous Stable package inventory.
Expand where Rust, native dependencies and meaningful build and runtime
checks support it. Distinguish cross-compilation, native execution and
verified installation when reporting platform support.

Choose the latest numbered Stable release on [GitHub Releases](https://github.com/emulebb/emulebb-rust/releases)
for regular use. Dated Nightly builds from `main` are optional prereleases.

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

## Daemon design principles

Protect these properties when changing the Client. Each row gives an
example of evidence to use when the change affects that property.

| Property | Design rule | Evidence to look for |
|---|---|---|
| Independent scheduling | Give each subsystem a way to progress and cancel. Yield after bounded work. | Stall a scan. Check controls and unrelated transfers. |
| Explicit ownership and bounded queues | Assign one owner. Cap items and bytes. Release space on cancellation. | Fill, drain and retry. Reject a late result from an old owner. |
| Transactional persistence | Commit related writes together. Bound each transaction. Upgrade profiles automatically. | Interrupt a batch. Reopen and check all affected rows. |
| Paginated, resource-bounded APIs | Bound request and response bytes, page size and work per call. | Measure first and last pages with a slow reader and concurrent writes. |
| Event-driven execution | Wake on changes, cancellation or deadlines. Coalesce duplicate work. | Measure idle wakeups and race a new event against a worker going to sleep. |
| Single deployable daemon | Minimize dependencies. Package the client, authenticated API and WebUI together. | Check size, startup and RAM on a small host with no side service. |

## Product Lifecycle

| Repository or product | Lifecycle | Current role |
|---|---|---|
| `emulebb-rust` | Active, Stable releases | Universal headless eD2K/Kad daemon with Nightly testing builds |
| `emulebb` (MFC) | Archived | Retained as a diagnostics and parity reference |
| `andrey23127/ed2k-server` | Harness / reference | Official server for deterministic local eD2K tests |
| `amule-org/amule` | Reference | Interoperability and protocol-parity input; not an eMuleBB product |
| Build, test, and tooling repositories | Infrastructure | Workspace orchestration, validation, policy, and documentation |
| TrackMuleBB and former product-family experiments | Archived | Historical source and provenance only |

## MFC Archive

Use `emulebb-main` for diagnostics and parity support under the
[MFC agent policy](../products/emulebb-mfc/reference/AGENT-POLICY.md). The frozen
`emulebb-community-baseline` supplies stock-derived comparisons. Product
evolution and public releases belong to Rust. The
[MFC archive](../history/MFC-ARCHIVE.md) collects the published releases,
manuals, and frozen contract. MFC's GitHub Nightly and release publisher are disabled.
Run hosted MFC smoke or workspace validation manually when a Rust
compatibility investigation needs it.

Use both [official reference sources](../reference/WORKSPACE-OPERATIONS-POLICY.md#managed-repositories)
unchanged. Keep test controls in the harness.

## Planning Rules

- Project #3, **eMuleBB Roadmap**, contains current GitHub-primary work.
- Rust Client work takes precedence over future phases and legacy product proposals.
- Track accepted distribution work and its qualification on
  [Project #3](https://github.com/orgs/emulebb/projects/3) and the
  [distribution roadmap item](https://github.com/emulebb/emulebb-rust/issues/410).
- MFC diagnostics or parity work becomes active through a current owning issue and
  explicit roadmap placement; the archived MFC Project #2 is provenance only.
- Parked, ownerless, completed, and superseded work is archive material, not an
  active backlog.

Related: [eMuleBB Rust](../products/emulebb-rust/README.md),
[Rust Release Scope](../products/emulebb-rust/RELEASE-SCOPE.md),
[MFC Archive](../history/MFC-ARCHIVE.md), and
[Workspace Policy](../WORKSPACE-POLICY.md).
