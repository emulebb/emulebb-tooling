# eMule Workspace Policy

This document is the mandatory policy entrypoint for the
canonical eMuleBB workspace. Read it once before making workspace decisions,
then load only the repo-local `AGENTS.md` and policy annexes selected by
[Task routing](#task-routing). The
[Agent Checklist](reference/AGENT-CHECKLIST.md) is an optional execution and
handoff checklist, not a second mandatory policy read.

## Authority And Startup

Directive precedence is:

1. system and developer instructions from the active session
2. workspace-root `AGENTS.md`
3. this core policy
4. every applicable policy annex
5. repo-local `AGENTS.md` local deltas
6. README, backlog, release, and handoff documents

If two applicable annexes appear to conflict, stop and correct the central
policy rather than choosing one silently.

- Select the project from the operator's wording and paths. If it is ambiguous,
  default to `emulebb-rust`.
- Check `git status --short --branch` only in the active repo and support repos
  that will be read for current-state decisions or edited.
- Read the nearest repo-local `AGENTS.md` after this core. Do not sweep
  `repos`, `workspaces`, or dormant products after the focus is known.
- In a registered workstream, edit the assigned checkout. Canonical paths
  identify owners. Follow [checkout selection](reference/WORKSPACE-OPERATIONS-POLICY.md#parent-coordinated-workstreams)
  for commands and evidence. Keep proposed policy changes in the selected
  Tooling checkout until integration.
- Revalidate backlog and release documents against current `main`, dependency
  pins, and policy before implementation. See [document authority](DOCS-POLICY.md#current-authority).

## Task Routing

After this core and the nearest `AGENTS.md`, read only the matching annexes:

- Rust product, daemon, embedded WebUI, REST, metadata, Cargo, or protocol work:
  [Rust Product Policy](products/emulebb-rust/reference/AGENT-POLICY.md).
- Harness code, baseline/tracing work, local or public live tests, soak/profile
  operation, VPN/bind behavior, or retained live evidence:
  [Harness And Live Policy](reference/HARNESS-LIVE-POLICY.md).
- MFC diagnostics, parity, or supporting C++ builds:
  [MFC Product Policy](products/emulebb-mfc/reference/AGENT-POLICY.md).
- Materialization, topology, shared orchestration, packaging, managed forks,
  storage placement, tool installations, workspace hygiene, documentation,
  policy, normalization, or automation runtime:
  [Workspace Operations Policy](reference/WORKSPACE-OPERATIONS-POLICY.md).
- Commits, pushes, branches, pull requests, merges, cleanup, or release tags:
  [Delivery Policy](reference/DELIVERY-POLICY.md).
- Parent coordination, planning, delegation, or scheduling:
  [PM Coordination Policy](reference/PM-COORDINATION-POLICY.md). Read it before
  assigning work.

A Rust live or soak task requires both the Rust and harness/live annexes.
Generated workspace behavior changes require the operations annex. Stay
within the selected task scope when reading an annex.

## Project Focus

**eMuleBB Rust is the universal eMule daemon.** It is the active product.
One headless eD2K/Kad client owns the queue, transfers and shared files.
The embedded WebUI and authenticated REST API control that same client.
Use Transmission's daemon model for eD2K and Kad. Prioritize reliable
unattended service, low overhead and broad hardware and platform support.
See [Product Direction](active/PRODUCT-DIRECTION.md) for release decisions.

### Protocol references

| Scope | Reference | How to use it |
| --- | --- | --- |
| Stock wire behavior | Stock eMule v0.72a in `repos\emule-stock` | Preserve observable exchanges. Use the frozen community baseline for instrumented comparisons. |
| Client evolution | [Official aMule](https://github.com/amule-org/amule) in `repos\amule` | Follow for shared extensions. Test negotiation and stock fallback. |
| Server behavior | [Rust ed2k-server](https://github.com/andrey23127/ed2k-server) in `repos\ed2k-server` | Track server changes. Use verified builds for eD2K tests. |
| Implementation ideas | [njMule](https://github.com/njMule/njMule) [Ember P2P](https://github.com/untaimed18/Ember-P2P) [eMule Qt](https://github.com/ModderMule/emule-qt) | Code |
| Network design | [eNode-go](https://github.com/ModderMule/eNode-go) [libtorrent](https://github.com/arvidn/libtorrent) | Session and gateway behavior |

The implementation references add no interoperability targets.

Keep reference sources unmodified. Omit the server from Kad-only
tests. If implementations disagree on a stock exchange, follow stock eMule.
Review current commits and issues across the maintained projects
before choosing or adopting upstream work.
The [Rust protocol policy](products/emulebb-rust/reference/PROTOCOL-POLICY.md#reference-clients)
defines the review cadence and required evidence.

### Checkout selection

- For an organization-wide review of eMuleBB repositories or Dependabot,
  use the [product and support inventory](reference/PUBLIC-PRESENCE-CONTRACT.md#repository-scope).
  For release changes, the [Delivery Policy](reference/DELIVERY-POLICY.md#commits-and-branches)
  defines the batch.
- `emulebb rust`, `rust`, or `emulebb-rust` selects
  `repos\emulebb-rust`, including its embedded SPA WebUI. Add
  `repos\emulebb-build-tests` for harness/live/profile work,
  `repos\emulebb-tooling\docs\products\emulebb-rust` for product docs, or
  `repos\emulebb-build` for orchestration only when required.
- MFC diagnostics and parity work uses `workspaces\workspace\app\emulebb-main`
  and the frozen `emulebb-community-baseline` reference. The
  [MFC policy](products/emulebb-mfc/reference/AGENT-POLICY.md) owns that scope.
- For official sources, revisions and builds, follow
  [managed repositories](reference/WORKSPACE-OPERATIONS-POLICY.md#managed-repositories).
- Broad workspace scans are allowed only for an explicitly workspace-wide
  request, unclear dependency topology, required orchestration, or genuinely
  cross-product behavior.

## Workspace And Environment Boundaries

- Canonical sources live only below `EMULEBB_WORKSPACE_ROOT\repos` and
  `EMULEBB_WORKSPACE_ROOT\workspaces`. Maintained docs and scripts express
  paths through `EMULEBB_WORKSPACE_ROOT`, never machine-specific absolute paths.
- The only root entries are `repos`, `workspaces`, generated `AGENTS.md` and
  `workspace.props`. Keep only managed sources, generated contracts and
  approved operator inputs below them. Git ignores grant no storage privileges.
  Keep downloads, caches, logs, test output and temporary directories out of
  the source tree. Standing authorization covers cleanup of verified generated
  files and completed workstreams across all releases. Remove owned scratch
  on exit, including failed runs. Preserve retained evidence and active work.
- Follow the [source hygiene procedure](reference/WORKSPACE-OPERATIONS-POLICY.md#source-hygiene)
  before handoff. The parent runs `python -B -m emule_workspace audit-artifacts`
  in the selected Builder checkout. Resolve owned findings and report uncertain
  ownership. Never discard someone else's work to make the check pass.
- Before storage handoff run `python -B -m emule_workspace health --online`
  in the selected Builder. Follow the [recovery guide](reference/GUIDE-WORKSPACE-RECOVERY.md)
  after sign-in, disk replacement or a clean setup.
- Active build, test, package, profile, release, and runtime output belongs
  below `EMULEBB_WORKSPACE_OUTPUT_ROOT`, which must be outside the source
  workspace. Do not create build output or scratch/lab trees below a repo or
  elsewhere under `EMULEBB_WORKSPACE_ROOT`.
- Use the [registered storage rules](reference/WORKSPACE-OPERATIONS-POLICY.md#registered-storage)
  for offline archives under `EMULEBB_ARCHIVE_ROOT`, pinned Android inputs under
  `EMULEBB_COLD_CACHE_ROOT` and VM lab data. Check the registered volumes before
  moving data. Never choose an arbitrary disk or create a new top-level output
  directory to bypass the inventory.
- The [Harness And Live Policy](reference/HARNESS-LIVE-POLICY.md) owns the
  exception for an explicitly selected, operator-owned diagnostic-soak profile
  outside the output root. Campaign outputs stay under the output root.
- Environment variables are inherited operator state. Agents must not assign,
  repair, shadow, or guess `EMULEBB_WORKSPACE_ROOT`,
  `EMULEBB_WORKSPACE_OUTPUT_ROOT`, `CARGO_TARGET_DIR`, or `X_LOCAL_IP` inline.
  Stop and report a missing or invalid variable when the selected operation
  requires it.
- `repos\emulebb-build` owns materialization and supported build, validation,
  test, live-test, packaging, and release orchestration. Interactive operations
  use `python -B -m emule_workspace` and its single workspace lock. Do not start
  competing orchestration runs.

Detailed layout, environment-knob, setup, and automation rules are in the
[Workspace Operations Policy](reference/WORKSPACE-OPERATIONS-POLICY.md).

## Common Engineering Rules

- Preserve committed behavior and interfaces according to their owning product
  policies. Protocol or other major behavioral changes require explicit
  justification and tracking. Put changes at the earliest layer where they
  are true.
- Before writing custom parsing, encoding, path, filesystem, crypto, protocol,
  date/time, compression, or structured-data logic, look for a standard
  library, platform API, project helper, or pinned dependency.
- Non-obvious defensive fixes need a concise `WHY:` comment naming the failure
  mode, preserved invariant, and why the repair belongs on that path.
- Reusable code needs succinct API documentation where behavior is not obvious;
  trivial private glue may remain undocumented.
- Start each work chunk from a clean worktree in every repository that the
  chunk will modify. If a required repository already has uncommitted files,
  stop and report them instead of layering new work onto the dirty tree.

## Privacy And Artifact Hygiene

These rules bind source, tests, fixtures, docs, comments, commits, issues, and
retained evidence:

- Work and respond in English, including tracked text, diagnostics, logs,
  commits, issues, and pull requests. Deliberate localization resources and
  unchanged upstream text are the exceptions.
- Never commit credentials, cookies, private host/IP values, account data,
  personal information, or machine-specific absolute paths. Use documented
  variables and obvious synthetic placeholders.
- Never commit real movie, series, episode, album, artist, game, or release
  titles. Use neutral names such as `Sample Title` or `Alpha Beta`. Generic
  encoding tags such as `WEBRip`, `x264`, or `1080p` are allowed where
  technically required.
- Scrub operator screenshots, live logs, searches, and captures before they
  enter tracked files or messages.
- Honor repo `.editorconfig` and `.gitattributes`. Active workspace-owned text
  uses LF; do not leave mixed-EOL edits.

## Validation And Documentation

- Every development change gets scoped validation plus the smallest relevant
  build/test set. Broad build-system, dependency, compiler, and integration
  changes require the relevant full matrix.
- Product code changes follow their product annex. Policy/docs-only changes may
  use the documented lighter validation path when they do not alter a build
  contract.
- Keep workspace rules in this policy or its owning annex. Link to those rules
  from repo READMEs and keep repo-local `AGENTS.md` files focused on local rules.
  The [Documentation Policy](DOCS-POLICY.md) owns document placement, issue and
  project authority, and handoff notes.
