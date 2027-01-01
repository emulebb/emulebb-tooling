# Delivery Policy

Read the [Workspace Policy](../WORKSPACE-POLICY.md) first. This annex is
mandatory only for work that creates commits, pushes changes, manages branches
or pull requests, merges work, cleans delivery state, or creates release tags.

Use `glab` for GitLab. Use the GitHub connector first and `gh` when the
connector lacks the required operation or evidence. Keep the persisted
dispatch and monitoring scripts for workflow gates.

## Commits And Branches

The active batch repositories are `emulebb-rust`, `emulebb-build`,
`emulebb-build-tests`, `emulebb-tooling`, `emulebb-pages`, and
`emulebb-org-profile`. Include the repositories that need changes.

- Every managed-repo commit represents one coherent outcome. Stage explicit
  paths; never use `git add -A` or `git add .` in a mixed tree, bundle unrelated
  existing edits, or push WIP/debug commits.
- Default to one active batch with one development branch and one substantial
  PR per affected repository. Use the same development branch name across the
  batch. Continue combining bug fixes, features, WebUI changes, and refactors
  until the operator calls for a PR. Topic branches use `feature/<topic>`,
  `fix/<topic>`, or `chore/<topic>`. Never use `stale/*` as an active target
  without an explicit historical-comparison request.
- Parallel contributors normally feed the same batch. The PM may start an
  additional workstream when an urgent fix needs independent delivery, an
  independent outcome needs separate dependencies and qualification on a
  different schedule, or a blocked batch would hold up ready work that can be
  validated and landed separately.
  Follow the [PM Coordination Policy](PM-COORDINATION-POLICY.md#parallel-workstream-exceptions)
  before creating its branches. Each workstream still has one branch per
  affected repository and one writer per checkout.
- Workers own their assigned edits and focused verification. The parent owns
  scope, integration, shared Git operations, cross-repository dependencies,
  validation, PRs, merge order, and cleanup. Workers coordinate before changing
  reserved files, shared contracts, manifests, schemas, or lockfiles. A worker
  contribution is ready for parent review; only the parent reports integration
  and delivery as complete.
- The parent integrates reviewed contributions and pushes clean, tested
  checkpoints. The [PM Coordination Policy](PM-COORDINATION-POLICY.md#batches-and-integration)
  owns selection, file reservations and scheduling.
- If `main` advances and the operator authorizes rebasing a published integration
  branch, the parent retains a recovery ref and commit authorship, pushes with
  an exact-head lease, and refreshes applicable checks.
- Keep development on the batch's existing topic branches, committing and
  pushing validated checkpoints even above 100 commits. The cap applies only
  to [branches submitted for PRs](#prepare-squashed-pull-requests).
- Use managed isolated checkouts as described in
  [Parallel Workstreams](GUIDE-PARALLEL-WORKSTREAMS.md). Do not switch another
  worker's branch, edit its checkout, change shared Git configuration, prune
  shared worktree records, or independently merge or remove a workstream.
- Treat the end of every coherent work chunk as a mandatory commit boundary.
  During complex work, also create granular commits at independently
  reviewable, validated intermediate checkpoints; do not accumulate the whole
  task into one final commit.
- Feature, bug, refactor, and CI backlog commits include their stable item id.
  Create release tags only after proof and explicit operator authorization
  for the selected release. The [current mandate](PM-COORDINATION-POLICY.md#current-operator-mandate)
  records any release-specific authorization given in advance.

## Pull Requests And Completion

<a id="emulebb-rust"></a>
<a id="release-evidence"></a>

- Before opening a PR, check the author's open PRs against the same target.
  For approved parallel Rust batches, record the reason on each affected PR
  and apply the maintainer-controlled `parallel-approved` label to each. Keep
  required CI and reviews. The Rust single-active-PR gate retains its existing
  bot exemptions.
- Present the pushed checkpoint, per-repo commit counts, verification, and
  blockers for operator review. When the operator explicitly calls for a PR,
  the parent [prepares the squashed branches](#prepare-squashed-pull-requests)
  and opens one PR per affected repository with changes. The same approval
  authorizes merges after required checks and reviews pass.
  Report missing proof and known failures at the checkpoint. Draft PRs also
  require batch approval and the applicable local release proof.
- The parent reviews [delivery lessons](PM-COORDINATION-POLICY.md#delivery-lessons)
  after PR checks and reviews, after merge, and at final batch closure.
- A checkpoint is complete when its scoped local validation passes, its
  granular commits are pushed, and the worktree is clean. Sessions and tasks
  may end at this checkpoint while the same workstream branch remains active.
  Report it as a pushed checkpoint, not delivered work. Do not open a pull
  request or delete the branch merely because a session or coherent slice ends.
- A batch is delivered only when its full
  delivery lifecycle is finished: commit and push granular checkpoints, archive
  the topic history, submit the squashed branch to `main`, resolve required
  checks and reviews, merge providers before consumers, reconcile dependency pins, verify
  the resulting main revisions and required checks, and remove integrated
  delivery state. For a Rust release batch, retain the full unpublished Stable
  rehearsal for the resulting Rust main SHA. Diagnose and
  retry recoverable failures. A post-merge source fix that needs another PR goes
  through follow-up batch approval. Release publication and tags retain their
  separate authorization. For a managed checkout, the parent verifies the
  merged result, removes the clean worktree and its integrated branch, and
  reconciles the registration. This cleanup is already authorized for each
  release. Verify the remote recovery ref and matching initial tree before
  retiring a development branch replaced by a squash. Account for later
  commits and preserve branches still used as build or upgrade inputs.
  Do not switch a shared canonical checkout to finish a worker's lifecycle.
  For a conventional topic checkout, delete the source branch remotely and
  locally, fetch with pruning, return to `main`, fast-forward it, and verify a
  clean worktree. An explicitly active workstream branch may remain between
  checkpoints; it is not a dangling or stale branch.
- Use the repository's permitted merge method. Preserve review and dependency
  fixes added after the initial squash when merging. Managed upstream forks
  follow their own integration rules.
- At PR intake, confirm the permitted merge method, required contexts, and
  exact cross-repository prerequisites before starting expensive validation.
- Before expensive CI or release qualification, verify the immutable revisions
  and artifact digests used by the actual downstream checkouts, reusable
  workflows, and commands. Confirm their working directories and required
  inputs in the hosted layout. For recurring input failures, reproduce the
  failure in a compile-free preflight and run it before the build matrix.
  For Rust revisions with the `ci-contracts` lane, use Tooling's
  `python scripts/gh-actions-status.py --dispatch-ci ci-contracts --ref <branch> --source-sha <full-sha>`
  to check workflow policy, REST pins and release wiring in isolation. The
  shared preflight already runs it before Clippy. Avoid a second dispatch
  when the same revision is covered. Package bytes, guest behavior and the
  full Stable rehearsal still require their own evidence.
- To exercise Stable profile upgrades locally on Windows x64, run the following
  from the selected Builder with clean, registered inputs and a numbered Cargo
  version. Both commands hold the workspace lock. The first builds a fresh
  local ZIP, replacing the selected regular runtime stage. The second checks
  its Stable identity and exact source before downloading the verified
  historical fixture. It requires every stock and MFC import case to pass.
  Keep the generated package local. The hosted Stable rehearsal independently
  verifies the ZIP produced from the selected release source.

  ```powershell
  python -B -m emule_workspace package-emulebb-rust --stable-rehearsal --workstream <id>
  python -B -m emule_workspace test rust-profile-imports --workstream <id>
  ```

- For Linux and Windows native jobs and dependent REST checks, use
  `python scripts/gh-actions-status.py --dispatch-ci native --ref <branch> --source-sha <full-sha>`.
  For optional platforms, replace `--dispatch-ci native` with
  `--dispatch-platforms <lane>` (`full`, `macos`, `android` or `macos-shutdown`).
  Use `native` and `macos` together to measure the six native dependency
  caches. Monitor the verified run IDs from the dispatch receipts.
- To measure native CI cache changes, use
  `python scripts/gh-actions-status.py --run <id> --native-cache-report --snapshot reports/<name>.json`
  after each completed CI or optional platform run. Keep the verified
  dispatch receipts with those reports to identify the requested lane.
  Compare a cold run and its repeat offline with
  `python scripts/gh-actions-status.py --compare-native-caches reports/cold.json reports/repeat.json`.
  Both inputs and any optional `--snapshot` live under the output root.
  Use two successful first attempts on the same branch, SHA, workflow and
  lane. The helper checks the executed jobs and requires each earlier native
  job to finish before its repeat starts. Deltas are repeat minus cold in
  seconds. Keep queue, execution, build and cache times separate. Cargo
  message counts measure logged activity and may count one crate across
  multiple profiles. Check the resolved target, transferred bytes and full
  or partial restore in both reports. An `uploaded` result records a
  completed transfer. A later hit confirms reuse without identifying which
  run produced the cache.
- Check [cache visibility](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching#restrictions-for-accessing-a-cache)
  before dispatching a warm-up run. A cache on a sibling development branch
  cannot warm a PR targeting `main`. Keep native PR caches read-only and Stable
  builds independent of development caches. Let the trusted merge build
  populate the default branch. Compare queue, build and test times before
  adding runners.
  When a superseded branch consumes needed capacity, verify its remote
  archive and completed runs first. Retire only its disposable dependency
  caches by exact ID. Recheck the ref, key and last access against the
  inventory before removal. Preserve source, artifacts and evidence.
- Before opening a Rust PR, including a draft, that changes release inputs,
  packaging, validators, the packaged WebUI, or release harness behavior, run Builder's
  `python -B -m emule_workspace check-rust-release-inputs --rust-sha <proposed-sha>`
  locally for the selected workstream. Keep the receipt with the exact Rust,
  Builder, Harness, and OpenAPI identities. Run additional local tests when
  they answer a specific risk in the change.
- For a Rust release proposal and every pinned companion, including drafts,
  open the approved PR through Builder's `python -B -m emule_workspace create-release-pr`
  in the registered workstream. Pass the approved target head with
  `--approved-head`, the proposed Rust SHA with `--rust-sha`, and the original
  `--receipt`. The command verifies the release inputs and checks the pushed
  heads and current bases immediately before creating the PR.
  Use `verify-rust-release-inputs --for-pr` to check evidence without opening a
  PR or `check-rust-release-inputs --plan-only` to see required evidence.
  Fetch the base before verifying. A changed base, checker, or policy requires
  a fresh receipt. Use `--windows-smoke` or `--linux-proof` to reverify retained
  package and runtime bytes against the current pins. Rebuild affected proof
  when the selected source, inputs, or artifact bytes change.
- Apply the same preflight to every companion, even if a draft consumer
  already exists. Commit and push the referenced inputs in dependency order.
  If Harness checks a Rust API before Rust can pin that Harness, first commit
  the Rust API. Pin that revision and matching OpenAPI in Harness, then pin
  that Harness in the Rust proposal. Push the referenced Rust API before
  starting the Harness workflow that checks it. Verify the Git
  objects selected by CI, including upgrade fixtures, in the local push
  check. A sibling checkout can contain newer code than the CI pins.
  Run the combined plan and receipt check before opening the companion.
  If `EMULEBB_BUILD_REF` names a proposed Builder commit, the signed
  image from current main cannot prove that commit. From that exact
  Builder checkout run `build-local-prepared-linux-image --workstream <id>
  --builder-sha <full-sha>`. For the proposal pass the resulting
  `--local-prepared-image-receipt <image.json>` to
  `check-rust-release-inputs` with the same coordinated inputs as the plan.
  Keep the local image loaded through verification and PR creation.
  This receipt covers the unpublished proposal only. Hosted release checks
  require the selected workflow revision to be reachable from Builder main.
  A proposed pin cannot satisfy that check. Do not rerun a blocked consumer
  against the same unmerged inputs. After the provider merge, verify
  the attested image for the merged Builder SHA, pin it in Rust and repeat
  the input check without the local override before the full rehearsal.
  Refresh both after any provider merge. If a check was missed, hold all
  remaining merges, record the gap and verify the actual integrated inputs.
  Later checks establish current readiness only.
- For release-impacting work, the parent must verify one successful full
  unpublished candidate on the ready Rust PR before merging it. Merge
  providers first, bind the actual Builder main SHA and prepared image
  attestation, and refresh the local preflight when the Rust head changes.
  Once exact-head source checks are green, dispatch the Release workflow on
  the approved PR branch with `stable_rehearsal=true`, `platform_profile=full`,
  the exact candidate SHA in `ref`, and the signed LoongArch64 media inputs
  below. The branch builds the Windows 10 x86 ZIP on a GitHub-hosted runner.
  Verify the run before merging with
  `scripts/gh-actions-status.py --repo emulebb/emulebb-rust --run <run-id> --candidate-pr <pr-number>`.
  Review the sealed inventory and continuity receipts. A changed head needs
  new qualification. Keep the candidate run link with the PR evidence.
  Running or publishing Nightly is optional. When Stable already exercises
  the same Android guests, follow their jobs in that run. Start a separate
  Nightly only for a distinct diagnostic or delivery need. Keep the same-run
  package and upgrade checks. Investigate early failures while healthy
  builds continue.
- OpenBSD ARM64 uses GitHub hosting on a PR by default. For an approved
  full Stable rehearsal, a repository administrator may instead select a
  separate single-job runner in `rust-rehearsal-openbsd-arm64`. Restrict
  the group to the Rust repository and the exact merged Builder revision of
  `rust-openbsd-install.yml`. Review the ready PR and set the Rust Actions
  variable `EMULEBB_OPENBSD_ARM64_REHEARSAL` to
  `refs/heads/<topic>@<full-commit-sha>` before dispatch. The caller, branch
  head, workflow input and sealed source must match. Keep the runner isolated
  from release credentials and shared build caches. Clear the variable after
  admission and confirm deregistration after the job.
- When updating only the allowed Builder workflow, record the group's
  repository ID and current restrictions first. Keep the group idle and
  omit `visibility` from the [workflow pin update](https://docs.github.com/en/rest/actions/self-hosted-runner-groups#update-a-self-hosted-runner-group-for-an-organization).
  Resending `selected` can clear the repository list. Read back the group
  and its repositories separately. Verify the exact workflow pin and the
  single unchanged Rust repository ID before registering a worker. If
  the list is empty, restore only that verified selection and check again.
  Stop on other drift. Keep repository and workflow restrictions in force.
- Before dispatch with a dedicated runner, run
  `python scripts/gh-actions-status.py --preflight-openbsd-arm64 release --builder-sha <full-sha>`
  for `main` or use `--preflight-openbsd-arm64 rehearsal` for a PR. Supply the
  reviewed Builder workflow pin. This read-only check verifies merge ancestry,
  group restrictions and idle capacity. It requires organization runner read
  access and does not reserve a runner.
- For either dedicated OpenBSD ARM64 runner, add
  `--openbsd-arm64-runner-id <runner-id>` to the run check. Supply the
  registered runner ID, not the group ID. Use `--candidate-pr` only for a
  branch rehearsal. The check verifies the assignment against the expected
  group and follows reused successes to the original job in the same run.
  Check the guest capacity and sealed package evidence separately.
- Rehearse the numbered Stable release from `main` after integration so the
  dedicated Windows 10 x86 runner can qualify its exact package. The dedicated
  OpenBSD ARM64 release runner is also restricted to `main`. The Rust
  Actions variable `EMULEBB_OPENBSD_ARM64_SELF_HOSTED=true` selects it
  for both rehearsal and publication on `main`. Pass `loongarch_iso_sha256`
  and `loongarch_checksums_sha256` as workflow inputs for the signed Debian
  installer. When using retained Builder media, also pass
  `loongarch_media_run_id`, `loongarch_media_artifact_id`, and
  `loongarch_media_artifact_digest` for the same unexpired media-intake artifact.
  Keep the same media inputs for rehearsal and publication. A signed weekly
  image can still contain modules for the wrong installer kernel. To check
  new media before starting the matrix, use Builder's
  `rust-distribution-candidates.yml` with `gnu_port_preflight=loongarch64`,
  `release_version=unused`, the pinned `loongarch_harness_sha` and the ISO
  and checksum file hashes. Leave `loongarch_source_sha` empty. If the kernel and
  modules disagree, select matching signed media and start a new rehearsal.
  Retrying failed jobs preserves the original inputs.
- From the selected Windows Builder, run
  `python -B -m emule_workspace.windows_x86_runner --workstream <id> --check`
  before the main rehearsal. This checks local media, placement and idle
  state without taking a disk lease. Verify on GitHub that runner 1020
  belongs to `rust-release-x86`, is idle and is restricted to the Rust
  repository's `release.yml` on `main`. Once the approved run requests
  that worker, repeat the command with `--once` in place of `--check`.
  The listener holds the workspace lock. The job acquires its own disk
  lease. Confirm the job used runner 1020 and passed the guest checks.
  Listener exit alone cannot establish that result.
- Choose the publication path before the full rehearsal on merged `main`.
  Both paths require explicit publication approval, current main checks, the
  ready PR rehearsal above and all same-run platform qualifications. Record
  the exact source and provider revisions, artifact digests and workflow link.
  The publishing workflow and numbered tag must select the same main commit.
  For either path, [reconcile the issue evidence](BACKLOG-PROCESS.md#validation)
  and run `python -B scripts/github-roadmap-check.py --require-no-open-bugs`
  immediately before creating the Stable tag. Resolve and verify any new
  defect on main. Repeat affected qualifications when the source changes.
  - To rehearse and then publish the identical sealed bytes in one run, first
    verify that only approved maintainers can create the numbered tag. Dispatch
    Release on `main` with `publish_stable=rust-vX.Y.Z`, `await_stable_tag=true`,
    `platform_profile=full` and the exact SHA in `ref`. Leave `stable_rehearsal`
    off. The tag must be absent. Keep the approved media and port selection.
    Check the unpublished result with
    `python -B scripts/gh-actions-status.py --repo emulebb/emulebb-rust --run <id> --staged-main <sha> --until-terminal`
    and the dedicated runner ID when applicable. Confirm the wait is still
    active, download the exact run's sealed candidate and verify the archive,
    manifest and inventory including continuity with the last Stable release.
    Recheck the main ref and run attempt immediately before approval.
    Only after these checks pass may the authorized operator or delegated
    release owner create an annotated tag at that SHA. Use these three lines
    for its message, substituting the exact release, run and lowercase digests.

    ```text
    Approve rust-vX.Y.Z from emulebb/emulebb-rust run <id>
    Source <40-character main SHA>
    Candidate SHA-256 <64-character sealed candidate manifest SHA-256>
    ```

    The read-only hold expires after two hours. If the source, approval or
    inventory differs, stop and investigate. Never move an existing tag.
    Check that the same run publishes the approved manifest and verify the
    public bytes. A successful hold check proves only the unpublished stage.
  - For a separate unpublished rehearsal, use `stable_rehearsal=true`,
    `platform_profile=full` and the exact main SHA. Leave `publish_stable`
    empty and `await_stable_tag` off. After qualification and approval, tag
    that main commit. Dispatch Release on main with the existing tag in
    `publish_stable`, the same exact SHA in `ref` and the same media and
    ports. This path rebuilds and qualifies every package before publication.
- For a separately requested full local release check, require the complete native package and runtime
  inventory and both OCI variants with their native CPU evidence. The portable
  GNU and musl pair is scoped to its tested CPU. Use `--android-shell-dir` to
  admit both Android native shell archives with their compile and ELF proofs.
  For a proposed Builder revision, use `build-local-prepared-linux-image` on
  each native Linux CPU. Pass its original `--local-prepared-image-receipt` to
  `qualify-rust-linux-release-packages-local` and retain both image receipts and
  package execution receipts for assembly. These prove local execution of the
  exact proposed revision. Production requires the attestation for the actual
  Builder main SHA and image digest.
  Use
  `qualify-rust-android-apk-local` on native AMD64 Docker with KVM for the signed
  APK and its same-source x86_64 peer. Admit all seven local guest reports
  (API 31–37) through `check-rust-release-inputs --apk-runtime-report`.
  The universal APK release workflow requires ten runtime reports (API 28–37).
  Stable also requires a signed profile upgrade on API 34.
  For an unpublished candidate
  signed with a separate certificate, pass its independently selected fingerprint
  as `--local-apk-signer-sha256` to both commands. Keep production signing bound
  to the release workflow's certificate. For a full release check,
  verify the proposed assembly and rendered download inventory against these
  exact artifacts.
  Builder's `replay-rust-nightly` can reproduce an earlier attempt. Its receipt
  proves that attempt's inputs. The local verifier's `--require-full-candidate`
  option checks full local evidence when that lane is explicitly requested.
- Before final handoff, audit open pull requests plus local and remote
  non-default branches in every touched repository. Preserve the explicitly
  active workstream branch. Merge only approved batches and delete branches
  that are integrated or superseded. Check consumers pinned to older workflow
  revisions before removing a named input branch. Retain it until the callers
  can fetch the verified archive. If required external state makes a
  merge impossible, the work remains incomplete: leave a pull request with the
  exact blocker recorded and do not report the task as complete until a later
  continuation merges it and performs the cleanup above.
- Monitor GitHub Actions with the persisted compact poller from the tooling
  checkout: `python scripts/gh-actions-status.py --pr <number>`. It emits only
  state changes and final or failed names and URLs, and it checks both pull
  request checks and exact-head workflow runs so workflow-definition failures
  with no jobs are not hidden. After merging, monitor a distinct merge SHA with
  `python scripts/gh-actions-status.py --commit <sha> --repo <owner/repo>`.
  For a manual dispatch, rerun, or another workflow run sharing a commit with
  older failures, monitor only that run with
  `python scripts/gh-actions-status.py --run <run-id> --repo <owner/repo>`.
  The poller prints failed checks and workflow links immediately and keeps
  watching visible pending siblings. Use `--fail-fast` to end the wait on
  a failed PR check, commit workflow or actionable job in the selected run.
  Exiting the poller leaves the hosted work active.
  Run monitoring reports the current attempt, elapsed time, job transitions,
  and failed steps with job links. Use `--snapshot reports/<name>.json` to
  persist compact state under the inherited output root. The snapshot includes
  job queue and execution times and distinguishes actual reruns from reused
  jobs. A failed job can appear in `replayRequirements` before the attempt
  finishes. Inspect its evidence immediately and keep healthy siblings running.
  A job can fail with a step still marked active. The monitor and Rust
  readiness report show `hosted-runner-communication-loss` only when GitHub
  confirms the disconnect on that job and no step records a failure.
  Check which proofs reached artifact storage. A successful runtime step
  alone cannot qualify the package. This diagnosis keeps the job failed
  and leaves retry eligibility unchanged.
  After completion, recheck the source and attempt. Add
  `--ref <branch> --source-sha <full-sha>` to
  `--run <id> --attempt <n> --retry-job <job-id>` for same-repository
  pushes, PRs and manual Rust `ci.yml` or `optional-platforms.yml` runs.
  Check the run ID and workflow against the original manual dispatch receipt.
  The helper rechecks the live branch or the open PR's head and base.
  Use `--with-port-package` only for a confirmed
  package and its dependents. One producer rerun covers its whole group.
  Resolve ambiguous producers before acting. Read the new attempt before
  choosing another retry.
  Let productive jobs finish. The poller waits for a terminal result by
  default. After a temporary GitHub connection or gateway failure it reads
  a fresh snapshot, keeps the selected run or resolved commit and restarts
  the settling period. It never repeats a dispatch or rerun on connection
  loss. Apply no local elapsed-time cutoff to builds, packaging, transfers
  or full test runs. Give each runner its full platform allowance. Keep
  individual protocol checks, readiness checks and deliberate measurement
  windows separate from the lifetime of the job.
  Use elapsed time to check compiler progress, transfers, guest health and
  runner state. A quiet log or one idle sample is insufficient evidence of
  a stall. Stop or retry only on a confirmed failure, an enforced platform
  stop or evidence that work cannot progress, such as a guest halted in its
  kernel debugger. Preserve successful jobs and artifacts on targeted retries.
  Do not use `gh run watch`, streamed logs, or
  newly improvised polling loops for routine monitoring. Use `--once` for a
  non-waiting snapshot. Inspect targeted job evidence when the compact
  poller reports a failure or progress and health observations warrant diagnosis.
- For a failed job, add `--attempt <n> --job-log <job-id>` to the run query
  to read bounded, sanitized error context. To retain Rust evidence, use
  Builder's `python -B -m emule_workspace retain-rust-actions-evidence --workflow <file.yml> --run-id <id> --attempt <n> --source-sha <head>`.
  It indexes the run first. Repeat with `--artifact-id <id>` for each ZIP
  needed. It verifies size and digest on download and reuse. The receipt
  records the attempt observed. Reused packages still require their original
  producer evidence and the applicable release checks.

### Changes after Stable publication

The [website and organization profile](PUBLIC-PRESENCE-CONTRACT.md#publish-a-stable-release-on-emulebborg)
consume the published release. They have their own repositories and release
checks. Builder's `create-release-pr` checks the Rust source and its pinned
providers. It cannot verify a site deployment or a later provider revision
that the published workflow never consumed.

- Record the public tag, main commit, verified manifest digest and actual
  provider pins before refreshing downstream content. Keep those inputs
  unchanged. Apply the same distinction to separately delivered documentation
  and supplemental test tools. Record which extra checks ran, on which binary,
  and with which tool revisions. Keep supplemental evidence separate from
  the checks run by the pinned release workflow.
- Follow the same approval, archive, branch, review and merge rules for
  those independent PRs. Run the repository's full checks. For Pages and
  the profile retain Builder's [public validation reports](PUBLIC-PRESENCE-CONTRACT.md#validation).
  Recheck each pushed head and base immediately before opening its PR through
  the GitHub connector. Integrate the Tooling contract first and use its
  merged revision in each consumer. Confirm the deployments on their public URLs.
- If a change affects the selected Rust inputs or a required release check,
  follow the release preflight for that proposal. A missing pin, a failed
  check or an unmet acceptance criterion still blocks the release. Later
  changes cannot repair published bytes or supply missing release evidence.

### Prepare Squashed Pull Requests

- Freeze the clean, pushed topic head in each affected repository. Push that
  SHA to `refs/archive/stale/<batch>-full-history` on `origin`. Use a unique
  batch identifier. Record the SHA and verify the remote archive with
  `git ls-remote` before creating the PR branch. If that name already points
  to a different SHA, keep it and choose a fresh name. Preserve the archive
  after merge. To recover a specific checkpoint on another machine, run
  `git fetch --no-tags origin refs/archive/stale/<batch>-full-history` and
  compare `git rev-parse FETCH_HEAD` with the recorded SHA.
- Create a fresh PR branch from current `origin/main` in a separate managed
  delivery workstream. Use the same PR branch name across the batch.
  For batches that include Build Tests, use `feature/<topic>-delivery` for
  the PR workstream. Keep the development branch unsuffixed. First verify
  that the Harness workflows still skip duplicate pushes to `**-delivery`
  and run on pull requests and `main`. Keep every local hook, release
  receipt, PR check and merged-source check. Use a regular topic name if
  any required check would be lost.
- Squash the archived changes into one commit per repository, regardless of
  topic commit count. Verify the committed tree against the expected merge result
  and explicitly review any conflict resolutions and base-driven changes.
  Skip PR creation for a repository whose changes are already on `main`.
- Validate and push the exact proposed heads. Use the existing Rust delivery
  preflight and release-input checks where required. Keep provider-before-consumer
  delivery order and append review fixes or dependency pin changes as ordinary
  commits. Push related review fixes together after testing them on the
  combined tree. Count the proposed commits before pushing. If the update
  would exceed the limit, preserve the previous PR head in a verified
  remote archive. Fold that prefix into a commit on the same base, verify
  the identical tree, then apply the new commits. Check the complete
  proposed diff and tree. Update the existing PR with an
  explicit lease on the archived head. Stop on remote drift and reconcile
  new work. Refresh the input receipt and checks for the new revision.
- Each submitted PR branch may be at most 100 commits ahead of its actual
  remote target, including review fixes and dependency pins. Fetch the target
  and count with `git rev-list --count origin/main..<proposed-head>` before
  opening, after a base or head change, and before merging.
  For an open PR, compare the count with
  `gh api repos/emulebb/<repo>/pulls/<number> --jq .commits`.
  Required CI must pass on the exact PR head. Use rebase merge only for Rust, with
  `gh pr merge <number> --rebase --delete-branch`.
  [GitHub repository rebase limits](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits#rebase-limits)

## Push And Handoff

- Rust development uses targeted Windows builds and tests. Build another
  platform or package when the next test needs it. Run the pre-PR checks above
  before requesting hosted feedback through either PR state. Marking a PR ready
  starts full hosted platform qualification. Before merge, verify all
  applicable platform results and targeted local proof for the exact head,
  current base and pins.
  Android changes need a debug APK build and smoke result for every affected
  ABI. Whole-tree local validation remains an explicit diagnostic option.
- Run `scripts/rust-delivery-preflight.py --repo <rust-checkout>` before opening
  a Rust PR. Use `--offline` ahead of local hooks to check Go, npm and the
  manifest without contacting GitHub.
- Preview local Rust checks with `python -B -m emule_workspace local-check
  --repo <rust-checkout> --plan`. The default `dev` stage selects touched
  Windows crates and accepts edits before commit. Use `--cargo-jobs` to
  set the job budget and `--resume <receipt-directory>` for matching clean
  inputs after a failure. For Android development use
  `package-rust-android-apk --debug --debug-abi <abi>` and
  `smoke-rust-android-debug-apk` on an empty emulator with that ABI.

- Run applicable local checks before commit and push. The shared pre-commit
  hook runs fast staged-file checks and requires tracked files to have no
  unstaged edits. The shared pre-push hook runs fast
  host-only checks for outgoing changes through
  `python -B -m emule_workspace local-check --repo <path> --stage push`.
  These cover privacy, hygiene, applicable policy/format/workflow checks and
  existing direct Python test owners. File-level Python tests are not a fixed
  time budget. Push checks never fall back to an entire Python suite or run
  broad Cargo builds, local platform matrices, WSL, or runtime staging. Commit
  and push checks use independent scratch without taking the heavy lock.
  Push non-HEAD refs separately from the checked-out branch.
- Before pushing an integrated Rust source change for release review, run
  `python -B -m emule_workspace test rust-clippy --workstream <id>` from the
  selected Builder. This runs the same all-targets lint check as hosted Rust
  CI, including tests, under the workspace lock. A passing full gate for the
  same selection also covers it. Keep compiler work out of the fast Git hook.
  For Harness contract changes, check the safe request payloads against the
  pinned OpenAPI document as well as the route registry.
- Full local validation is explicit:
  `python -B -m emule_workspace local-check --repo <path> --stage full`.
  It selects all tracked HEAD inputs, including clean main or already-pushed
  commits, and runs applicable full host/platform checks under the workspace
  lock. Registered Rust build/REST validation requires the selected sources to
  support owned runtime staging; a missing prerequisite fails before staging. The
  parent schedules full runs. Both push and full evidence require clean,
  unchanged exact source revisions. Do not bypass hooks, reuse an old pass,
  silently skip a failed check, or repair inherited environment values.
- The parent verifies applicable GitHub workflows for full platform builds,
  tests and hosted analysis before merging. Rust additionally enforces its
  required status contexts in GitHub. Support repositories still require parent
  review of their workflow results even when branch protection does not enforce
  them. GitHub also owns permissions and publication. A local pass is not remote
  proof. Generated local evidence stays below the configured output root.

- Never leave agent-created tracked or untracked files uncommitted when moving
  to another chunk or ending a turn. Finish and commit the chunk, or remove
  only the agent's own incomplete files and edits before stopping. Rerun
  `git status --short --branch` in every touched repository and require a clean
  worktree before handoff.
- Push each validated granular commit to its configured upstream before
  beginning the next chunk and before final handoff. If a push is blocked, stop
  before starting more work and report the committed local SHA. Never
  force-push or rewrite published history without explicit operator approval.
