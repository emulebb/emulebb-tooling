# Workspace recovery

Use the [operations policy](WORKSPACE-OPERATIONS-POLICY.md#registered-storage)
for disk roles and [protocol policy](../products/emulebb-rust/reference/PROTOCOL-POLICY.md#reference-clients)
for the three references. Builder commands run in the selected Builder checkout.
Run Tooling scripts in the matching Tooling checkout. Start with the canonical
core policy and use the registered instructions when a companion exists.

## Before changing disks or restarting

1. Stop new builds. Check for active work and let producers finish. Run
   `python -B -m emule_workspace health --online --save`. Resolve errors
   and account for retained checks, review-only tools and low reserves.
   Verify each branch with its remote. Preserve unpublished work separately.
   Record workstream membership, profiles, URLs and exact branch revisions
   privately. A local Git registration alone cannot restore source.
2. Keep a verified independent, access-controlled backup of operator inputs,
   the private `workspaces/.local/vm-lab/vm-io-volumes.local.json` inventory,
   persistent settings, task definitions, required profiles, local evidence,
   archive digests and `reports/upstream-review/review.json`. Store secrets in
   the operator's secret store. Test reads and compare hashes. A second
   directory on the same disk does not protect against disk loss.
3. Identify guest backing chains, lab leases and registered distributions.
   Export non-reproducible guests only after an approved clean shutdown.
   Preserve the whole backing chain. Rebuild disposable caches and guests
   from pins. Never copy a live virtual disk or unregister a mounted guest.

## Restore onto clean disks

1. Keep scheduled writes disabled. Verify the physical identity and capacity
   of each volume. Map the source, active output, cold inputs, archive and lab
   roles to direct independent locations. Check the reserve before writes.
   Reconcile replacement volume GUIDs with the operator and update the private
   inventory. A reused drive letter alone proves nothing.
2. Restore persistent user settings by name from the registered storage table.
   In a fresh session verify `EMULEBB_WORKSPACE_ROOT`,
   `EMULEBB_WORKSPACE_OUTPUT_ROOT`, `CARGO_TARGET_DIR`, the three HDD roots
   and the operator profile. Verify `X_LOCAL_IP` against the intended physical
   adapter before live work. Stop on missing or conflicting values. Never
   repair inherited settings inline or copy network identity to another host.
3. Install Git, a supported bootstrap Python and GitHub CLI. Restore access
   through the operator's credential manager. Clone
   [Builder](https://github.com/emulebb/emulebb-build) into
   `EMULEBB_WORKSPACE_ROOT/repos/emulebb-build` at an approved revision.
   Run `python -B -m emule_workspace bootstrap-python`. Restore host prerequisites
   from Builder's README for the selected targets, including Rust, MSYS2 CLANG64
   for Windows aMule, and the registered Linux runner and Docker for Linux.
   Verify the pinned interpreter, uv and locked dependencies before proceeding.
4. Run `python -B -m emule_workspace materialize` for the full workspace or add
   `--profile rust-only` for a Rust-only host. Restore additional profiles
   through Builder sync. Verify generated instructions and contracts. Restore
   reviewed local inputs only. Recreate workstreams with Builder's `workstream
   create` and `workstream add-repo` commands using the recorded remote branches.
   Check `workstream readiness <id> --json` and exact revisions. Never transplant
   Git administrative directories, stale leases or prior machine registrations.
5. Reconcile the private inventory with restored lab, WSL and archive paths.
   Rebuild the tool cache from tracked pins. Validate through `storage audit`
   and `storage daily` preview. Restore individual archived runs with
   `storage restore --item reports/<suite>/<run>` first in preview, then
   with `--apply` only into a vacant destination. Verify evidence before use.
6. Run `python -B -m emule_workspace refresh-references`. Verify stock eMule
   v0.72a, official aMule and Rust ed2k-server revisions and receipts with
   online health. Run `python -B -m emule_workspace validate` with the matching
   `--workstream <id>` when registered. Rebuild and qualify affected products
   through the routed harness before treating a restored stage as tested.

## Restore scheduled checks

Use a stable operator-managed Python launcher that delegates to the pinned
Builder environment. Run as the interactive operator with least privilege,
one instance per task. Keep each action in its selected checkout. Reconcile
the private storage keys with the actual task name, account SID, executable,
argument, working directory and trigger. Rebind before checkout retirement.

| Storage key | Working directory | Arguments after Python | Trigger |
| --- | --- | --- | --- |
| `dailyTask` | Builder | `-B -m emule_workspace storage daily --apply` | Daily at the registered local time, no missed destructive runs |
| `upstreamTask` | Tooling | `-B scripts/upstream-review.py` | Daily at a separate registered local time |
| `healthTask` | Builder | `-B -m emule_workspace health --after-login --save` | Operator logon with a short delay for mounts |

Initialize the review report as the scheduled operator. Verify that account
can inspect registered file identities and read its own reports. Elevated
temporary files can retain administrator-only permissions after a move.
Correct access only on the verified object. Preserve holds and keep the
task unelevated. Never reset permissions recursively.

Record `timeLocal` for calendar triggers and `atLogon`, `logonUser` and
`delay` for sign-in. Preview before enabling writes. Start each registered
action once while idle, upstream review and daily maintenance before health.
Check scheduler results and timestamps against fresh output. If a scheduled
run failed, resolve the cause and start its registered action again. Check
the resulting journal or report. A manual command alone leaves the task
failure in place. Review writers release their lock on process exit.
Preserve an unexpected existing lock for inspection. Inspect journal
failures, skips and source findings in `reports/storage-maintenance`. Health
requires recent evidence within 48 hours for configured recurring maintenance.
A missed window calls for inspection before a manual run.

## Verify after sign-in

Check that `reports/workspace-health/login.json` is newer than this sign-in
and has `ok` set to true. Confirm the recorded scheduler results for both
daily jobs. A running health task sees itself in progress. Verify that its
own result is zero after it exits. If the bind check fails, verify that the
intended adapter is up and has the persisted address. Keep live work paused
until the operator settings and adapter agree.
Compare inherited settings and registered storage
before starting a guest. Run `python -B -m emule_workspace health --after-login
--online --save` for a fresh online check. The ordinary saved snapshot is
`reports/workspace-health/latest.json`. Verify the daily journal and upstream
observations again after the first timed triggers. Review the pending queue
with `python -B scripts/upstream-review.py --triage 12`. Keep writes paused if
the snapshot is missing, stale or shows errors. Preserve any interrupted
producer state until its owner, process exit and evidence are verified.
