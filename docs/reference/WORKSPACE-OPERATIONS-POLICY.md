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

Python topology in `repos\emulebb-build\emule_workspace` is the source of truth.
`python -B -m emule_workspace validate` fails generated-contract drift. Setup and
sync configure the shared hook and must not overwrite dirty managed work.

## Source Hygiene

- Keep `EMULEBB_WORKSPACE_ROOT` limited to `repos`, `workspaces`, generated
  `AGENTS.md` and `workspace.props`. Builder owns the root instructions.
  Read the canonical core policy first. When the workstream includes
  Tooling, use its operations annex alongside the selected Builder.
  Change the generator and policy together. Never maintain a local policy fork.
  If instructions drift, compare the live file with the selected Builder's
  `ROOT_AGENTS_CONTENT` before sync. Preserve unexplained edits. Verify the
  integrated Builder and Tooling revisions before regenerating the root with
  canonical sync. An older checkout can overwrite newer instructions.
- Under `repos` allow topology-defined clones, their tracked submodules and
  the `third_party` container. Under `workspaces` keep the named workspace
  with its two generated manifests and managed `app` worktrees, registered
  `agents/<workstream>/<repo>` checkouts and the local VM inventory described
  below. Only documented operator inputs may remain untracked. Builder lists
  the exact exceptions in `emule_workspace/artifact_audit.py`. An ignored
  directory, a previous registration or an empty folder grants no exception.
- Before writing, choose the registered destination. Use a unique run directory
  under `EMULEBB_WORKSPACE_OUTPUT_ROOT/tmp` for scratch. Put logs under
  `logs/<producer>/<run>`. Never leave loose scripts, notes, patches, PID
  files or logs directly under `tmp` or `logs`. Inspect new paths before
  handoff and run `health` after cleaning your own scratch. Run Python with `-B`,
  pytest with `-p no:cacheprovider` and an external, unique `--basetemp`, and
  Ruff with `--no-cache`. Python child processes need their own `-B` or
  `PYTHONDONTWRITEBYTECODE=1` in the launcher's child environment. Verify
  the checkout after invoking tools that import local plugins.
  Builder places pytest under `tmp/local-check/<run-id>/pytest` and records
  outcomes under `reports/local-check/<repo>/<run-id>`. The same ownership
  checks cover `test builder-unit`, `test rust-profile-imports` and
  `test rust-release-package`. Run them
  through the selected Builder to use its pinned Python, including Zstandard
  support. Inspect the printed report directory for the source and test
  evidence. A successful check drops its own scratch after writing the report.
  Held scratch and failed checks follow the retention rules below. Historical
  `reports/builder-unit` and `reports/rust-release-package` evidence stays
  in place. Register a fixture finalizer when a unit test creates a synthetic
  `.retain` marker so the outer successful check can release its scratch.
  Always preserve operator holds.
  Docker image builds inspect the verified packages inside a unique
  `tmp/emulebb-rust-image-<variant>-<run>` context. Release the context on
  success and failure. Keep build diagnostics under `reports/rust-image-build`
  and leave staging directories from other runs alone. Use the local docs
  publishing gate for a private, temporary HTML site. Placement checks reject
  the retired shared pytest directories and the old browser tool directory.
  Keep downloads, package installs, extracted archives,
  screenshots, coverage, fuzz data and site previews under the output root
  except for the [registered storage](#registered-storage) assignments below.
  Give each reusable cache an owner, a version or content key, a way to
  rebuild it and a retirement rule. Keep one authoritative copy of each
  input. Record evidence in the owning report directory before exit.
  Setup logs use `logs/setup/<workspace>` and comparison launchers use
  `tools/compare/<workspace>` there. Optional `--artifacts-seed-root` inputs
  stage under `artifacts/materialize/<workspace>/seeds/<repo>` in output.
  Consumers must select these inputs explicitly. Never add generated files
  to the Git index to hide drift.
- Cleanup is a standing responsibility across releases. The parent may remove
  identified generated output, recoverable caches and completed workstreams
  under these ownership rules without a separate approval or release window.
  A blocked path does not suspend independent cleanup. Use the narrowest
  supported Builder operation, verify the result and record any remaining
  external restrictions. Preserve unknown entries for identification.
- On success, error or cancellation, clean only the scratch owned by that run.
  Preserve Builder's failed-check evidence and any scratch it retains for
  review until the documented maintenance criteria are met.
  Retain required evidence in its approved output location. The parent uses
  Builder's workstream lifecycle from outside the retiring directory. Check
  for unexpected siblings before removal and verify the empty parent is
  gone afterwards. Resolve any reported leftover by its exact path.
  Check registrations and Git worktree records before removing
  an abandoned empty directory. Use nonrecursive removal. Preserve private
  inputs, active work, unknown files, links and Git administration. Report the
  path and owner when known. Never use blanket Git cleanup or recursive source
  deletion. Archive approved recoverable material with verification under
  `EMULEBB_WORKSPACE_OUTPUT_ROOT/archives` before removing the source copy.
- At handoff each worker checks its own changes and ignored paths. The parent
  runs `python -B -m emule_workspace audit-artifacts` from the selected Builder
  after staging intended changes. This check covers workspace boundaries,
  registrations, generated artifacts, ignored and untracked entries, caches
  and empty directories. It checks Git worktree records against their owning
  repositories, including missing, stale or external records. An external
  record grants no authority to visit or prune that path. The check also
  runs in `validate`. Resolve or explicitly
  report each finding. A clean artifact audit does not establish a clean Git
  index. Check Git status separately. Daily storage maintenance journals
  source findings for review and never deletes source files.

## Local build capacity

Batch related integration tests with repeated `--test-target` arguments
on one Builder `test rust-unit --package <name>` command. Use distinct
exact names. Filters and ignored tests stay scoped to one target. This
shares compilation, the source check and scratch ownership. Keep the
workspace lock and the physical disk leases in effect.

Use `health` for current CPU and memory headroom. For Windows Rust unit
tests and Rust dev/full local checks, Builder reduces native Cargo jobs
when available RAM is low. The estimate allows 4 GiB per job after a
6 GiB reserve, with at least one job. These are scheduling estimates.
Windows and WSL share physical RAM. For local WSL Linux packaging and
Android builds, use the smallest of Windows available RAM, WSL available
RAM and Docker memory capacity. Allow up to eight jobs and leave one
logical CPU available when possible. If probing fails, use at most four
jobs within known limits. Hosted jobs and explicit reproducibility runs
keep their existing defaults.

Use a command's `--cargo-jobs` override when supported. It takes priority
over inherited `CARGO_BUILD_JOBS`, which takes priority over automatic
sizing. Keep machine-specific settings out of version control. Avoid
permanent global caps based on a single workload.

## Output Storage

Choose the narrowest command for the job. Run commands from the selected
Builder with `python -B -m emule_workspace`. A preview can write a journal.

| Need | Command | Scope |
| --- | --- | --- |
| Inspect source hygiene | `audit-artifacts` | Reports unexpected source entries without deleting them |
| Clean generated Python bytecode | `cleanup --profile bytecode` | Only recognized Python caches in the selected checkouts |
| Review batch storage pressure | `cleanup --profile storage` | Budget-based output cleanup described below |
| Review registered placement | `storage audit` | Inventory, physical disks, registered directory boundaries and placements |
| Preview scheduled maintenance | `storage daily` | Registered storage only, with independent retention rules |

When a child process leaves Python bytecode in a checkout, correct the
launcher and add a regression check. Pass `-B` to child interpreters as well
as the parent. For a registered batch use
`python -B -m emule_workspace cleanup --profile bytecode --workstream <id> --apply`.
Omit `--apply` to preview. Check Git status and run `audit-artifacts` again.

The default `routine` profile can also select older reports and other test
caches. Review its candidates before applying it. Keep active runs, retained
evidence, links, operator inputs and unrecognized files intact.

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
  Under `tmp/rust-unit` require the producer's `.run.json` marker. A UUID
  directory without that evidence stays for review. Immediately before
  removal, recheck the selected file or directory identity and holds on
  its ancestors through the output root. Skip replacements and late holds.
- The storage profile is limited to verified paths inside the output root.
  Preserve active paths, profiles, signing material, releases, archives, and
  build caches. Skip reparse points and unreadable or ambiguous paths.
  On Windows, measure trailing dots and spaces through the exact native
  path so a normalized sibling cannot be counted twice. A successful
  inventory does not admit those names to cleanup. Tests that create them
  must remove their own fixtures with the exact path helper before generic
  test teardown, including on failure.
- Record estimated reclaimable bytes, skipped entries, and measured free
  space before and after cleanup. If the output is still over budget or
  the drive is still below the floor, report the largest remaining folders
  and what they would cost to rebuild. Broader cleanup remains an explicit
  operator action. Automatic retention runs as part of delivery checkpoints.

### Registered Storage

For local storage maintenance use the selected Builder checkout. The operator
sets the user environment variables and registers the host once in the
[local VM inventory](#local-vm-lab-placement). Keep the optional `storage`
section (`emulebb.storage/1`) and all machine paths outside Git. Hosts without
registered storage can use `cleanup --profile storage` for output-only cleanup.

| Variable | Purpose |
| --- | --- |
| `EMULEBB_WORKSPACE_ROOT` | Managed sources, generated contracts and the private inventory |
| `EMULEBB_WORKSPACE_OUTPUT_ROOT` | Active build output, reports, profiles, tools, packages and scratch |
| `CARGO_TARGET_DIR` | Native target at `EMULEBB_WORKSPACE_OUTPUT_ROOT/builds/rust/target` |
| `EMULEBB_LOCAL_TEST_PROFILE_PATH` | Operator-selected local profile when configured |
| `EMULEBB_MECHANICAL_VOLUME_ROOT` | Operator-selected registered guest volume |
| `EMULEBB_ARCHIVE_ROOT` | Verified archives below `emulebb-archive` on the assigned archive volume |
| `EMULEBB_COLD_CACHE_ROOT` | Pinned Android SDK and guest downloads under `emulebb-cache` on the assigned cache volume |

Bind `environment` to the configured paths above. Match `archiveVolume`
and `cacheVolume` to IDs in `volumes`. Pin the SSD and each registered HDD in
`identities` by mount and volume GUID. Configure `limitsGiB` in ascending order
from `critical` through `aggressive`, `maintenance` and `target`. Only
`maintenance` triggers daily build-cache review. The other thresholds
inform the operator and grant no additional deletion authority. Keep
`reservePercent` at least 10. Record every allowed output child in
`outputChildren`. Keep historical physical roots in `legacy` with their volume
and disposition, and record replay dependencies in `legacyProofs`. The host
must resolve the expected independent disks. Fail on path drift, missing
volumes or conflicting settings. Never substitute an SSD directory, junction
or another HDD. Register a new owner before introducing a storage location.
Use persistent user settings on Windows. Restart existing terminals after
registration. The audit compares persisted paths to the private inventory,
checks inherited values for conflicts and checks registered WSL names, paths
and disk presence. Use native WSL management only for an idle distribution
with exclusive disk access. Never unregister a guest or stop unrelated
distributions to clear a file lock. Keep the registration and disk together.

For registered hosts, Builder acquires the cache disk lease on first use
and keeps it through the command. Only `android-tool-inputs`,
`android-emulator-inputs` and `android-emulator-authoring` belong there.
Keep executable SDK installations, guest state and reports separate from
these downloads. Each reviewed input is addressed by SHA-256. Version 2
receipts resolve paths from `EMULEBB_COLD_CACHE_ROOT`. Unmanaged hosts
and standalone catalog builds retain their output-relative cache receipts.
Builder refuses standalone Android staging on managed hosts. Both assigned
archive and cache directories must exist. Missing inventory with configured
storage variables blocks fallback, including when an older Windows shell
has yet to inherit persisted settings.
Confirm both copies against the reviewed pins before retiring a previous
cache. An unexpected SSD copy fails placement validation.

Run `python -B -m emule_workspace storage audit` before changing placement
and after migration. Workspace validation checks placement on registered
hosts. A clean placement audit checks boundaries. It cannot prove that
every nested file is current or that a task has run. Review the journals under
`EMULEBB_WORKSPACE_OUTPUT_ROOT/reports/storage-maintenance` for the paths,
skips, free-space changes and recovery records. Use the shared workspace
lock, plus the physical volume lease for archive and lab operations.
Maintenance commands preview by default. Add `--apply` only for approved work.
Use direct directories for managed output, lab, cache and archive roots.
Reserve `tmp/workstreams` for registration JSON files and the lifecycle lock.
Only a workstream registered for Rust may own a runtime namespace under
`tools/workstreams/<id>/emulebb-rust`. The audit checks the registration,
target names, stage receipt, file list and sizes. Stage publication and
retirement verify the bytes. Use Builder to retire a stage with its checkout.

Immediate children of `tools`, `cache`, `tmp` and `logs` must be direct
directories except for regular `.retain` markers and Builder's active
command metadata. Never delete a guard to clear a finding. Release tests
must own the parent of the candidate, its sibling locks and rollback notes.
Keep production locks with their release owner. Loose test locks under
`tmp` and the retired shared `cache/tmp` directory fail placement checks.

On hosts with `storage.directoryReview` in the private inventory, `health`
and `validate` reject new or replaced direct directories under `cache`, `logs` and `tmp`
at handoff. Builder excludes recurring scratch and build log families
listed in `storage_review.track`. A removed directory needs no update.
Daily maintenance reports directory changes without deleting them.
The baseline records directory identities only. It grants no ownership,
retirement permission or assurance about contents.

To establish or update the baseline, finish active runs and run `storage audit`.
Review the journal's `directoryChanges` and `directoryIdentities` against
the actual producers. Remove only scratch you own. Investigate unexplained
paths before accepting additions. Run a fresh audit after any changes.
Under the workspace lock, set `storage.directoryReview.journal` to the
completed audit's filename and `storage.directoryReview.sha256` to its
lowercase SHA-256 from `Get-FileHash`. Keep that journal in
`reports/storage-maintenance`. Verify with `health`. Saving health reports
never advances this baseline. If the journal is missing or changed, use the
same review process with a fresh audit.

Builder identifies standard tool families in `storage.SHARED_TOOLS` and
`storage_plan._tool_owner`. Before adding a host-specific tool family, map
its directory name to its purpose in `storage.toolOwners` in the private
inventory. Review its consumers and pins first. A family registration
grants no authority to replace existing files or retire older versions.
Keep each managed Cargo target component direct, including `builds`,
`builds/rust` and `builds/rust/target`. A junction fails preflight even
when the inherited target and the expected path resolve to the same place.

Portable package-helper downloads use
`EMULEBB_WORKSPACE_OUTPUT_ROOT/cache/test-tools-cache`. The optional
`--dependency-cache-root` must name that exact absolute directory.
Explicit executable overrides are read-only inputs. Refresh requires the
archive receipt and matching digest. Keep unknown entries for owner review.
The offline archive mirrors only the approved `reports`, `tmp`, `tools`
and `archives` families. Validation rejects redirects and unexpected families.

- `storage scratch` reclaims verified old Rust and local-check scratch. A
  successful check discards its own scratch after writing the evidence.
  Builder and Rust quality gates allocate one `tmp/rust-unit/<uuid>` per run.
  Pass it to children through `EMULEBB_RUST_TEST_SCRATCH`, `TEMP`, `TMP` and
  `TMPDIR`. Clean up after the subprocess exits so database handles close.
  Standalone Rust fixtures use `tmp/emulebb-rust-tests`. Never put individual
  fixtures directly under `tmp`. WebUI tools own a temporary directory in
  their external build stage and release it on exit.
  Older successful checks require one day and failed checks seven days.
  Preserve uncertain receipts, holds, and unrecognized links.
  Pair each new local check with matching `.artifact.json` records under
  `tmp/local-check/<run>` and `reports/local-check/<repo>/<run>`. Bind the
  producer, workstream, stage, process ID and creation time, unique owner and directory identities
  before writing payloads. Finalize the report first. An interrupted, mismatched
  or still running pair requires inspection. Only recognize bounded pytest
  fixture links within that run. Never follow a junction during cleanup.
  Every new output family needs an owner, registered location, completion
  evidence, retention rule and tested recovery or rebuild path before use.
- `storage snapshots` previews disposable Linux runtime source clones.
  Require a unique matching receipt, a passing result at the same revision
  and seven days without use. Preserve the reports and verify the revision
  is reachable from the selected repository's tracked main or upstream.
  Only a clean, independent, detached clone with the expected origin, refs
  and no additional worktrees may retire. Keep failed, incomplete, held,
  changed, linked or unverified trees. Check external consumers before
  manual retirement. Do not reuse a disposable runtime clone as a worktree.
  Keep a hold on any snapshot needed for investigation or replay.
- `storage build-cache` retires verified Android and Linux cross-target
  caches after 14 idle days or their incremental output after seven.
  Explicit `--cold` also permits an idle hour for an operator-approved
  rebuild. Preserve the native target. Never race a build.
- `storage archive` packs completed transfer, matrix and live suite runs
  after seven days for passes or 30 for failures. Protect the two newest
  completed runs, manually named evidence, latest snapshots and holds.
  Use `--item reports/<suite>/<run>` to narrow the operation. Only
  explicitly selected historical families can move as a whole.
  Read back every member and verify its digest before retiring the source.
  Leave held, shared, encrypted or named-stream inputs in place for review.
  Preserve retention markers regardless of letter case on Windows.
  Replay `storage restore --item reports/<suite>/<run> --apply` to restore
  a verified bundle into a vacant location. Retain the archive.
- Keep only current, referenced tools in active locations. Check all active
  pins, open processes, task bindings, worktree registrations and VM backing
  paths before retiring a version. Confirm its replacement from a fresh
  consumer. Use the tool manager for managed interpreters and shared caches.
  Never select by age alone or use a broad directory purge.
- For reviewed, inactive outputs, stage a closed batch below
  `EMULEBB_WORKSPACE_OUTPUT_ROOT/archives/retired-YYYYMMDD`. For another
  batch that day append a hyphen and eight lowercase hexadecimal digits.
  Check both staging and archive destinations for collisions. Use the exact
  batch name, including any suffix, in both commands below. Journal the
  original relative paths and batch names under `reports/storage-maintenance`.
  Use `storage archive --item archives/retired-YYYYMMDD` after all contents
  have aged seven days. Preview first. Daily maintenance cannot select it.
  Use `storage restore --item archives/retired-YYYYMMDD --apply` to recover
  into staging and consult the journal before returning any file to use.
  Keep credentials, personal backups and active or held inputs out of batches.
- Two retired guest trees also support explicit `storage archive --item`
  and `storage restore --item` operations using
  `tmp/distribution-phase-2-windows-x86` or `tools/android-x86-phase2`.
  Verify there are no external backing references, active processes or
  holds. Daily maintenance never selects these guests. Keep active Android
  SDKs, current guest homes and registered WSL disks out of this procedure.
- `storage consolidate` uses registered file identities for explicit
  same-volume legacy lab renames. Preserve bases, live runtimes and pinned
  replay paths. Review drift before approving another move.
- `storage daily --apply` runs the audit, checks eligible caches under the
  maintenance threshold, retires scratch, reclaims up to 20 verified
  runtime snapshots and archives up to 20 completed runs.
  Schedule as the operator without elevation. Check the task working
  directory at integration and rebind it to the integrated Builder checkout
  before retiring a development workstream. Update the private
  `storage.dailyTask.workingDirectory` after checking the actual task.
  Builder refuses to retire a checkout still referenced by this setting.
  Verify the task account, executable, arguments, working directory and
  last result against a completed journal. After a move, pin change or
  integration, rerun the preview from the new directory before enabling
  writes. Check the next scheduled journal for failures and skipped work.
  Daily tool retirement is limited to an idle superseded uv installation and its
  verified download with a matching historical pin. Recheck all registered
  consumers, ownership, holds and bytes immediately before removal. Keep
  managed interpreters, SDKs, opaque families and unknown versions for their
  producer. Inventory failures block automatic tool retirement.

### Health and recovery

The shared command lock records the local owner and process creation time.
A reused process ID does not keep an interrupted command alive. Preserve
foreign, unreadable or ambiguous records for owner review. Never manually
remove an active lock. Investigate interrupted checks through their paired
receipts and retain the evidence until ownership is established.

Run `python -B -m emule_workspace health --online --save` before storage
handoff. Inspect dirty checkouts, reference stages, pins, disk reserves,
task drift and incomplete check receipts. The offline default uses local
remote-tracking heads. Only an online check can establish current upstream
revisions. Use `refresh-references` from Builder to rebuild stale managed
binaries before interoperability qualification. Review source drift before
syncing. Never reset or edit a reference checkout to satisfy the gate.

Keep task bindings in the private storage inventory under `dailyTask`,
`healthTask` and `upstreamTask`. Rebind every affected action before
retiring its checkout. A successful preview cannot satisfy the daily check.
For scheduled hosts, verify the three bindings as a group. Require one
instance per job, no repeating trigger and no automatic catch-up or retry
for daily writes. Check the actual last scheduler results and the dates of
their evidence. A fresh manual report cannot clear a failed scheduled run.
At sign-in verify the inherited bind address against the persistent user
setting and active adapters. Keep the address out of reports.
When a local profile is configured, bind `operatorProfile` to its environment
key and registered volume with `owner` set to `operator` and `cleanup` set
to false. Check only the directory and its ancestors below the mount.
Follow the [workspace recovery guide](GUIDE-WORKSPACE-RECOVERY.md) for
scheduled actions, sign-in verification and clean-disk restoration.

## Local VM Lab Placement

- The host operator maintains `workspaces/.local/vm-lab/vm-io-volumes.local.json`
  below the workspace root, outside the Git checkouts. It uses schema
  `emulebb.vm-io-volume-inventory/2`. In `volumes`, each stable volume ID has
  an absolute `root` and an `owner`. In `workloads`, each workload selects one
  volume ID. Record approved placement exceptions in the same file.
- Store new local lab installers in `emulebb-lab/media`, sealed guest bases in
  `emulebb-lab/bases`, and run payloads in `emulebb-lab/runs/<run-id>` under
  the assigned external volume. Keep run receipts below the managed output
  root. Register one lease root per physical disk so workloads sharing a disk
  contend for the same lease. Reserve both disks for cross-disk copies.
- Check the inherited default volume against its registered path, identity
  and free-space reserve before using it for a local guest. Local LoongArch
  installation requires a fresh `emulebb-lab/runs/<run-id>` on that disk.
  Only GitHub Actions without a local inventory or mechanical volume may
  place that guest in a private directory under runner output.
- BSD admission, boot and installation resolve `openbsd`, `netbsd`,
  `dragonfly-bsd` or `freebsd` in the local inventory. They check physical
  identity and the free-space reserve on storage-managed hosts. Use
  `emulebb-lab/media/bsd/<target>` and `emulebb-lab/bases/bsd` on that
  volume. Hosts without a local inventory use the inherited guest volume.
  Keep published proof paths and disks referenced by overlays intact until
  replacement chains are verified. A directory rename cannot update an
  absolute QCOW2 backing path.
- Record historical artifacts in `legacyProofs` by proof ID with a `path` and
  a description of the artifact. Historical entries are read references.
  A pinned legacy base may remain a read-only input while its replay depends
  on that location. Keep machine paths and raw operator logs outside GitHub.
- The local Windows x86 Nightly replay resolves the `windows-x86` workload
  before staging. Its assigned disk may differ from the registered
  `EMULEBB_MECHANICAL_VOLUME_ROOT` default. Keep that variable unchanged.
  The launcher, media writer and guest use the same assigned disk and lease.
  From the selected Harness run
  `python -B scripts/qualify-windows-x86-nightly.py --plan-placement` for a
  write-free preview and `--resolve-legacy-proof <id>` to locate old evidence.
  Check the physical identity and reserve when resolving every managed
  workload, including Linux packaging. A placement preview does not boot a VM.
  Extend the same inventory and lease when adopting the placement rule in a
  new local lane.

## Parent-Coordinated Workstreams

- Managed batch and worker checkouts live below
  `EMULEBB_WORKSPACE_ROOT\workspaces\agents\<workstream>\<repo>`. Create only
  the repositories required by the assignment, including public-presence
  repositories only when that profile is installed. Keep canonical `repos`
  checkouts and generated workspace topology stable.
- Start from the canonical policy entrypoint. Read the nearest local rules
  in the assigned checkout. Run checks from the registered Builder companion
  when present. Otherwise use canonical Builder with the workstream selector
  where supported. Run Tooling scripts from the selected Tooling checkout.
  A selector chooses sources for a command. It cannot replace the Python
  module loaded from the invoking checkout.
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
- Run `python -B -m emule_workspace bootstrap-python` from the selected Builder
  to install the reviewed manager, managed interpreter, and locked development
  dependencies below `EMULEBB_WORKSPACE_OUTPUT_ROOT/tools` and `cache`.
  An existing Python is only the initial launcher. This operation does not
  modify system Python, global PATH, file associations, or Windows interpreter
  registration. Normal workspace CLI operations select the private environment;
  their Python subprocesses retain that interpreter, including Unix venv links.
  Managed environments also separate reviewed dependency inputs so a workstream
  lock update cannot replace the canonical hook runtime. The development lock
  includes the process sampler and browser harness dependencies.
  Keep the manager archive, installation, environment receipt and cache
  on direct paths. Preserve uv's shared coordination files under
  `tmp/workspace-python`. A zero-byte lock file does not establish idleness.
- Dependency authors explicitly use `bootstrap-python --update-lock` after
  changing the reviewed project requirements. Ordinary setup uses the existing
  lock and refuses stale environments. `--reinstall` replaces only the managed
  interpreter and must run from an external bootstrap Python.

- The Rust checkout owns `rust-toolchain.toml` and `tools/ci-toolchain.json`.
  Run `python -B -m emule_workspace workstream readiness <workstream-id> --json`
  and inspect `deliveryTools`. Builder verifies Go, Node, npm and cargo-deny
  versions offline. Use the exact native Go toolchain or its verified cached
  selection. Install verified private executables in
  `EMULEBB_WORKSPACE_OUTPUT_ROOT/tools/<tool>/<version>` on Windows or its
  `bin` subdirectory on Unix for `node`, `npm` and `cargo-deny`. Keep npm
  and its package tree together. Builder selects these for child processes.
  Do not install global replacements, commit machine paths or create per-batch
  wrapper directories. Check publisher signatures or reviewed archive hashes
  before installation. The readiness check verifies executable versions.
  Use the locked private Python environment for BSD media work including
  `pycdlib`. Keep older tool versions needed by other active checkouts.

- Local Windows Builder commands default Python Playwright to the WebUI
  cache at `EMULEBB_WORKSPACE_OUTPUT_ROOT/cache/ms-playwright`. Preserve
  explicit browser selections and leave the system browser cache alone.
  For direct provisioning pass `PLAYWRIGHT_BROWSERS_PATH` to the private
  interpreter's child process only. Use each locked package's installer
  and keep its registration in that cache. Python and Node can require
  different Chromium and WebKit revisions. Verify both consumers before
  retiring a browser tree. Do not set a global browser path.

- Follow the [workspace environment boundaries](../WORKSPACE-POLICY.md#workspace-and-environment-boundaries).
  Never override an already-present `EMULEBB_*` variable.
- `EMULEBB_RELEASE_VERSION` selects release orchestration; its default is pinned
  by `emulebb-build`.
- Windows owns the input paths for WSL launches. Persisted Python launchers may
  translate valid roots for the child and derive `builds\rust\target-wsl` under
  the translated output root. Record the mapping and leave the parent
  environment and persisted configuration intact.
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

- Use the [Builder entrypoint](../WORKSPACE-POLICY.md#workspace-and-environment-boundaries)
  for interactive checks, including MSBuild for the app and test worktrees.
- Routine validate runs build, branch, dependency, documentation-path,
  PowerShell-boundary, entrypoint, warning, localization, English-language, and
  normalization audits. Full workspace validation requires the MFC harness.
  Run `python -B -m emule_workspace validate --workstream <id>` from the
  selected Builder. Central audits verify the registration and use each
  participating checkout for its own repository paths. Other repositories,
  generated contracts and app worktrees keep their canonical locations.
  Validation scans source artifacts before and after the checks. Use
  `-B` on Python helpers and propagate bytecode suppression to children.
  A workstream pass applies to the selected inputs. Repeat validation from
  canonical Builder after integration. Record any canonical failures with
  their revisions. Never switch canonical branches to obtain a pass.
  `check-clean-worktree.py` is reserved for CI,
  release-prep, or explicit hygiene work.
- Prefer build-level fixes over third-party source edits when the issue is
  orchestration, toolchain, or warning policy.

## Managed Repositories

- The default `core` profile contains the active Rust product, the MFC seed and
  its two active diagnostic/reference worktrees, their required third-party
  forks, workspace support repos, official aMule, the frozen stock eMule 0.72a
  reference, and the official eD2K server. MFC remains buildable for its
  diagnostics and parity roles.
- Rust uses [official MiniUPnP](https://github.com/miniupnp/miniupnp) in
  `repos\third_party\miniupnp` in both core and Rust-only setups. Keep HEAD
  detached at the MiniUPnPc tag pinned by Builder. The tag commit and HEAD
  must match Builder's revision and the `emulebb-miniupnp` input in Rust's
  `tools/ci-toolchain.json`. Keep `repos\third_party\emulebb-miniupnp` on its
  fork branch for MFC, standalone upnpc packages and replay of fork revisions.
- Public-presence repositories use an explicit optional profile. Historical
  analysis repositories are not workspace profiles and must not be
  materialized by setup or synchronization. Normal operations must not pull
  archived, stale, paused, or unrelated product-family repositories.
- Keep [archived Git history](DELIVERY-POLICY.md#prepare-squashed-pull-requests)
  out of routine fetches. Retrieve an exact archive only for a named comparison,
  recovery or pinned fixture. Keep historical checkouts temporary.
- Build output stays outside source trees. CMake uses out-of-source output below
  the output root, staged tools use `tools\<name>`, and Rust follows the
  [Rust Product Policy](../products/emulebb-rust/reference/AGENT-POLICY.md).
- `repos\ed2k-server` supplies the primary deterministic eD2K server.
  Use `python -B -m emule_workspace build ed2k-server` to build for Linux, using
  WSL on Windows. Keep Cargo output under the workspace output root and stage
  the binary under `tools\ed2k-server\bin`. The
  [server role](../products/ed2k-server/README.md) governs release and production use.
- For the [IPv4 firewall recheck comparison](https://github.com/emulebb/emulebb-rust/issues/730#issuecomment-8311049684)
  Builder may also build [eNode-go](https://github.com/ModderMule/eNode-go)
  in a unique directory under the output root's `tmp`. Use the verified
  upstream revision and its exact enodemeta submodule. Keep the sources
  unmodified. Record the Go toolchain, build options and binary hash, then
  remove the temporary sources, private caches and executable after use.
  Keep the registered Rust server and its results independent.
- Use [andrey23127/ed2k-server](https://github.com/andrey23127/ed2k-server)
  and [amule-org/amule](https://github.com/amule-org/amule) directly as
  the respective origins in workspace setup, builds and CI. Keep both
  checkouts unmodified. Put fixtures and adaptations in the shared harness or
  Builder and report reference implementation defects upstream.
- For each current-source run, fetch each required official default branch
  and select its exact advertised commit. Fail if the origin or revision
  cannot be verified. Build from that commit and use the
  [harness evidence rules](HARNESS-LIVE-POLICY.md#ownership-and-baselines)
  for staged binary reuse and historical replay.
- Check the relevant upstream default branches when starting or resuming
  interoperability work, once per working day during an active batch and
  for each native qualification run. Include the Rust server for server
  scenarios. Fast-forward only clean tracking branches. Leave stock frozen.
  Updating source alone cannot qualify a previously staged executable.
- `repos\amule` is the sole active aMule checkout and follows official
  `amule-org/amule`. Build `amuled` and `amulecmd` from the same selected
  revision and record it with the evidence. Use the
  [Rust protocol policy](../products/emulebb-rust/reference/PROTOCOL-POLICY.md#reference-clients)
  for upstream review and pre-release branch evidence.
- If an existing workspace still has `repos\amule-stable`, retire it after
  setup, builds, and live qualification pass. Verify it is clean and has no
  linked worktrees, then move it intact to
  `EMULEBB_WORKSPACE_OUTPUT_ROOT\archives\retired-repos\amule-stable-02db0d7f`.
  Earlier receipts keep their recorded revisions.
- Stock eMule v0.72a under `repos\emule-stock` is the frozen clean stock source
  authority. `emulebb-community-baseline` is its frozen instrumented MFC
  counterpart; diagnostics may differ, but protocol behavior must remain tied
  to the recorded stock revision.
- Shared tests are extended in `emulebb-build-tests` rather than forked into
  parallel per-client suites.

## Files And Automation

- Use `helpers\source-normalizer.py` for uncertain, generated, or bulk text edits.
- `hooks\pre-commit` is the shared hook; workspace sync configures
  `core.hooksPath`.
- The [Delivery Policy](DELIVERY-POLICY.md#push-and-handoff) owns hook scope and
  local validation stages. Required tools include Python, Go for workflow lint,
  and the pinned Rust and Node tools used by the selected checks. Full Rust
  validation also requires cargo-deny and the persisted REST harness
  dependencies. Missing tools block the operation.
- Rust check definitions live in `emulebb-rust/tools/rust_quality_gate.py`;
  `ci-toolchain.json`, `requirements-ci.txt`, and `rust-toolchain.toml` own
  tool pins. Record source-input differences explicitly and preserve operator
  checkouts and environment.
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
