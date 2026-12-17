---
id: RUST-FEAT-157
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/410
title: Prepare optional platform packages through GitHub builds
status: IN_PROGRESS
priority: Major
category: feature
labels: [rust, distribution-expansion]
milestone: ""
created: 2026-11-29
source: Operator-approved platform packaging roadmap and GitHub-only scope
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/410. Project #3 owns placement.

# RUST-FEAT-157 - Prepare optional platform packages through GitHub builds

GitHub Actions stages each target separately. Before adding a target to the
normal nightly, require installation, dependency closure, runtime and removal
evidence bound to the same source and artifact hashes. Keep existing Client and
Beta 3 gates independent. Revisit external submissions after Beta 3 ships and
the operator approves each submission.

| Target | Candidate and qualification needed |
| --- | --- |
| Windows | Generate a Scoop manifest, WinGet manifests and Chocolatey package against the complete x64 and ARM64 ZIPs. Qualify Scoop clean install and lifecycle on both CPUs before admitting it to Nightly. Track catalog and clean startup work under #324 and #342. |
| DEB | Use the existing assets. Verify Debian 13 and Ubuntu 24.04 on x64 and ARM64. |
| Fedora | Build Fedora 45 RPMs on x64 and ARM64. Retain generated runtime dependencies, verify DNF install and remove, then run the installed daemon smoke. |
| Arch | Validate the x86_64 PKGBUILD and pacman lifecycle first. Qualify Arch Linux ARM separately. |
| Alpine | Build and verify the native APK on x64 and ARM64 using the static musl payload. |
| OpenWrt | Use the 25.12 x86_64 SDK to build the distinct router APK. Test a native VM with mounted profile and payload storage, TCP/UDP, restart and memory evidence. ARM64 hardware follows. |
| NAS | Use the digest-pinned Compose template and qualify one appliance under #228 before adding Synology, QNAP, TrueNAS SCALE or Unraid claims. |
| macOS | Assemble Universal2 from source-matched Intel and Apple Silicon packages. Verify compatible deployment targets and execute both slices natively. |
| F-Droid | Use the production app ID and upstream signer. Keep catalog metadata disabled while independently reproducing the unsigned build and qualifying a same-signer profile upgrade under #226. |

The Builder workflow **Rust distribution candidates** accepts an exact published
release version for standalone replay. For prepublication qualification, Rust
passes the same-run base candidate artifact ID, source SHA and manifest digest.
The NAS replay resolves the published release's multi-architecture Alpine image
to its registry digest.
The installed Linux harness also exercises REST, WebUI, transfers, restart and
profile preservation after package removal in a disposable guest.

For each published addition retain the package and exact source digests,
dependency inventory, SBOM, tested platform/CPU, installation flow and runtime
results. Package managers own installed files. Launch is explicit, and
operator data remains outside package ownership.

## Stable 0.1.1 platform selection

Run new targets as independent branch diagnostics. Freeze the numbered
inventory with the targets that qualified. Keep the package's normal build
and applicable install or launch witness attached to the exact artifact.
Use a separate guest job when it is the available way to exercise that
package, or when diagnosing a specific failure. A source-free media or
toolchain preflight records readiness to build, separately from runtime
evidence for a candidate.

The 0.1.0 release already shipped Windows x86, Linux s390x and LoongArch64,
and NetBSD ARM64. OpenBSD ARM64 is provisionally deferred for 0.1.1 while
independent native qualification runs. The tracked Builder and Rust release
inventory must agree before sealing. Admit the lane only after fresh native
evidence and update that selection in both repos before the candidate freeze.

For dispatch, derive the Nightly version from the pinned Rust commit's Cargo
workspace version and the same SHA. A numbered workspace uses
`0.1.0-nightly.DATE.gSHA`. A beta workspace uses
`0.1.0-beta.2.nightly.DATE.gSHA`. Admit the source and its exact version on
the short orchestration job before placing a native runner.

Use the signed GNU boot/sysroot preflights for missing architectures. The
historical ARMv7 and RISC-V runs reached transfer and restart milestones.
Each still requires a current exact-package run that accounts for all
requested deliveries. The historical i686 run did not complete the
transfer batch.

## Portable target screen

The pinned Rust 1.98.1 compiler lists the targets below. This screen defines
the toolchain and guest prerequisites. The Phase 2 checkpoint records the GNU
rows that now have exact-package runtime evidence.

| Candidate | Compiler target or target family | Next evidence |
| --- | --- | --- |
| Linux RISC-V 64 | `riscv64gc-unknown-linux-{gnu,musl}` | Matching userspace and VM |
| Linux ARMv7 | `armv7-unknown-linux-{gnueabihf,musleabihf}` | Hard-float userspace and ARMv7 guest or board |
| Linux x86 | `i686-unknown-linux-{gnu,musl}` | 32-bit native dependencies and userspace |
| Linux ppc64le | `powerpc64le-unknown-linux-{gnu,musl}` | Little-endian sysroot and target runner |
| Linux s390x | `s390x-unknown-linux-{gnu,musl}` | Big-endian sysroot and target runner |
| Linux loong64 | `loongarch64-unknown-linux-{gnu,musl}` | LoongArch sysroot and VM or board |
| Windows x86 | `i686-pc-windows-msvc` | x86 SDK and static runtime, then a clean Windows smoke |
| Android ARMv7 | `armv7-linux-androideabi` | NDK and JNI payload, then APK install on a 32-bit runtime |
| Android x86 | `i686-linux-android` | NDK and JNI payload, then APK install on a 32-bit emulator |

Keep Flatpak, Homebrew, Nix, AUR, Snap and signed APT as separate decisions.
Existing platform owners cover NAS #228, FreeBSD #229, ChromeOS #230, and other
Unix targets #231.

## Nightly and Beta 3 staged inputs

From Builder, use `python -m emule_workspace prepare-rust-release-distribution`
with `--release-dir`, `--candidate-sha256` and `--lane`. Select `fedora`
with `--architecture x86_64` or `--architecture aarch64` on the matching
Fedora 45 host. Select `nas` and `scoop` separately. The command reads the
verified Nightly or Beta 3 assembly, verifies the selected bytes, and records the
source SHA, candidate manifest digest and output checksums in a staging receipt.

- Fedora uses the selected GNU DEB payload and its SBOM. Qualify DNF install,
  daemon startup, authenticated WebUI, verified local transfer, clean shutdown,
  uninstall and profile retention on both architectures.
- NAS uses the selected Alpine OCI digest. Qualify the generic Compose
  configuration on amd64 and arm64, including non-root ownership, persistent
  config and data, a read-only share, authenticated WebUI, verified local
  transfer and clean restart. Appliance-specific claims remain under #228.
- Scoop uses the selected x64 and ARM64 ZIP checksums. Nightly qualification
  covers native install, authenticated WebUI with an explicit external profile,
  clean shutdown, and removal with the profile and payloads retained. The
  catalog gate tracks compatible update and rollback separately.

On the Phase 1 branch, Nightly assembles and verifies the base candidate before
optional package qualification. Fedora uses native lifecycle reports. Arch,
Alpine and OpenWrt use full-system guest receipts. Universal2 requires the same
DMG to pass on Intel and Apple Silicon. Each Alpine APK includes the public key
that signed its repository package. The sealing job independently verifies the
passing packages and regenerates the single release manifest and checksums.
An optional lane that fails qualification is omitted and its logs remain in
Actions.

Use a full unpublished Nightly with `rehearse_optional_distributions` after
exact-source CI and CodeQL pass. The first integrated run must demonstrate that
the sealed manifest includes the passing optional assets and that the
publishers bind to that manifest. The generic NAS bundle and Scoop manifest
were staged from the verified `gab3ba9ae` Nightly. Their Nightly admission
requires both CPU receipts from the same run. NAS tests the unchanged Compose
bundle against a local mirror of the exact Alpine index and images. Scoop tests
the published manifest's installation logic using the exact ZIPs served from
a disposable endpoint. The release notes identify the tested platform and CPU,
and the Actions summary records omitted lanes with reasons.

## Phase 2 catalog readiness

Use the exact public `rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae` release
as a generator input. Its SHA256SUMS SHA-256 is
`46f8e7f59d52d75a021a96a4fecfd59b2027543dbe186bcef8a4f190f9faa2b7`.
Bind the verified assembly or release manifest, Rust source, package manifest,
SBOM and asset hash before staging. Qualify each new catalog against the
exact bytes that it selects. [Public release](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae)

| Channel | Current evidence | Candidate gate |
| --- | --- | --- |
| Scoop | Verified Nightly assembly intake stages the x64/ARM64 manifest and supports optional admission. The hosted job checked its version and both architecture hashes. | Install from a local bucket on clean Windows x64 and ARM64. Prove the complete ZIP layout, explicit external profile, authenticated transfer and restart, compatible update, explicit rollback, and removal with data preserved. See [#324](RUST-FEAT-147.md) and [#342](https://github.com/emulebb/emulebb-rust/issues/342). |
| WinGet | Builder emitted three manifests with ZIP portable entries for both CPUs. Hosted `winget validate --manifest` passed. | Check App Installer and local-manifest support on both guests, install the validated manifest, and verify native PE, adjacent WebUI, update and removal with external state retained. |
| Chocolatey | Builder packed the local recipe. Its installer selects the CPU and checksum-verifies the ZIP. | Install the exact local `.nupkg` on each matching guest and verify payload layout, startup, update, rollback, and removal. |
| Homebrew | Local staging generated a cask and provenance receipt for both exact public thin DMGs. The inputs are unsigned and unnotarized. [Phase 1 Universal2 smoke](https://github.com/emulebb/emulebb-build/actions/runs/47324249167) covers a separate DMG. | Check `brew --version` and `brew --prefix`, run `brew audit --cask --strict`, then install, start, stop, and uninstall on `macos-15-intel` and `macos-15` with separate profiles. A Universal2 cask requires a durable URL for the exact validated DMG. |
| AUR | Local staging generated a single `emulebb-rust-bin` PKGBUILD, `.SRCINFO`, and provenance receipt with per-CPU public musl inputs. Shell staging preserved daemon, settings, WebUI, and license bytes for both CPUs. [Arch x86_64 guest smoke](https://github.com/emulebb/emulebb-build/actions/runs/47326762322) and [Arch Linux ARM native container smoke](https://github.com/emulebb/emulebb-build/actions/runs/47329634458/artifacts/15838232977) cover the separate native recipes. | Run `makepkg --printsrcinfo` and `makepkg --verifysource`, build as an unprivileged user on each native distro or matching guest, audit the package, and test removal with profile retention. Arch Linux ARM guest qualification still needs a coherent signed dependency transaction. |
| Flatpak, Nix, Snap, signed APT, F-Droid | No new channel qualified in this increment. | Keep each under its own owner and native acceptance gate. F-Droid retains its signer, reproducibility, and profile-compatibility conditions under [#226](RUST-FEAT-056.md). |

The [Windows catalog receipt](https://github.com/emulebb/emulebb-build/actions/runs/47164586765/artifacts/15754492844)
binds public ZIP SHA-256
`613825fcd88a08114e7a9316ed56d6dfd78e6b52522f6b6e31f1a47ab306fe5b` (x64) and
`82854f9c0ca0572f8690df9e915ae702f365123fcd66dae30e1f056174b0ce3c` (ARM64).
It covers staging. Later Phase 1 ZIPs require their own catalog receipt.
Clean desktop startup remains open on both CPUs. [Windows #342](https://github.com/emulebb/emulebb-rust/issues/342)

On the Phase 2 Builder branch, use `prepare-rust-release-distribution` with
`--release-dir`, `--candidate-sha256`, and either `--lane homebrew` or
`--lane aur`. The local staging run verified the manifest, SHA256SUMS,
four public payloads, and their manifests and SBOMs. Native Homebrew and
`makepkg` lifecycle checks are pending review and execution.

## Phase 2 rehearsal and Distribution Phase 3 hold

The operator selected Debian OCI and plain Compose on x64 and ARM64, and the
existing Arch ARM64 lane, as the Phase 2 rehearsal candidates. The PR scope
still requires operator selection. The distribution hold is independent of
the Client, Indexer and Arr gates and the Beta 3 certification hold.

### Phase 3 tools and exact-package checks

The [December 8 Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261208.ga983370f)
published Debian OCI and plain Compose on x64 and ARM64. The production Arch
ARM64 guest completed the offline dependency transaction and started all 16
fixture peers before its full-system timeout. Its package remains held for a
fresh hosted run.

The [focused hosted replay](https://github.com/emulebb/emulebb-build/actions/runs/48019564373)
finished its signed package installation and reached the 16-transfer fixture
on the December 8 source. Nine transfers completed before one fully received
download failed while delivering. The guest logged the same missing resident
storage on retry as the earlier Windows x86 run and powered itself down.
The December 8 payload predates the delivery recovery fix. Repeat this
qualification on a package built from the fixed source and retain its exact
package and lifecycle receipt before admitting Arch ARM64.

The [first fixed-source build](https://github.com/emulebb/emulebb-build/actions/runs/48030892234)
produced the native musl archive for `7adc8f94` but stopped at the input
check. The diagnostic omitted `RELEASE_CHANNEL`, so the producer used its
`candidate` default. The corrected
[hosted replay](https://github.com/emulebb/emulebb-build/actions/runs/48034747166)
selected the Nightly channel explicitly and completed native package production
on the same source. Independent readback verified the native musl producer,
the derived Arch package, their manifests and SBOM, and the full-system
guest receipt from artifacts `16158555716`, `16158646456`, and
`16158779930`. The ARM64 QEMU guest ran without a network interface and
passed all 16 parallel 4 MiB transfers, restart checks, uninstall with
17 profiles retained, and graceful shutdown. The package SHA-256 is
`0d9002e4aa162184c0b6995e6bda523c25da365fe3a35cfcb322a3767a8f189b`.
The proof covers Rust `7adc8f94` and its exact diagnostic package. The
official same-run qualification remains a separate release gate.

On 2026-12-08, the exact PE32 ZIP from the [December 8 Actions run](https://github.com/emulebb/emulebb-rust/actions/runs/47976610177)
passed the local QEMU replay on native 32-bit Windows 10 LTSC build 19044.
The fresh-profile smoke verified REST and WebUI, 16 parallel fixture transfers,
profile restart, and graceful daemon shutdown. The verified ZIP SHA-256 was
`1b5de608c03c9c3df076e1644a2e865625dbafd39da38ef7992371ddab0705ae`.
The replay was started interactively. The unattended same-run production
receipt remains pending.

The unattended local replay of the same ZIP started from a fresh overlay
and shut the guest down on its own. The cold disk check passed. During the
16-transfer fixture, one fully received download entered Failed while
delivering. The retained logs show transfer-persistence admission pressure
and a delivery retry without a resident storage view. Keep the Windows x86
publication gate closed until a fresh unattended lifecycle passes.

On the same day, a fresh unattended replay of the locally built
`56f36ec1` ZIP passed on Windows 10 LTSC x86 build 19044 after the delivery
recovery fix. It completed all 16 hash-verified fixture transfers, retained the
profile across restart, and shut down without keyboard input. QEMU and the
cold disk check both exited with code zero. Builder independently verified
the native receipt against ZIP SHA-256
`6bb512b3a2bfecf7d266e8945bbf7a8cc70cd5fd9ebda6358d3ba5a9156ff1b9`.
The published release still requires proof of the exact hosted package from
the same Nightly run.

| Work | Maintained entry point and proof |
| --- | --- |
| Portable GNU producer | Builder `package-rust-linux-port` and `package-rust-linux-port-ci` stage an archive and exact source and ABI metadata. |
| FreeBSD producer | Builder `package-rust-freebsd-port` and `package-rust-freebsd-port-ci` verify the selected official sysroot and the archive ABI. Native QEMU proof remains separate. |
| GNU and FreeBSD guest replay | Build Tests `python -B -m emule_test_harness.portable_guest_replay TARGET --help` selects a declared guest, the pinned boot inputs and a fresh overlay. Its serial reader recognizes guest shutdown separately from lifecycle success. |
| PPC64LE, IBM Z, and i686 fixture media | Build Tests `python -B -m emule_test_harness.portable_cidata_media TARGET --help` validates the original disc and rebuilds it with the selected package and Git inputs. |
| ARMv7 and RISC-V64 initramfs | Build Tests `python -B -m emule_test_harness.portable_initramfs_media TARGET --help` verifies the retained native guest archive and replaces the selected package and source inputs. Its digest feeds the portable guest runner. |
| LoongArch64 guest | Build Tests `prepare-loongarch-replay-media.py` and `smoke-loongarch-guest.py` retain the specific LoongArch boot path and use the shared serial receipt checks. |
| FreeBSD ARM64 media | Build Tests `python -B -m emule_test_harness.freebsd_arm64_replay_media --help` verifies the native package order and ISO member bytes. Native execution is a separate step in the portable guest runner. |
| ARM64 plain Compose and Gluetun replay | Builder `python -B -m emule_workspace.arm64_compose_replay --help` verifies the retained OCI archive, ARM64 child, both Debian inputs, and exact guest sources. Build Tests `arm64_compose_receipt` verified the retained local serial and host reports. |
| ARM64 Compose guest media | Build Tests `arm64_compose_media` seals both read-only discs. Run them with `portable_guest_replay arm64-compose`. The optional digest-pinned helper receipt permits an offline replay from a prepared parent. A fresh guest qualification is pending. |
| Packaged Gluetun profile initialization | Build Tests `python -B -m emule_test_harness.gluetun_profile_init --help` checks default and customized DNS and preservation across initializer reentry in an offline container. It uses an already loaded image. |
| Arch ARM64 guest | Builder runs the Build Tests `arch_arm_guest_smoke` module with the signed rootfs and offline dependencies. Direct kernel boot records the transaction, peer startup, lifecycle, and shutdown stages. |
| Windows 10 x86 guest | Build Tests `prepare-windows-x86-replay-media.py`, `run-windows-x86-replay.py`, and `read-windows-x86-replay.py` verify the PE32 ZIP and extract the exact native guest receipt. `control-windows-x86-replay.py` operates the isolated local replay. |
| Windows ARM64 Chocolatey guest | Build Tests `run-chocolatey-guest.py` verifies the native ARM64 interpreter and pinned MSI and catalog digests before calling the maintained lifecycle smoke. The current package downloads its payload from the published release over HTTPS. |
| F-Droid unsigned reproducibility | Builder `verify-rust-android-reproduction` can compare two independent unsigned universal APKs against their source-bound build receipts. The retained pair matched byte for byte. Production signing remains a separate qualification. |

For the Windows x86 hosted witness, use the empty `rust-release-x86` runner
group with access limited to the Rust repository and its reusable release
workflow on `main`. Configure a disposable Windows x64 runner in that group
with the retained QEMU tools and the licensed Windows 10 x86 base.

1. Assemble the local replay disc with `prepare-windows-x86-replay-media.py --provision-startup`
   and boot a fresh provisioning overlay with `run-windows-x86-replay.py`.
2. Use `control-windows-x86-replay.py provision-startup` with the overlay's
   running receipt and inspect the guest's UAC prompt before approving it.
   The installer copies the maintained boot script into ProgramData and
   creates a SYSTEM task with a startup trigger.
3. After the guest shuts down, use `seal-windows-x86-startup-base.py` to
   flatten the provisioning overlay to a new standalone base, compare its
   sectors, and check its disk integrity. Keep the original licensed base
   and the new receipt.
4. Assemble a regular read-only replay disc and boot a fresh overlay with
   `run-windows-x86-replay.py --unattended`. Before registering the runner,
   verify the serial lifecycle receipt and the clean guest shutdown and cold
   disk check with no keyboard input.

Configure the runner process with `EMULEBB_WINDOWS_X86_QEMU_DIR`,
`EMULEBB_WINDOWS_X86_BASE`, `EMULEBB_WINDOWS_X86_BASE_RECEIPT`,
`EMULEBB_WINDOWS_X86_TOOLS`, and `EMULEBB_WINDOWS_X86_TOOLS_RECEIPT`.
Store those paths and the associated media with the operator. Deregister the
temporary Windows runner after the release. The expanded Nightly requires
same-run receipts for Arch Linux ARM64, native Windows 10 x86, IBM Z Linux
s390x, and LoongArch64 Linux GNU alongside the base matrix.
The generated optical disc and writable overlay are placed beside the
verified guest base.

Before dispatching expanded publication, run this check from the exact Rust
checkout with the operator's authenticated GitHub CLI:

```powershell
python -B tools/check_release_access.py --windows-x86-runner
```

The check requires the restricted group, Rust repository, exact release
workflow allowlist, and an idle online Windows x64 runner. Keep runner-group
administration credentials on the operator host.

Use the signed November 30 Debian LoongArch64 media retained by the Builder
intake. Register the one-shot Windows x64 intake runner in
`rust-release-loongarch-media`, restricted to the Builder repository and
`rust-loongarch-media-intake.yml` on `main`. Set
`EMULEBB_LOONGARCH_MEDIA_INPUT_ROOT` in the runner process to a directory
containing the ISO as `debian-testing-loong64-netinst.iso`, plus
`SHA256SUMS` and `SHA256SUMS.sign`. The Rust workflow's optional
`EMULEBB_LOONGARCH_MEDIA_READ_TOKEN` needs Actions read access to Builder
for the cross-repository ZIP. The media artifact expires after seven days.
Remove the intake runner after the upload.

The retained ISO SHA-256 is
`971bd671f5b55bfd36901ec18d729ca457c213127308f759f34907e7f56e79b3` and its
Debian-signed checksum list SHA-256 is
`61ee4785e5fe88ce71e79695464b46c66918a6b76035af59121c0c3001d43c42`.
Pass those values as `loongarch_iso_sha256` and `loongarch_checksums_sha256`.
Pass the successful Builder run ID, exact artifact ID, and artifact ZIP
SHA-256 as `loongarch_media_run_id`, `loongarch_media_artifact_id`, and
`loongarch_media_artifact_digest`. Use the retained artifact while it is live.
The release workflow verifies the selected intake, compares both digest
selectors with the pinned intake workflow, and checks authenticated archive
download access before starting release packaging.
The LoongArch64 lane verifies Debian's signature and the ISO independently
before installing the guest and testing the exact candidate archive.

The Stable preflight computes the required public filenames from the pinned
release validator. Stable sealing requires the approved package inventory and
the verified direct and NAS Compose bundles with their receipts. The
controlled Gluetun matrix remains a release gate. The public Gluetun bundle
requires independent real-provider qualification.

### Release preparation follow-ups

- Have the protected media intake emit a versioned selector receipt with its
  artifact identity and content hashes. The early gate can consume this
  receipt directly. Keep Debian signature verification in the guest-media
  workflow.
- Bind rehearsal dispatch to the expected source and provider revisions at
  admission, and retain the returned run ID and attempt in the handoff.
  Delayed exact-source selection and transient status API responses previously
  forced coordinator restarts and delayed safe companion-pin updates.
- Reuse verified guest staging where exact inputs and ownership match. The
  duplicate local OpenBSD ARM64 rehearsals tied up two mechanical disks until
  the hosted proof finished. Keep a fallback staged only when the primary
  runner is unavailable or its observed progress warrants parallel recovery.

### Check GNU-port inputs before a full guest run

Run the existing Harness CI LoongArch verifier smoke when changing the
verifier, serial reader, or its runner setup. It runs the verifier CLI
against a small evidence archive and checks that missing inherited workspace
state fails before a receipt is written.

Use the GNU port preflight option in Builder's **Rust distribution
candidates** dispatch to select IBM Z or LoongArch64 before a package and
guest rehearsal. For LoongArch64, supply the exact
Harness SHA and independently selected ISO and signed checksum list digests.
Add the retained Builder artifact selectors when qualifying that intake path.
The preflight verifies the media and host tools without booting a guest.
For IBM Z, it probes the actual s390x QEMU machine and fetches the SHA-256
pinned cloud image and offline packages. To check the GNU producer's
lockfile inputs locally, use Builder's `preflight-rust-linux-port --target
<target> --check-dependencies` with the selected source set.

Keep one owner for each independent port and one integrator for shared
Builder code, provider pins, and release dispatch. Give each port owner a
disjoint checkout or serialize writes to a shared one. Report the first
failed stage, exact source and companion SHAs, shortest reproduction,
and the evidence used to verify the repair. Diagnostic readiness is
separate from the exact package, fresh guest, and release seal gates.

### Recover a failed Nightly attempt

Inspect the existing run from the Tooling checkout. The status command marks
a cancelled job as `hosted-runner-assignment` when GitHub reports a failed
hosted runner assignment and no runner steps ran. Cancellations without that
evidence need separate inspection. For test, dependency, or artifact failures,
inspect the reported step and its evidence before deciding whether to retry.
The Dec 9 Nightly recovered from Maven Central rate limiting, a hosted macOS
runner assignment cancellation, and a transient Android 16 guest visibility
failure. [Publication run](https://github.com/emulebb/emulebb-rust/actions/runs/48263889747/attempts/3)

```powershell
python -B scripts/gh-actions-status.py --repo emulebb/emulebb-rust --run <run-id> --once
python -B scripts/gh-actions-status.py --repo emulebb/emulebb-rust --run <run-id> --attempt <attempt> --retry-job <job-id>
```

Wait until the current attempt is complete. A failed attempt prints the exact
retry coordinates. A successful attempt can include a failed optional lane and
displays its evidence without a retry prompt. Retry requests are explicit and
target the failed job and its dependents in the same workflow run. If GitHub
does not confirm the request, observe that run before submitting it again.
Successful jobs can be reused only within that run where the existing
provenance checks admit them.
The candidate seal and publication jobs still need their required current-attempt
proof. A source change requires a new exact-source run.

Verify an unpublished rehearsal with `--candidate-pr <pr-number>` and a
published run with `--publication-tag <exact-tag>`. Source CI, CodeQL, and
Optional Platform CI must be green for the exact full Nightly source. Expanded
publication also requires its four port receipts. The scheduled persistence
qualification is a separate campaign. Its preflight transfer stall is tracked
in [#351](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7543561161).

1. Dispatch the exact ready Rust PR branch with `publish=false`,
   `force=true`, `rehearse_optional_distributions=true`, and all five
   media inputs. Verify the candidate includes Arch ARM64, IBM Z, and
   LoongArch64.
2. After the merge and required source checks, dispatch `main` with
   `publish=true`, `force=true`, `require_phase3_ports=true`, and the same
   five media inputs. The protected Windows x86 guest runs in this publication
   and must supply its native lifecycle receipt before the seal succeeds.

[Arch ARM64 diagnostic](https://github.com/emulebb/emulebb-build/actions/runs/48153440747) ·
[IBM Z diagnostic](https://github.com/emulebb/emulebb-build/actions/runs/48153440883)

### Hosted Gluetun recovery

The December 8 Nightly source `a983370f` passed the controlled recovery
workload against the exact Debian image published by that run. The native
x64 and ARM64 receipts each cover two consecutive tunnel resets with VPN
Guard off and two with it in block mode. The tunnel interface index and
IPv4 address changed on every reset. The same daemon process kept serving
authenticated REST and recovered eD2K High ID, a verified Kad exchange,
and finite TCP and UDP NAT-PMP grants. The probes observed zero off-tunnel
peer or discovery DNS packets during the outages. They also verified
manual disconnect, Kad cold restore from SQLite, and deliberate contact
clears. The independently verified receipts are in
`gluetun-hosted-47976610177/verified-matrix.json` under the Phase 3 reports.
[Hosted Nightly](https://github.com/emulebb/emulebb-rust/actions/runs/47976610177)

An exact real-provider recovery receipt is still required to publish the
Gluetun example. The earlier Hide.me observation used Nightly `27d5902a`.
The private diagnostic can still stop the containers and restart Rust to
rejoin the recovered namespace. The release path uses the authenticated
loopback control server in an isolated Compose project to stop and start
only OpenVPN. It requires a new `tun0` interface index, the original daemon
and namespace, continuous authenticated REST, eD2K High ID, open and connected
Kad, new TCP and UDP NAT-PMP grants, and zero off-tunnel peer or discovery DNS
traffic. Use a private OpenVPN configuration with one explicit numeric
IPv4 remote so the capture can identify the exact provider carrier. The
public receipt carries only allowlisted facts and exact release identities.
The new path passed focused tests and an exact Compose render check. It
still needs a live run against the selected Hide.me endpoint.
[Gluetun v3.41.3 control route](https://github.com/qdm12/gluetun/blob/v3.41.3/internal/server/vpn.go)

The December 8 OCI archive, staged provider authority, and both controlled
reports passed a second readback from the original Actions artifacts.
`gluetun-hosted-47976610177/provider-input-readback.json` records their exact
identities under the Phase 3 reports. That historical candidate specifies
its original Harness. Select a new candidate with the in-place Harness pin
to qualify a provider release receipt.

### Chocolatey catalog preparation

`prepare-rust-windows-catalogs` packed and read back the candidate for the
[December 8 Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261208.ga983370f)
on 2026-12-08. It bound both public Windows ZIP SHA-256 digests, verified the
NuGet package metadata and embedded installer recipe, and recorded the
`.nupkg` hash in `candidate.json`. The candidate has the Windows x64 and
ARM64 payloads. The [hosted Chocolatey matrix](https://github.com/emulebb/emulebb-build/actions/runs/48025738885)
passed on native Windows x64 build 26100 and ARM64 build 26200. Both guests
installed the same `.nupkg`, verified the WebUI and authenticated REST,
resumed and hash-verified a 12 MiB transfer with the same profile, and
uninstalled with the profile retained. The qualified package SHA-256 is
`e857b11ddc68c9b280479f0b8050a779a4bad3f6877d9b66a0537bcad873f204`.
Use the qualified package bytes for further checks.

Use the December 8 release as the upgrade and rollback baseline once a
second exact release with unchanged schema 147 is available. The December 5
release uses schema 136 and belongs to a separate fresh-profile test. Verify
that both exact catalog packages preserve the profile and the already
downloaded file through upgrade, explicit rollback and uninstall before
submitting to the Chocolatey Community Repository. Catalog submission and
moderation come after these checks.

Set `chocolatey_only` and `chocolatey_update_rollback` in Builder's manual
Rust distribution workflow and select the newer published Nightly. The
workflow installs the retained December 8 package before upgrading. It uses
the original package from artifact `16150743593`, scheduled to expire on
2027-03-08 at 09:04 UTC. Both runners must return an `update-rollback-proof`
artifact covering the same release pair. A local copy of the original
package remains in the Phase 3 evidence archive.

The Phase 3 Rust branch at `2601cdca` has the same schema-147 definition
and schema source tree as the December 8 baseline. After publication,
check the schema and public ZIP digests again using the final release.
Retain the packed candidate and two native transition receipts with
the catalog review. Windows 10 x86 qualification uses a separate ZIP and
does not add an x86 payload to this Chocolatey package.

Builder `d878b45` adds the official HTTPS PNG to the nuspec for Chocolatey
moderation. A local Chocolatey 2.7.5 pack and Builder readback verified the
new metadata, the unchanged installer script, and both unchanged Windows ZIP
digests. Its package bytes differ from the native baseline above. Use the
original baseline and test the new release's newly packed candidate on both
native runners.
[Chocolatey icon validation](https://docs.chocolatey.org/en-us/community-repository/moderation/package-validator/rules/cpmr0033/)

| Candidate | Local evidence | Hosted outcome and remaining gate |
| --- | --- | --- |
| Debian and plain Compose | Rust `7da3b9d2` passed authenticated operation, transfer, restart or replacement on both architectures. The x64 migration preserved a compatible Ubuntu profile. OCI index `sha256:d9b26e287e6ede31eb847b05b19f02e59129523a915ad9219d267af8557bd64c`. | The December 8 Nightly published native Debian OCI and plain Compose proof for x64 and ARM64. Qualify Gluetun against its separate controlled tunnel and recovery workload. |
| Arch ARM64 | Rust `aff460bf` passed a signed offline Pacman transaction and native guest lifecycle. | The [fixed-source diagnostic](https://github.com/emulebb/emulebb-build/actions/runs/48034747166) passed the full guest lifecycle on `7adc8f94`. Require the same proof on the next Nightly's own package. |

The following work returns in Distribution Phase 3 after operator selection.
Retain the current implementation and local proof for each lane.

| Held lane | Retained evidence and re-entry |
| --- | --- |
| GNU portable Linux | Exact `7da3b9d2` guests verified 16 transfers and restart on RISC-V64, ARMv7 hard float, PPC64LE, IBM Z and LoongArch64. ARMv7 also wrote beyond 4 GiB. i686 completed 10 of 16 transfers and remains unqualified. Wire exact-package full-system proof and admission into a hosted Nightly before attaching these archives. Reproduce the i686 source wait before admission. |
| Native Windows 10 x86 | Native LTSC build 19044 passed the exact `7da3b9d2` PE32 ZIP workload and the unattended replay on `56f36ec1`, including 16 parallel transfers. Resume with a trusted same-run native Windows 10 x86 receipt for the hosted ZIP. |
| FreeBSD x64 and ARM64 | Retain the earlier x64 ABI and ARM64 archive lifecycle receipts. Build and qualify both current archives and their UFS, routing, shutdown and service behavior under [#229](RUST-FEAT-059.md). |
| Gluetun | [Native hosted recovery](#hosted-gluetun-recovery) passed on x64 and ARM64 with Guard off and in block mode. Qualify automatic recovery against a real provider with the exact candidate before publishing the example. The [earlier Hide.me observation on a Pi](#raspberry-pi-with-gluetun-on-2026-12-06) required a daemon restart. |
| Android and F-Droid | Preserve the exact Android 9 x86 debug startup and supplemental retail evidence. Resume release x86 transfer, restart and signing, fresh-profile signed SHIELD TV Pro proof, and production-signed F-Droid reproduction under [#226](RUST-FEAT-056.md). |
| Chocolatey | The same December 8 candidate passed native x64 and ARM64. Qualify upgrade and rollback with a compatible version pair before catalog submission. |
| Further target screening | Return to the first missing verified toolchain or runtime for each candidate. Preserve independent appliance [#228](RUST-FEAT-058.md), Chromebook [#230](RUST-FEAT-060.md) and other Unix [#231](RUST-FEAT-061.md) qualification. |

The current serial reader recovered the IBM Z systemd power-off marker
from the unchanged Phase 2 console and reconstructed the original package
receipt byte for byte. It also confirmed LoongArch64 power-down and matched
that receipt after normalizing JSON formatting. Both original runs recorded
clean QEMU exits, clean cold disk checks, and unchanged bases. The independent
payload readbacks verified all 16 transfers and 9,728,000 retained bytes after
restart on each target. LoongArch64 conservatively left one delivery unowned.
The evidence is bound in `phase-2-7da3b9d2-portable-serial-readback.json` under
the Phase 3 reports. The maintained IBM Z media builder now generates its
NoCloud fixture from tracked sources and 14 hash-pinned Ubuntu packages.
It requires the exact Actions repository, workflow, run, and attempt when
admitting a hosted Nightly archive. The tracked fixture passed a media
readback with the retained `7da3b9d2` package. A hosted Nightly still needs
a fresh guest run on each same-run archive and a hosted LoongArch64 fixture
with independently verified artifact bindings.

Builder's manual `ibm_z_source_sha` mode builds a GNU package and schedules
the full-system replay from that exact Actions attempt. It uses the pinned
Ubuntu Noble IBM Z cloud image and its offline tool packages. The first run
selected Rust `fd9353d6` and retains diagnostic evidence separately from
Nightly publication.
[Hosted IBM Z diagnostic](https://github.com/emulebb/emulebb-build/actions/runs/48040120894)

The retained failure log from the next run identified `core_detect` as a
missing AMD64 host build dependency during offline Cargo compilation. A
locked-fetch replay reproduced the missing dependency with the IBM Z target
alone and fetched it when the AMD64 host target was included. Builder
`c87e47f` now fetches both targets and compiles offline. The corrected hosted
retry uses the same Rust source.
[Retained failure](https://github.com/emulebb/emulebb-build/actions/runs/48040637273) ·
[Corrected retry](https://github.com/emulebb/emulebb-build/actions/runs/48042026822)

The corrected retry produced the IBM Z GNU archive. Independent readback
verified the Actions artifact digest, the archive, manifest and SBOM hashes,
and the exact source. The QEMU job stopped during host setup because Ubuntu
24.04 packages the s390x emulator separately. Builder `f245313` installs
`qemu-system-s390x` and records the package and tool versions. The next
run passed with native s390x on Ubuntu 24.04. It verified authenticated
REST and WebUI assets, one direct transfer with restart, all 16 parallel
4 MiB transfers, daemon and guest shutdown, and the cold disk check.
Independent readback verified the archive, manifest, SBOM and the exact
receipt recovered from the guest console. The archive SHA-256 is
`785a3f9ad524f9b63229f97ae08625b77824a7d4b917f5196cca594d71dada8a`.
This qualifies the diagnostic archive from Rust `fd9353d6`. Nightly
publication still requires admission of its own archive and receipt.
[IBM Z guest retry](https://github.com/emulebb/emulebb-build/actions/runs/48044175736)

Builder `6bbc81f` adds a separate Actions job that verifies the exact
package and guest artifacts after replay. It reconstructs the package
receipt from the raw serial console, then checks same-attempt provenance,
the native ABI, transfer and restart evidence, and the cold disk result.
The verifier accepted the retained diagnostic artifacts and rejected an
altered smoke receipt that disagreed with the console.

The hosted package, QEMU replay, and independent verifier all passed on
December 8 for Rust `2601cdca`. The verifier confirmed the same-attempt
GNU archive, native s390x ABI, direct transfer and restart, parallel
transfer workload, and clean shutdown and disk check. The archive
SHA-256 is
`c571422dc7ec0d6d324b181fc31c5a0e5ada5992ae83e032c7decac8c77a915b`.
Readback of package artifact `16165512845` and guest artifact
`16165424700` reproduced the verified receipt in artifact `16166477130`.
The readback is retained under
`reports/distribution-phase-3/ibm-z-48055176557/`. Nightly admission
still needs proof for the exact asset produced by the publication run.
[IBM Z package, guest, and verifier](https://github.com/emulebb/emulebb-build/actions/runs/48055176557)

Build Tests `37113401` admits SHA-256-pinned Linux QEMU tools, firmware and
LoongArch64 fixtures. A retained real guest console verified the resealed
`7da3b9d2` manifest and SBOM, all 16 transfers and graceful shutdown. A
new Linux-hosted guest run is still required. Debian Trixie backports
supplies the x64 QEMU 11.1.3 host tools, the upstream firmware at QEMU
`005c61c0` matches the two original firmware inputs, and the signed
December 6 Forky snapshot retains the guest tool index. Build Tests
`730ebdf7` verifies the installed binary and firmware bytes before
checking QEMU's `virt` machine and `la464` CPU. These checks passed in
an isolated Debian 13 x64 container. Use the backports target and select
`qemu-system-misc`, `qemu-utils`, `qemu-system-common`, and
`qemu-system-data` at `1:11.1.3+ds-2~bpo13+1` so APT installs a
matching QEMU dependency set. The retained
November 30 Forky install ISO has no verified public immutable URL.
Qualify the current signed Forky installer as a new base or use the
retained installed disk, its installed NVRAM and its first-boot receipt.
[Debian snapshot](https://snapshot.debian.org/archive/debian/20261206T060000Z/dists/forky/InRelease) ·
[Forky weekly installer](https://cdimage.debian.org/cdimage/weekly-builds/loong64/iso-cd/)

Build Tests `verify-loongarch-install.py` reads the pinned installer and
first-boot serial logs and their QEMU exit records. The retained Phase 2
logs pass its checks for a finished unattended install, disk-only UEFI
boot, native `loongarch64`/`loong64`, an ext4 root, and clean shutdown.
Use this verifier on the new base before admitting a hosted package
replay.

The Builder distribution workflow can now run the install and first boot
alone. Build Tests `4bfa431b` verifies the selected Debian CD signature
and ISO, extracts the native EFI kernel and appends the locked-account
preseed. The readback of the retained November 30 ISO reproduced the
successful initrd byte for byte. The hosted run selects the signed
December 7 ISO at SHA-256
`313d1a109396ead11895f3ee9e6da86799144d0b780b1dee593e4b998bca283d`.
It records guest installation and first-boot evidence independently of
the eMuleBB package lifecycle.
[LoongArch installer run](https://github.com/emulebb/emulebb-build/actions/runs/48050602685)

The December 7 image stopped at Debian's interactive missing-modules
prompt. QEMU reached the 80-minute deadline before first boot. Readback
of the exact signed ISO showed an installer initrd for
`7.3.7+deb14-loong64` and 42 installer module packages for
`7.3.8+deb14-loong64`. Build Tests `2418d10d` now checks the installer
ABI against the package index before QEMU. It rejected that exact image
and accepted the retained November 30 image with matching `7.3.6`
modules. Select signed media with a matching installer ABI for the next
hosted attempt. The retained full-system November evidence stays valid
for its original package and media.
[Failed installer evidence](https://github.com/emulebb/emulebb-build/actions/runs/48050602685/artifacts/16169805160)

On December 8, Debian's daily GRUB, GTK and netboot installer builds also
failed. The GRUB log still requested `7.3.7+deb14-loong64` modules that
APT could no longer locate. The signed weekly netinst checksum still
identified the failed December 7 image. Wait for replacement signed
media that passes the ABI check before spending another hosted run.
[Daily build overview](https://d-i.debian.org/daily-images/loong64/20261208-00:02/overview.log) ·
[GRUB build log](https://d-i.debian.org/daily-images/loong64/20261208-00:02/build_cdrom_grub.log) ·
[Weekly signed checksum list](https://cdimage.debian.org/cdimage/weekly-builds/loong64/iso-cd/SHA256SUMS)

The official June netboot mini ISO has matching `7.0.13` installer modules
in Debian's signed June 29 Forky snapshot. Its SHA-256 is
`6a8338419b129c87488c14570f704c4737e5d9c51502760f9f532a81433e164b`.
Using it would require a separate archive-signature check and a networked
installer pinned to the immutable snapshot. The existing offline CD test
uses disc modules and disables the guest network during installation. The
June media remains a diagnostic option pending installation, cold boot and
exact archive replay with the current test toolset.
[Official mini ISO](https://snapshot.debian.org/archive/debian/20260629T100000Z/dists/sid/main/installer-loong64/20260628/images/netboot/mini.iso) ·
[Signed Forky snapshot](https://snapshot.debian.org/archive/debian/20260629T100000Z/dists/forky/InRelease)

The optional `loongarch_source_sha` mode adds an exact GNU archive and
full package replay to the same workflow. It consumes the direct GitHub
artifact from that attempt, stages the pinned 95-package Debian tools
disc from a signed snapshot, and seals the source, manifest, SBOM and
OpenAPI contract into the package fixture. The replay uses a fresh
overlay of the newly installed disk. The runner retains the install and
runtime receipts under the same workflow identity. The hosted package
lifecycle remains a separate check from the install-only run above.

The package job for Rust `2601cdca` passed in run `48052215006`,
attempt 1. Readback of artifact `16163359222` verified the archive,
manifest, and SBOM against the exact run and source. The GNU archive's
SHA-256 is
`b3ec7c79acf3f48cad6f896e05eb722661db158fe6d7161f964f2e5fccb87a54`.
The install in that run hit the same ABI mismatch and stopped before
package execution. The run retained the exact archive independently of
the failed guest setup.
[LoongArch package and guest run](https://github.com/emulebb/emulebb-build/actions/runs/48052215006)

On December 8, Build Tests `0cb51016` replayed that exact hosted archive
on a local overlay of the retained November Debian guest. The native
LoongArch64 executables, authenticated REST and WebUI, direct transfer
and restart, and all 16 parallel 4 MiB fixture transfers passed. QEMU
exited after guest shutdown, the cold overlay check found zero errors,
and the guest base was unchanged. A second readback decoded the raw
serial log and matched the saved receipt to the hosted archive,
manifest, and SBOM. The receipt is retained in
`reports/distribution-phase-3/loongarch-48052215006/local-replay/verified-local-replay.json`.
Final Nightly qualification still requires compatible signed installer
media and a package receipt from the publication run.
[Retained-package replay tooling](https://github.com/emulebb/emulebb-build-tests/commit/0cb51016)

The local evidence set binds Rust `7da3b9d280d43a17fd3cd924269f590696a56b5d`,
Builder `48d77591f02f9908fd481007827b48984f09c9d9`, Build Tests
`02e871c3f84d1e840b7f4e5aa430931fc3151299`, and Tooling
`4488fcc6f231185b93cfdce07081f203b0ea8ac5` where the receipt identifies those
inputs. The constituent hashes and exact exceptions are recorded in the
workspace output `reports/distribution-phase-2/PHASE-2-EVIDENCE-INDEX.json`.
The hosted branch check tested Rust `c46a494f`.
[Hosted baseline](https://github.com/emulebb/emulebb-rust/actions/runs/47536125293) ·
[Published December 5 Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261205.g27d5902a)

The published candidate at Rust `27d5902a` binds ten passing native package
cases to the release asset and report digests. These cover Windows x64 and
ARM64 ZIPs, Linux x64 and ARM64 DEBs, AppImages and musl archives, and Intel
and Apple Silicon DMGs. Each case passed REST startup, WebUI asset serving,
local transfer and graceful shutdown. The two Universal2 receipts also match
the same DMG and its manifest and prove the native slice on each CPU. The
rendered-browser result in these receipts is specific to the Windows x64 ZIP.
[Producer run](https://github.com/emulebb/emulebb-rust/actions/runs/47514050155)

The published signed Android APK also passed a
[physical SHIELD uptime checkpoint](RUST-FEAT-056.md#shield-tv-pro-standby-on-2026-12-06)
of 26 h 16 m 40 s with a reachable WebUI during the sampled standby.

The local release-input plan for Rust `fc648818b7524fe9c960a719be82ba1ae60c82ed`
is `reports/audit-consolidation/release-input-plan-fc648818.json` in the
workspace output. Hosted OCI production requires the native package manifest's
Builder commit to equal the OCI Builder checkout. Advancing only the OCI
checkout would fail that identity check. Select the approved provider and its
matching prepared image, then verify package and OCI producer identity on the
combined inputs before the unpublished rehearsal.

### Raspberry Pi with Gluetun on 2026-12-06

Operator observation at approximately 16:30 UTC on a **Raspberry Pi 3 Model B
Rev 1.2**, Debian 13 ARM64. The published Alpine Nightly from Rust
`27d5902a` ran behind Gluetun v3.41.3 and Hide.me OpenVPN.
[December 5 Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261205.g27d5902a)

- eMuleBB had been healthy for 17 h since its restart. Gluetun had been
  healthy for 42 h. Authenticated REST showed eD2K High ID, Kad open, VPN
  Guard clear, and two eMuleBB-managed NAT-PMP leases covering TCP and UDP.
  Session upload was 2,984,619,911 bytes (2.8 GiB). The service was idle at
  the final check.
- The host sample showed 66.6 °C, 580 MiB available RAM, and 92 GiB free.
  Firmware flag `0x20000` recorded an earlier CPU frequency cap. The cap was
  inactive at the time sampled.
- After a Hide.me reset, Gluetun recovered while eMuleBB remained blocked
  waiting to rebind. Restarting only eMuleBB restored both peer networks
  and both leases. Automatic rebind on the real tunnel remains unverified.

## Phase 2 target and guest preflight

Compare `rustc +1.98.1 --print target-list` with
`rustup target list --toolchain 1.98.1`. Verify installed Rust std, a
matching C linker and sysroot, and emitted ABI independently.

| Target | Matching toolchain and guest screen |
| --- | --- |
| Linux RISC-V 64, ARMv7 hard float, x86 | Check the selected GNU or musl sysroot and ELF ABI. Probe `qemu-system-riscv64 -machine virt`, `qemu-system-arm -machine virt` with a declared Cortex-A CPU, or `qemu-system-i386` against a vendor image for the selected ABI. |
| Linux ppc64le, s390x, loong64 | Check little-endian PowerPC, big-endian S/390, and LoongArch linker/sysroots separately. Probe `qemu-system-ppc64 -machine pseries`, `qemu-system-s390x -machine s390-ccw-virtio`, and `qemu-system-loongarch64 -machine virt` against selected images and firmware. Rust lists s390x musl without a rustup std component. Start with GNU or admit a separate std build. |
| Windows x86 | Check `i686-pc-windows-msvc`, the MSVC x86 toolset and Windows SDK. Audit PE32 and imports, then use a clean supported x86 guest. Record any WOW64 result separately. |
| Android x86 32-bit | Check the pinned NDK's x86 API 28 linker, `i686-linux-android` std, and a matching signed image or device. Inspect `ro.product.cpu.abilist32`, JNI ELF and actual process bitness. Existing x86_64 guest receipts leave 32-bit execution open. |
| FreeBSD x64 and ARM64 | Select a supported release and vendor-verifiable image for each CPU. Check `x86_64-unknown-freebsd` or `aarch64-unknown-freebsd` std and native compiler and dependencies. Qualify each VM or board and package/service path under [#229](RUST-FEAT-059.md). |
| illumos, NetBSD, OpenBSD | Screen x64 first with separate vendor images and `x86_64-unknown-{illumos,netbsd,openbsd}` link/runtime checks. Rust lists OpenBSD without downloadable rustup std. Keep distinct results and service qualification under [#231](RUST-FEAT-061.md). |

Before reserving a guest, check the emulator version, `-machine help`,
`-cpu help` or the matching Hyper-V/board management path. Verify the
vendor image signature, firmware, serial console and scratch capacity.
Check `/dev/kvm` access before recording KVM. A cross-CPU guest needs
full-system boot evidence. Retain the actual OS release, CPU/ABI,
dependency inventory, and authenticated startup and stop. Hosted jobs have
executed macOS Intel and Apple Silicon, Windows x64 and ARM64, and Linux
amd64 and arm64. The earlier host preflight found no full-system QEMU or
accessible KVM in WSL and no Hyper-V management service. The later local
full-system QEMU evidence is recorded at the Phase 2 checkpoint above.

### Independent OCI authority and Arch ARM64 qualification

Rust `61270e50` uses Builder `70a16633` for Debian and Alpine OCI
production, native proof and evidence assembly. The pinned native
package Builder and its prepared image still supply the package inputs.
Candidate assembly and publication verify the native package and OCI
Builder identities separately. The optional distribution workflow and
its checkout pin also select `70a16633`, which includes the full Arch
ARM64 lifecycle gate. The plain Compose workflow retains its own same-run
base artifact, manifest digest and source checks.

Builder passed 266 focused local Python checks. Rust passed 184
workflow, preflight and publication checks and 324 subtests. Debian,
Alpine, plain Compose and Arch ARM64 still require exact hosted artifacts
and same-run evidence before release admission.

### Native BSD qualification

Use FreeBSD 15.1, OpenBSD 8.0, NetBSD 11.1, and DragonFly BSD 6.4.2 for the
native package rows in the platform guide. FreeBSD, OpenBSD, and NetBSD each
have x86-64 and ARM64 jobs. DragonFly has an x86-64 job.

On the Builder topic branch, dispatch `rust-distribution-candidates.yml`
with the exact Rust and Build Tests commits and a dated Nightly version
that identifies the Rust commit. Select FreeBSD through
`freebsd_diagnostic_architecture`, NetBSD through `netbsd-x64` or
`netbsd-arm64`, and DragonFly through `dragonfly-x64`. For OpenBSD,
set `openbsd_harness_sha` to the Harness SHA for x64 or prefix the SHA
with `arm64:` for ARM64. Use the matching native runner. The jobs admit
the official boot image, seal the compiler and source inputs, and boot a
fresh guest against disposable disks. They install the package in the
guest, start the daemon manually on a fresh writable profile, verify
REST and the WebUI, shut the daemon down, and remove the package.
The guest return proves whether its writable profile survived removal.

For a native OpenBSD, NetBSD, or DragonFly upgrade replay, dispatch
`rust-distribution-candidates.yml` with `bsd-openbsd-upgrade`,
`bsd-netbsd-upgrade`, or `bsd-dragonfly-upgrade` in
`freebsd_diagnostic_architecture`. Supply the exact candidate Rust and
Harness SHAs in `freebsd_arm64_source_sha` and `freebsd_arm64_harness_sha`,
with the corresponding dated Nightly in `release_version`.
The first job builds the earlier schema-147 package from the recorded
portability-backport commit on `feature/distribution-phase-4-bsd-schema147`.
The second job admits that same-run artifact and source before it
installs, upgrades, and rolls back the package in the matching x86-64 guest.
Use `bsd-dragonfly-baseline` to validate its earlier package independently.
FreeBSD x86-64 uses the existing `x64-upgrade-rebuild` diagnostic.

Keep the Actions run URL, artifact ID and digest, exact source and Harness
SHAs, guest version and CPU, and sanitized package and lifecycle receipts.
The final Stable seal requires all seven package byte pairs and an
x86-64 native upgrade receipt for each family. Keep the raw guest serial
logs and writable guest disks in their managed output locations.
