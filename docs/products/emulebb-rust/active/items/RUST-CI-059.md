---
id: RUST-CI-059
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/433
title: Offload pre-PR Rust builds and validation to GitHub Actions
status: OPEN
priority: Minor
category: ci
labels: [rust, parallel-non-gating]
milestone: post-beta-follow-ups
created: 2026-12-02
source: Operator-requested daytime workstation availability
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/433. This local document owns the engineering specification and evidence.

# RUST-CI-059 - Offload pre-PR Rust builds and validation to GitHub Actions

Use the existing Rust `CI` workflow's manual dispatch to run broad builds
and validation on a pushed topic branch while workstation development
continues. Ordinary topic-branch pushes already run lightweight branch
checks. Use the [local validation schedule](../../../../reference/PM-COORDINATION-POLICY.md#local-validation-schedule)
for the remaining workstation work.

## Acceptance

- Demonstrate manual dispatch before PR creation on a representative code
  checkpoint. Record the exact Rust SHA, pinned Builder, Harness and Tooling
  revisions, run URL, and applicable Windows, Linux, and REST results.
- Document how the agent selects a checkpoint, verifies that the expected
  jobs ran, and reports passes, failures, or superseded results. A newer
  checkpoint requires its own evidence.
- Run fast local checks and send platform-heavy work to Actions at a clean
  checkpoint. For an explicit operator goal, run necessary local validation
  whenever required inputs and locks are available. Use the workstation for
  evidence that depends on it, including Windows catalog reproduction and
  controlled same-host low-memory comparisons.
- Preserve required local pre-PR receipts and ready-PR qualification.
  Keep dispatch agent-managed and retain the existing approvals for PR
  creation and publication.

## Pre-PR dispatch evidence

### Ad-hoc validation

From the Tooling checkout, dispatch the selected clean and pushed Rust SHA.
The helper records the accepted run ID without waiting for jobs.
If the accepted run has yet to appear in the run API, the helper retries
the exact lookup and retains the dispatch receipt. It submits the workflow
once.

```powershell
python -B scripts/gh-actions-status.py --dispatch-ci linux-rest --ref <topic-branch> --source-sha <full-rust-sha>
python -B scripts/gh-actions-status.py --repo emulebb/emulebb-rust --run <run-id> --once
```

Select `preflight`, `linux-rest`, `windows`, `musl`, or `full`.
The long manual lanes use distinct concurrency groups so a new push can
continue alongside a running validation. Record the requested and observed
source SHA, provider pins, run ID, and outcome at each checkpoint. The quick
`preflight` lane may replace earlier preflight feedback for the same branch.
Use `preflight` after changes to cross-crate Rust types, platform-specific
code, or the embedded WebUI. Local `--lib` runs exercise unit tests and skip
integration targets. The source-owned `python -B tools/rust_quality_gate.py clippy`
gate compiles all workspace targets without executing them.

With `--fail-fast`, the monitor returns failure when it sees an actionable
failure in the selected attempt. It reports the Clippy or WebUI source check
and the aggregate verdict separately. When both fail, the retry hint names
the source job. A standalone verdict still gets its own hint. Twenty-one
monitor tests passed. On the recorded run, Clippy failed 144 seconds after
dispatch. [Hosted preflight](https://github.com/emulebb/emulebb-rust/actions/runs/48833337961)

The reusable preflight verifies the immutable Harness and Tooling revisions
and the OpenAPI digest before native setup. It then checks the Rust route
inventory against that contract. The first hosted verification completed the
contract check in one second. [Hosted preflight](https://github.com/emulebb/emulebb-rust/actions/runs/48836014128)

Use `--dispatch-rest-replay category-reopen` with the verified producer run
ID, attempt, artifact ID and artifact archive SHA-256 as `--input` values.
Use `--producer-source-sha` if the daemon source precedes the dispatch
checkpoint. The replay receipt identifies the producer and every selected
test input. Full and focused replay are diagnostic runs. The PR still
requires the full CI verdict on its exact head.

For the [native request-body slice](RUST-REF-027.md#http-413-source-reproduction),
Build Tests `499a15e9` adds exact boundary checks to the staged REST campaign.
All 87 focused Python tests passed. Retain the campaign's request-body phase
and bind it to the staged daemon and updated Tooling contract. The actual
daemon replay and hosted receipt remain open.

Use `--dispatch-soak 50000` to pilot the 512 MiB campaign, or `100000`
for 1 GiB. Each policy runs in its own one-CPU, no-swap container against
the same GNU archive. Review the disk and cgroup receipts before interpreting
results. Hosted jobs share neither a physical machine nor its timing baseline.
Keep the same-host throughput comparison, eight-CPU case and physical proof
in [sustained-load qualification](RUST-CI-052.md).

`python -B -m emule_workspace workstream readiness <workstream> --json`
shows clean checkout revisions, tool pins, staged runtime availability and
the workspace lock before selecting local validation.

[Run 46652725784](https://github.com/emulebb/emulebb-rust/actions/runs/46652725784)
passed Windows, GNU Linux, and live REST on `79a56f3d`. Musl amd64 failed
the disconnected hashless-source browse test. Rust `df70f146` prepares the
stopped download fixture before background discovery begins. The later local
musl amd64 workspace and runtime checks passed at `ec661893`.

[Run 46857976373](https://github.com/emulebb/emulebb-rust/actions/runs/46857976373)
was dispatched on the pushed `fix/ipv4-callback-refusal` checkpoint.
The Rust SHA is `b8f34f9ecf90a586a9671083e180e0bfc05d0d1b`. The workflow pins
Builder `eb0d7fe3688fa4a8c64e87f5e7fd2a81bb2a0369`, Harness
`f2aa581f204a38dfca7c12ef31dfc7c3344cd892`, and Tooling
`b82633425d04b52ee179c5faaf870a4aa8522b6d`. Review the Windows, Linux
including musl amd64, and live REST job results once the run completes.

[#258](https://github.com/emulebb/emulebb-rust/issues/258) owns selective
local checks. [#142](https://github.com/emulebb/emulebb-rust/issues/142)
owns unpublished release-candidate qualification.
