# Workspace Operations Policy

Read the [Workspace Policy](../WORKSPACE-POLICY.md) first. This annex is
mandatory for materialization, topology, shared orchestration, packaging,
managed forks, workspace documentation/policy, normalization, and automation
runtime work.

## Layout And Ownership

- `repos\emulebb-tooling` owns shared policy, helper docs, hooks, and static
  audits. `repos\emulebb-build` owns topology, materialization, worktrees,
  dependency pins, build/validation/package/release orchestration, and the
  workspace lock. `repos\emulebb-build-tests` owns shared harness code.
- `workspaces\workspace\deps.json` and `repo-roles.json` are generated
  contracts. Consumers use `workspace.repos`; the deterministic server resolves
  through `workspace.repos.ed2k_server`. Selected repository profiles are
  recorded in both contracts, and non-core repositories are exposed separately
  rather than implied by paths. Consumers do not reconstruct old names or
  establish an independent topology authority.
- The MFC reference worktrees are `emulebb-main`, the diagnostics and parity lane,
  and `emulebb-community-baseline`, the frozen instrumented stock reference, on
  topology-defined branches. `repos\emulebb` is their branch-store anchor.
  MFC source edits are limited to parity and diagnostics support under the
  [MFC agent policy](../products/emulebb-mfc/reference/AGENT-POLICY.md).
  `emulebb-community-tracing-harness` is retired and is not part of active
  topology, materialization, build, or parity-gate workflows.
- Retired pre-rename `eMule*` paths are historical references only.
- Output-root children include `builds`, `logs`, `reports`, `artifacts`,
  `packages`, `release`, `tmp`, `tools`, `cache`, `profiles`, and `archives`.
  Canonical build roots are
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\builds\app`,
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\builds\tests`,
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\builds\amule`,
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\builds\third_party`, and the Rust targets.
  Package-only generated inputs use
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\packages\build`. Runtime tool payloads use
  `tools`, including `tools\amule`. Third-party orchestration prefers
  `builds\third_party`.
- The core persisted-profile diagnostic-soak exception permits an explicitly
  selected operator-owned profile outside the output root. It does not create
  a second workspace output root: orchestration state, manifests, archived
  diagnostic segments, summaries, and promoted evidence remain under the
  configured output root, and generic cleanup never owns the external profile.
- `repos\ed2k-server` is the sole local deterministic ED2K server and an
  upstream-contribution reference. Follow upstream closely, prefer harness-side
  adaptation, and keep server changes minimal, generic, and upstreamable. Its
  candidate stages under `tools\ed2k-server\bin`; retired Go-server providers
  are not selectable workspace infrastructure.

Python topology in `repos\emulebb-build\emule_workspace` is the source of truth.
`python -m emule_workspace validate` fails generated-contract drift. Setup and
sync configure the shared hook and must not overwrite dirty managed work.

## Output Storage

- Track logical file size under `EMULEBB_WORKSPACE_OUTPUT_ROOT` against a
  250 GiB soft cap and measure volume free space against a 150 GiB floor.
  Logical size counts file lengths and can differ from physical usage.
- From the selected Builder checkout, run
  `python -B -m emule_workspace cleanup --profile storage` for a preview. Pass
  `--workstream <workstream-id>` for the registered batch. The parent adds
  `--apply` at batch checkpoints and after merges. Builder holds the workspace
  lock and reclaims eligible scratch only when either threshold is crossed.
- Rust test scratch becomes eligible after 72 hours. Recognized disposable
  payloads from verified successful timestamped harness runs become eligible
  after 7 days. Keep the two newest completed runs per suite, `latest`
  snapshots, manually named runs, and retained evidence. Place a `.retain`
  marker inside a scratch or run tree to hold it. Managed Rust tests discard
  per-run scratch on success and keep failed or interrupted runs for the
  72-hour window. Test logs and result receipts stay in their report locations.
- Automatic cleanup is limited to verified paths inside the output root.
  Preserve active paths, profiles, signing material, releases, archives, and
  build caches. Skip reparse points and unreadable or ambiguous paths.
- Record estimated reclaimable bytes, skipped entries, and measured free
  space before and after cleanup. If the output is still over budget or
  the drive is still below the floor, report the largest remaining folders
  and what they would cost to rebuild. Broader cleanup remains an explicit
  operator action. Automatic retention runs as part of delivery checkpoints.

## Parent-Coordinated Workstreams

- Managed batch and worker checkouts live below
  `EMULEBB_WORKSPACE_ROOT\workspaces\agents\<workstream>\<repo>`. Create only
  the Rust, build, tooling, or build-tests worktrees required by the assignment;
  canonical `repos` checkouts and generated workspace topology remain stable.
- `emulebb-build` owns the persisted `workstream` command lifecycle and local
  registration below `EMULEBB_WORKSPACE_OUTPUT_ROOT\tmp\workstreams`.
  Registration identifies checkout ownership, branches, base revisions, and
  linked issues or pull requests. It is orchestration state, not another
  backlog or authority for issue status.
- The parent owns worktree creation/removal, shared Git administration, file
  reservations, and integration. Git history and repository configuration are
  shared between worktrees even though each has its own index and working tree.
  Parent and worker responsibilities follow the [Delivery Policy](DELIVERY-POLICY.md).
- Workstreams select source checkouts explicitly or through their registered
  checkout identity. Hooks and nested checks must validate the selected source
  set and record its exact revisions. Refuse a required check that cannot honor
  the selected source set rather than checking a different canonical checkout.
- Preserve inherited environment variables, default output paths, and existing
  no-selector command behavior. Heavyweight validation uses the single workspace
  lock. The parent schedules shared build output, staged binaries, profiles,
  ports, packaging, public-network campaigns, and host VPN/routing operations.
- Refuse conflicting or stale registrations and preserve dirty, unpublished,
  or incomplete work. Do not force-remove worktrees, rewrite published history,
  or prune unrelated Git records to repair a workstream.

See [Parallel Workstreams](GUIDE-PARALLEL-WORKSTREAMS.md) for the operator flow.

## Environment And Tooling

- Host orchestration and Git hooks use a private workspace CPython environment.
  The exact stable Python version is owned by `repos/emulebb-build/.python-version`;
  GitHub host jobs use the same pin. Updates change the pin and dependency lock
  together rather than resolving a floating `latest` during validation.
- Run `python -B -m emule_workspace bootstrap-python` from `repos/emulebb-build`
  to install the reviewed manager, managed interpreter, and locked development
  dependencies below `EMULEBB_WORKSPACE_OUTPUT_ROOT/tools` and `cache`.
  An existing Python is only the initial launcher. This operation does not
  modify system Python, global PATH, file associations, or Windows interpreter
  registration. Normal workspace CLI operations select the private environment;
  their Python subprocesses retain that interpreter, including Unix venv links.
  Managed environments also separate reviewed dependency inputs so a workstream
  lock update cannot replace the canonical hook runtime. The development lock
  includes the process sampler and browser harness dependencies.
- Dependency authors explicitly use `bootstrap-python --update-lock` after
  changing the reviewed project requirements. Ordinary setup uses the existing
  lock and refuses stale environments. `--reinstall` replaces only the managed
  interpreter and must run from an external bootstrap Python.

- Never override an already-present `EMULEBB_*` variable. Required
  `EMULEBB_WORKSPACE_ROOT` and `EMULEBB_WORKSPACE_OUTPUT_ROOT` are read exactly;
  the latter remains outside the workspace.
- `EMULEBB_RELEASE_VERSION` selects release orchestration; its default is pinned
  by `emulebb-build`.
- Windows is authoritative for WSL launches from this workspace. Persisted
  Python launchers may translate valid roots and derive a separate
  `builds\rust\target-wsl`, recording the mapping without changing the parent.
- `X_LOCAL_IP` crosses into WSL only for LAN-bound control/probe traffic.
  Loopback-only control planes may omit it.
- Diagnostic, package, VM-lab, and documentation environment knobs remain owned
  by their orchestration modules. Diagnostics use
  `EMULEBB_ENABLE_STARTUP_DIAGNOSTICS`,
  `EMULEBB_ENABLE_PACKET_DIAGNOSTICS`,
  `EMULEBB_ENABLE_UPLOAD_SLOT_DIAGNOSTICS`,
  `EMULEBB_ENABLE_DOWNLOAD_SLOT_DIAGNOSTICS`,
  `EMULEBB_ENABLE_BAD_PEER_DIAGNOSTICS`, and
  `EMULEBB_ENABLE_KAD_DIAGNOSTICS`. Package staging uses
  `EMULEBB_PACKAGE_ROOT_NAME`, `EMULEBB_RELEASE_ASSET_ROOT_NAME`, and
  `EMULEBB_RUNTIME_SCRIPT_PATHS`. The VM lab uses
  `EMULEBB_VM_TEST_PASSWORD`, `EMULEBB_VM_HIDE_ME_SETTINGS_PATH`,
  `EMULEBB_OFFLINE_SOFTWARE`, `EMULEBB_OFFLINE_SYSTEM`, and
  `EMULEBB_OFFLINE_DEFAULT_USER`.
- Toolchain overrides
  (`EMULEBB_VS_PLATFORM_TOOLSET`, `EMULEBB_MSYS2_ROOT`,
  `EMULEBB_CMAKE_GENERATOR`, `EMULEBB_CMAKE_PLATFORM`) are shell/CI diagnostic
  inputs only and require recorded justification for release or CI use.
- `NO_MKDOCS_2_WARNING` may silence the MkDocs upgrade notice.

## Build And Validation

- Interactive build, validation, test, live-test, and packaging commands go
  through `python -m emule_workspace`. Never run competing operations or direct
  MSBuild from app/test worktrees.
- Changes receive scoped validation and the smallest relevant build/test set.
  Toolchain, dependency-pin, build-system, and broad integration changes receive
  the relevant full matrix.
- Routine validate runs build, branch, dependency, documentation-path,
  PowerShell-boundary, entrypoint, warning, localization, English-language, and
  normalization audits. `check-clean-worktree.py` is reserved for CI,
  release-prep, or explicit hygiene work.
- Prefer build-level fixes over third-party source edits when the issue is
  orchestration, toolchain, or warning policy.

## Managed Repositories

- The default `core` profile contains the active Rust product, the MFC seed and
  its two active diagnostic/reference worktrees, their required third-party
  forks, workspace support repos, official aMule, the frozen stock eMule 0.72a
  reference, and the managed eD2K server fork. MFC remains buildable for its
  diagnostics and parity roles.
- Public-presence repositories use an explicit optional profile. Historical
  analysis repositories are not workspace profiles and must not be
  materialized by setup or synchronization. Normal operations must not pull
  archived, stale, paused, or unrelated product-family repositories.
- `stale/*` branches are Git provenance only. Inspect one only when a task names
  the exact historical comparison; do not create a persistent workspace clone
  or worktree for it.
- Build output stays outside source trees. CMake uses out-of-source output below
  the output root, staged tools use `tools\<name>`, and Rust follows the
  [Rust Product Policy](../products/emulebb-rust/reference/AGENT-POLICY.md).
- `repos\ed2k-server` keeps the eMuleBB fork as its integration origin and
  `andrey23127/ed2k-server` as its upstream. At the start of current-source
  qualification, fetch and resolve upstream's default-branch tip. Require that
  exact commit to be an ancestor of the selected fork revision. If it is
  missing, prepare and test a forward merge on a fork topic branch and use the
  reviewed PR workflow after operator approval. Keep fork history and block
  current-source qualification until the selected revision contains the
  resolved upstream tip.
- Local `ed2k-server` code changes are frozen by default. A local patch is
  permitted only when stock upstream demonstrably blocks a current approved
  build, validation, deterministic harness, or interoperability workflow and
  no reasonable fix can live in `emulebb-build`, `emulebb-build-tests`, or
  `emulebb-tooling`. A potential defect, proactive hardening opportunity,
  refactor, dependency refresh, observability improvement, or CI convenience is
  not by itself a workflow blocker.
- An exceptional local server patch requires explicit operator approval and
  must be minimal, generic, upstreamable, covered by focused evidence, tracked
  in an upstream issue or pull request, and paired with an exit condition for
  removing it. Do not add eMuleBB-specific product behavior, provider logic,
  fixtures, workflow policy, or release ownership to the server repository.
- Prefer upstream fixes for server defects and keep temporary compatibility in
  the harness or orchestration layer. Review the fork's CI, packaging, and
  test wiring during upstream integration.
- `repos\amule` is the sole active aMule checkout and follows official
  `amule-org/amule`. Resolve its current default-branch commit at qualification
  preparation, fast-forward only a clean tracking branch, and build `amuled`
  and `amulecmd` from the same exact revision.
- Retire `repos\amule-stable` after clean setup, builds, and live qualification
  pass. Verify the checkout is clean and has no linked worktrees, then move it
  intact to `EMULEBB_WORKSPACE_OUTPUT_ROOT\archives\retired-repos\amule-stable-02db0d7f`.
  Earlier receipts retain their recorded source and executable revisions.
- Stock eMule v0.72a under `repos\emule-stock` is the frozen clean stock source
  authority. `emulebb-community-baseline` is its frozen instrumented MFC
  counterpart; diagnostics may differ, but protocol behavior must remain tied
  to the recorded stock revision.
- Shared tests are extended in `emulebb-build-tests` rather than forked into
  parallel per-client suites.

## Documentation And Backlog

- Active Markdown belongs under `repos\emulebb-tooling\docs`.
  `DOCS-POLICY.md` owns taxonomy, uppercase-slug naming, navigation, and browser
  readability.
- Workspace-wide rules live in the core or routed annexes. Repo READMEs and
  AGENTS point to them rather than copying them.
- GitHub Project #3 and the owning product repo issue own workflow state for
  externally actionable items; local items own durable specifications,
  acceptance criteria, implementation notes, and evidence. Explicitly local,
  historical, exploratory, and provenance-only items are exceptions.
- GitHub Project #3 is `https://github.com/orgs/emulebb/projects/3`. MFC
  `https://github.com/orgs/emulebb/projects/2` and
  `https://github.com/emulebb/emulebb/issues` are archive/provenance by default.
- Historical handoffs stay under `docs\history`. Root state/progress notes are
  disposable after durable conclusions move into docs, history, or issues.

## Files And Automation

- Honor `.editorconfig` and `.gitattributes`, normalize edited tracked files,
  keep active text LF, and do not leave mixed EOL. Use
  `helpers\source-normalizer.py` for uncertain, generated, or bulk edits.
- `hooks\pre-commit` is the shared hook; workspace sync configures
  `core.hooksPath`.
- Shared `hooks\pre-push` runs fast host-only checks before upload.
  Use `python -m emule_workspace local-check --repo <repo-root> --stage push`
  from the build checkout to run them manually on committed changes. Commit
  checks require no unstaged tracked edits; push checks require a clean tree.
  Push checks use independent scratch and no heavy lock, Cargo compilation,
  local platform matrix, WSL or runtime staging. Direct Python test files may
  vary in duration; unmatched owners never expand to an entire Python suite.
  Use `local-check --repo <repo-root> --stage full` for explicit locked full
  validation of all tracked HEAD inputs, including clean main and commits
  already pushed. Exact participating sources must remain clean and unchanged.
  Registered Rust build/REST validation fails before staging unless its selected
  Builder, Rust and Harness support owned runtime bundles. The parent verifies
  applicable GitHub workflow results before merge; Rust also enforces required
  status contexts as described in the Delivery Policy.
  Push non-HEAD refs separately from their checked-out branch. Required tools
  include Python, Go for workflow lint, and the repository's pinned Rust/Node
  tools used by the selected checks. Full Rust validation additionally requires
  cargo-deny and the persisted REST harness dependencies. Missing tools block
  the operation.
- Rust check definitions live in `emulebb-rust/tools/rust_quality_gate.py`;
  `ci-toolchain.json`, `requirements-ci.txt`, and `rust-toolchain.toml` own
  tool pins. Hooks select fast push checks; `--stage full` selects complete
  applicable local validation. Preserve the parent-reviewed GitHub merge gates;
  do not cache prior passes or
  retry unexplained failures into green results. Source-input differences are
  recorded explicitly rather than repairing operator checkouts or environment.
- Repeatable workspace automation is persisted Python in the owning repo.
  Search existing modules first and extend the closest owner before adding a
  file.
- PowerShell is limited to basic interactive inspection/invocation. Persisted
  soak, live, profiling, monitoring, build, package, and support workflows are
  Python. Do not add batch launchers.
- New tracked PowerShell is forbidden except package-owned runtime setup assets
  below
  `repos\emulebb-build\emule_workspace\release_assets\emulebb\scripts\*.ps1`
  and automation examples below
  `repos\emulebb-build\emule_workspace\release_assets\emulebb_automation_examples\automation\*.ps1`.
  Those assets stage under `eMuleBB\scripts` or examples automation, use names
  such as `Start-eMuleBB.ps1` and `Register-Prowlarr.ps1` in `Verb-Noun.ps1`
  form, declare `#Requires -Version 5.1`, and remain Windows PowerShell 5.1
  compatible. New `.cmd` or `.bat` launchers are forbidden.
