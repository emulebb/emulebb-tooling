# emulebb-rust Agent Policy

Read the [Workspace Policy](../../../WORKSPACE-POLICY.md) first. This compact
base is mandatory for `emulebb-rust` product work. Load only the task annexes
selected below.

## Task Routing

- eD2K or Kad wire behavior, packets, tags, capabilities, network identity, or
  interoperability: [Protocol Policy](PROTOCOL-POLICY.md).
- `/api/v1`, REST routes, DTOs, OpenAPI, controllers, or the embedded SPA:
  [API And UI Policy](API-UI-POLICY.md).
- Persisted settings, metadata, database schemas, or profile compatibility:
  [Persistence Policy](PERSISTENCE-POLICY.md).
- Rust source structure, test placement, refactoring, maintainability, or lint
  suppressions: [Rust Code Quality Policy](CODE-QUALITY.md).
- Rust product docs, backlog records, release scope, design docs, or retained
  evidence: [Product Documentation Policy](PRODUCT-DOCS-POLICY.md).
- Live, soak, or profile work: the workspace
  [Harness And Live Policy](../../../reference/HARNESS-LIVE-POLICY.md).

Do not load unrelated Rust annexes merely because the repository is active.

## Product Direction

- [Product Direction](../../../active/PRODUCT-DIRECTION.md) owns release
  channels. [Release Scope](../RELEASE-SCOPE.md#first-stable-release) identifies
  the current profile baseline and package qualification.
- eMuleBB Rust is the universal eMule daemon. One headless eD2K/Kad client
  serves the embedded WebUI and authenticated REST API. Delivery follows Client,
  Indexer and Arr phases. Production stays in Client until the mandatory core
  gate in [Release Scope](../RELEASE-SCOPE.md#client-gate) closes. Explicitly
  classified distribution/environment expansion does not block that phase
  transition solely by remaining open. Follow the standing
  [Delivery Policy](../../../reference/DELIVERY-POLICY.md) for qualification.
- The Rust headless daemon and embedded SPA operations console are the active
  client and UI. A native desktop UI or recreation of the MFC GUI is outside
  scope.
- Stock/community eMule owns wire behavior and externally visible protocol
  state. Maintained eMuleBB MFC owns only explicitly identified non-wire
  defaults, ceilings, and disk/network I/O outcomes. Official aMule leads
  interoperability and direction for shared protocol extensions within the
  scope set in Release Scope. Track the upstream Rust `ed2k-server` for
  server-side behavior and deterministic eD2K tests. The
  [Protocol Policy](PROTOCOL-POLICY.md#reference-clients) covers current
  commits and issues across those projects and the implementation references
  njMule, Ember P2P, eMule Qt, eNode-go and libtorrent. Rust owns the internal
  async design while preserving the required observable outcomes.
- The bounded-monolith target is one daemon and one SQLite database with
  explicit client, indexer, and compatibility domain boundaries. The future
  autonomous indexer and Arr adapters must not introduce parallel client state.
- The [Public Foundation](../design/PUBLIC-FOUNDATION.md) specifies the
  current database, settings, CLI, and REST design. Apply the task-routed
  annexes above when changing that design.
- `policy\rust-client.toml`, its omission registry, and its extension registry
  are the machine-readable authority for platform, behavior authority,
  protocol, long-path, reviewed-omission, and intentional-extension policy.

## Design And Qualification

- Apply the [daemon design principles](../../../active/PRODUCT-DIRECTION.md#daemon-design-principles)
  when implementing and reviewing Client changes. Identify the affected
  owners, bounds, wakeups and failure paths. Verify those properties at
  their shared boundary and record the result in the owning issue.
- Use large libraries, all affected supported platforms, and constrained
  systems as design inputs. For material changes, identify how work grows
  with library size and what bounds memory, CPU, disk I/O and concurrency.
  Prefer indexed, paginated reads, incremental updates, and backpressure
  where they bound the work. Preserve complete traversal and durable data.
- Keep common behavior consistent across supported platforms. Use native path
  and filesystem APIs where platform semantics differ. Verify relevant path,
  filesystem, network or runtime behavior on the affected platforms.
- For changes that can affect scale or resource use, select evidence from the
  [Public Foundation qualification tiers](../design/PUBLIC-FOUNDATION.md#required-proof).
  Exercise the changed path under representative load and compare resource use
  when the decision depends on it. Record physical low-end device evidence
  separately from constrained-container results.

## Source And Output Boundaries

- Every Windows Cargo build, test, or run uses inherited
  `CARGO_TARGET_DIR=%EMULEBB_WORKSPACE_OUTPUT_ROOT%\builds\rust\target`.
  WSL compilation uses its separately derived `target-wsl` directory. Never
  create repo-local build or scratch output.
- The Windows operator runtime uses
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\tools\emulebb-rust\bin\emulebb-rust.exe`.
  Registered validation may use the regular or diagnostics daemon below
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\tools\workstreams\<id>\emulebb-rust\<target>\bin`
  after the Builder verifies its registration, source/material identity and
  ready receipt covering native companions and WebUI bytes. These stages use
  the existing heavy-validation lock and disposable harness profiles. Manual,
  persisted-soak and application allow-list paths retain the operator runtime.
  Cargo target directories remain intermediate caches.
- Test fixtures use the launcher's `EMULEBB_RUST_TEST_SCRATCH` when present.
  Keep standalone workspace fixtures under
  `EMULEBB_WORKSPACE_OUTPUT_ROOT/tmp/emulebb-rust-tests`. Reserve fresh
  directories without pre-deleting a collision. Own sibling locks and
  rollback files inside the same run. The launcher cleans successful runs
  after child processes exit. Preserve failed runs for managed retention.
  Follow the [output policy](../../../reference/WORKSPACE-OPERATIONS-POLICY.md#output-storage).
- Windows long-path support applies only to shared-directory trees, incoming
  delivery, and category output paths. Config, logs, metadata DB, hash-named
  piece stores, and other internal paths remain short-path. Exact classes and
  mechanisms live in `policy\rust-client.toml` and
  `emulebb_ed2k::long_path` module documentation.

Use `repos\emulebb-build` orchestration for supported build and validation
entrypoints.
