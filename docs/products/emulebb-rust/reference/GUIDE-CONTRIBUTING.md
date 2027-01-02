---
description: Find the owning repository, use isolated worktrees, and run the checks required for eMuleBB Rust changes.
---

# Contribute To eMuleBB Rust

Start in `emulebb-rust` with a bounded Client issue from the
[Rust roadmap](../README.md#roadmap). Use managed isolated checkouts and the
checks for the surface you change.

## Find The Owning Repository

| Repository | Owns |
| --- | --- |
| [emulebb-rust](https://github.com/emulebb/emulebb-rust) | Daemon, protocol/core/metadata, REST and embedded WebUI |
| [emulebb-tooling](https://github.com/emulebb/emulebb-tooling) | Product guides, OpenAPI, policies, backlog and shared checks |
| [emulebb-build](https://github.com/emulebb/emulebb-build) | Workspace setup, supported validation, packaging and orchestration |
| [emulebb-build-tests](https://github.com/emulebb/emulebb-build-tests) | Persisted integration/live/profile harnesses |

Read the [workspace policy](../../../WORKSPACE-POLICY.md), nearest repo `AGENTS.md`
and only the task-routed annexes. Pull in the support repositories when the
task needs their surfaces. In the default workspace, stock eMule supplies the
wire baseline, MFC supplies parity diagnostics and explicitly assigned
non-wire outcomes, and official aMule leads interoperability and direction
for shared extensions under the [Protocol Policy](PROTOCOL-POLICY.md#reference-clients).
The Rust eD2K server provides deterministic local tests. Pages and the GitHub
organization profile belong to the optional `public-presence` profile.

## Set Up Once, Keep Operator State Explicit

Follow the authoritative [Builder setup README](https://github.com/emulebb/emulebb-build#readme)
for materialization and its locked Python environment. Inherit valid
`EMULEBB_WORKSPACE_ROOT`, `EMULEBB_WORKSPACE_OUTPUT_ROOT` and
`CARGO_TARGET_DIR` from the operator. Report missing or invalid values.
Keep sources in `repos` and `workspaces` and generated output and caches
outside those directories.

Use the exact Rust toolchain from `rust-toolchain.toml` (currently 1.101.0), the
pinned Python/locked dependencies from Builder, locked WebUI Node/npm inputs and
the supported platform C/linker tools. Both Rust sys crates compile external C;
see [native dependency coupling](../../../reference/GUIDE-PARALLEL-WORKSTREAMS.md)
before assuming a Rust worktree is self-contained. Topology baselines are not
substitutes for hosted immutable dependency pins.

Use two product compiler versions. Match Cargo to rustc for every build and
keep the workspace minimum at 1.98. Select the toolchain by the target's
[Rust support tier](https://doc.rust-lang.org/rustc/platform-support.html).

- Tier 1 and Tier 2 targets use the stable pin in `rust-toolchain.toml`.
  This covers Windows, macOS, Linux, Android, FreeBSD and NetBSD x64.
  For targets without host tools, use the matching standard library on a
  supported build host.
- Tier 3 ports share the reviewed `bsd_package_rust` pin (1.98.1) in
  `tools/ci-toolchain.json`. OpenBSD 8.0, DragonFly 6.4 and NetBSD ARM64
  advance together when all four targets have verified packages. Keep the
  source compatible with this compiler. Vendor dependencies on the host
  with the development toolchain.

A pinned base image can bootstrap either version. Verify the active compiler
and Cargo before packaging. The separate fuzz workflow uses its own pinned
nightly for instrumentation. Keep it out of product builds.

Each checkout has one writer. Agree on file ownership and shared interfaces
before editing. Workers hand their changes and focused results to the parent,
who integrates the work, runs the combined checks and owns Git operations,
pull requests and cleanup. Follow the
[parallel workstream guide](../../../reference/GUIDE-PARALLEL-WORKSTREAMS.md)
and [delivery policy](../../../reference/DELIVERY-POLICY.md#commits-and-branches).
Keep the normal hooks enabled.

## Run Supported Checks

Run Builder from the checkout registered with your workstream. Replace
`YOUR-WORKSTREAM` with its ID and choose a command for the surface you changed.

```powershell
python -B -m emule_workspace build clients --workstream YOUR-WORKSTREAM
python -B -m emule_workspace test rust-unit --package emulebb-metadata --workstream YOUR-WORKSTREAM
python -B -m emule_workspace test rust-webui --workstream YOUR-WORKSTREAM
```

### Get early feedback on a Rust change

Use `--affected-since` with a Git revision from the Rust checkout. For example,
after committing a single change, compare it with the preceding commit.

```powershell
python -B -m emule_workspace test rust-unit --workstream YOUR-WORKSTREAM --affected-since HEAD~1 --lib
```

Builder includes staged, unstaged and non-ignored untracked changes. Check the printed
package list for the changed crates and their dependants. Shared inputs such
as Cargo manifests and lockfiles trigger workspace selection. `--lib` still
limits execution to library tests. An empty selection runs no tests.

For one regression, use a literal test name or a substring. The command fails
if the filter matches no tests.

```powershell
python -B -m emule_workspace test rust-unit --workstream YOUR-WORKSTREAM --package emulebb-kad-dht --lib --filter test_find_buddy_walk_replaces_refused_ips --nocapture
```

### Qualify the integrated change

Keep selective results separate from full validation. Run all required local
and hosted checks against the integrated source. Record the Rust commit,
companion revisions, workflow run and attempt, selected jobs and results.

- Use a clean pushed checkpoint for the GitHub Actions platform matrix,
  WebUI and REST/OpenAPI checks. Verify the tested tree and selected
  dependencies before reusing a result.
- Use the registered Windows workspace for native reproduction, local
  package checks and controlled catalog and resource measurements. Keep
  the selected checkouts fixed while Builder holds the validation lock.
- Run live, soak and profile checks through the persisted Harness entry
  points. Follow the [local validation schedule](../../../reference/PM-COORDINATION-POLICY.md#local-validation-schedule)
  and retain the workload definition and measurements with the source receipts.

### Rehearse a package on its target

Build with the managed Builder and retain the exact package, manifest, SBOM,
and source revisions. Use the matching Build Tests harness and keep its
receipt with the package hashes. Use the current Nightly release notes to
identify published variants and their qualification evidence.

| Package | Qualification environment |
| --- | --- |
| Windows 10 x86 ZIP | Use a native 32-bit Windows 10 client guest, such as Windows 10 LTSC build 19044 on QEMU i386. Run the package lifecycle on a fresh overlay. Verify the guest architecture, authenticated REST and WebUI, the transfer across restart, and all 16 parallel deliveries. |
| Chocolatey x64 and ARM64 | Use matching Windows guests. An x64 host can use full-system ARM64 QEMU with Secure Boot and TPM 2.0 through WSL. Verify the exact package's selected executable, startup, uninstall, and retention of the external profile. |
| Linux GNU portable archives and FreeBSD | Use the matching native system or full-system QEMU guest. Compare the installed archive members and executable ABI with the package manifest. Verify restart and clean shutdown, and check that ARMv7 can write past 4 GiB on the tested filesystem. |
| Arch Linux ARM64 | Use the signed Arch Linux ARM guest, its signed offline dependency cache, and the ARM64 Pacman package built from the exact musl payload. Run the full installed-package lifecycle. |
| Debian and Gluetun Compose | Exercise the sealed Debian OCI index on both x64 and ARM64. Verify fresh-profile DNS, tunnel-drop isolation, and recovery in the controlled Gluetun fixture. Retain separate evidence from the private provider fixture for the shipped Gluetun configuration. |
| Signed Android 9+ APK | Match the APK digest and signer, then record the selected CPU ABI and Android version. Use emulators for repeatable runtime checks and the retail TV or phone for device-specific storage and lifecycle claims. |

Keep large guest disks and installation media in the operator-selected VM
directory. Run one heavy guest at a time on shared mechanical storage. Keep
logs and receipts below the workspace output root. During Nightly qualification,
bind each guest receipt to the package produced in that Actions run.

For a local Windows x86 build, check `nasm -v` in the shell that starts Builder.
The `i686-pc-windows-msvc` build needs NASM on that process's `PATH` for AWS-LC.

For a local Arch ARM64 replay in WSL, the harness builds the ext4 filesystems
in RAM and converts them to QCOW2 in the VM directory. A raw sparse copy can
allocate its full logical size on a Windows-mounted drive.

Pass arguments directly to WSL or use shell scripts with LF line endings.
An embedded carriage return can become part of an ISO or VM directory path.
Forward the existing workspace paths with process-local `WSLENV` entries
using `/p` for path translation when a WSL harness needs them.

For the full Linux package smoke, use a runtime that supports
`SO_BINDTOIFINDEX`. QEMU user-mode can start an ARM64 binary and still reject
this socket option. Use a native ARM64 runner or a full-system ARM64 guest
for the lifecycle in that case.

## Orient In The Source

- `crates/emulebb-daemon`: CLI, bootstrap, logging and process startup.
- `crates/emulebb-rest` and canonical Tooling OpenAPI: routes, authentication,
  envelopes and API contracts.
- `crates/emulebb-core`: settings/application coordination and controller state.
- `crates/emulebb-ed2k`, `crates/emulebb-kad-*`: protocol and network behavior.
- `crates/emulebb-metadata`: SQLite ownership, identity and durable state.
- `webui`: packaged browser console; keep it aligned with the native API.

Keep changes in the owning layer and tests at meaningful public/lifecycle
boundaries. Use [Rust code-quality guidance](CODE-QUALITY.md) and preserve
single-pass hashing, protocol authority and immutable release provenance.
Review bootstrap changes separately from first-party API changes. Database and
settings changes must preserve supported profile upgrades and durable client
state. Verify migration and recovery against the declared schema range.
[Persistence policy](PERSISTENCE-POLICY.md)

## Submit And Follow Through

Link the existing owning issue and stable ID; do not duplicate work. Write
coherent, user-readable commit subjects including the item ID, because nightly
notes group those subjects automatically. Complete applicable normal local
hooks and required hosted/security checks, resolve review findings, and let the
parent coordinate dependent PRs, merge and safe cleanup. A branch or successful
compile alone is not delivered work.

Use [private security reporting](https://github.com/emulebb/emulebb-rust/security/advisories/new)
for suspected vulnerabilities. Use synthetic or sanitized evidence in ordinary issues.
The original project source is [GPL-2.0-or-later](https://github.com/emulebb/emulebb-rust/blob/main/LICENSE).
Combined packages use [GPL version 3](https://github.com/emulebb/emulebb-rust/blob/main/COPYING3).
Keep the [third-party notices](https://github.com/emulebb/emulebb-rust/blob/main/THIRD-PARTY-LICENSES.md)
with the software. See the [active backlog](https://github.com/orgs/emulebb/projects/3) and
[release scope](../RELEASE-SCOPE.md) before proposing product expansion.
