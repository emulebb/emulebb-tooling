---
id: RUST-FEAT-157
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/410
title: Prepare optional platform packages through GitHub builds
status: OPEN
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
| Windows | Generate a Scoop manifest, WinGet manifests and Chocolatey package against the complete x64 and ARM64 ZIPs. Qualify Scoop first under #324 and verify clean startup under #342. Exercise install, upgrade, rollback and profile retention on both CPUs. |
| DEB | Use the existing assets. Verify Debian 13 and Ubuntu 24.04 on x64 and ARM64. |
| Fedora | Build Fedora 45 RPMs on x64 and ARM64. Retain generated runtime dependencies, verify DNF install and remove, then run the installed daemon smoke. |
| Arch | Validate the x86_64 PKGBUILD and pacman lifecycle first. Qualify Arch Linux ARM separately. |
| Alpine | Build and verify the native APK on x64 and ARM64 using the static musl payload. |
| OpenWrt | Use the 25.12 x86_64 SDK to build the distinct router APK. Test a native VM with mounted profile and payload storage, TCP/UDP, restart and memory evidence. ARM64 hardware follows. |
| NAS | Use the digest-pinned Compose template and qualify one appliance under #228 before adding Synology, QNAP, TrueNAS SCALE or Unraid claims. |
| macOS | Assemble Universal2 from source-matched Intel and Apple Silicon packages. Verify compatible deployment targets and execute both slices natively. |
| F-Droid | Use the production app ID and upstream signer. Keep catalog metadata disabled while independently reproducing the unsigned build and qualifying a same-signer profile upgrade under #226. |

The Builder workflow **Rust distribution candidates** accepts an exact published
release version. Its jobs upload build artifacts for inspection. The NAS job
resolves that release's multi-architecture Alpine image to its registry digest.
The installed Linux harness also exercises REST, WebUI, transfers, restart and
profile preservation after package removal in a disposable guest.

For each published addition retain the package and exact source digests,
dependency inventory, SBOM, tested platform/CPU, installation flow and runtime
results. Package managers own installed files. Launch is explicit, and
operator data remains outside package ownership.

## Portable target screen

The pinned Rust 1.98.1 compiler lists the targets below. The next check for
each Linux CPU is a portable archive build with a matching linker and sysroot,
then SQLite, crypto and NAT checks on a matching runtime. No runtime evidence
exists for these additional targets yet.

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
- Scoop uses the selected x64 and ARM64 ZIP checksums. Qualify native installation,
  launch with an explicit external profile, compatible update, explicit rollback
  and removal with the profile and payloads retained.

Staging produces candidate files. For future Nightlies and Beta 3, use the
optional distribution admission step to bind passing lanes, their native
lifecycle evidence and exact bytes to the release manifest. Failed lanes
remain in Actions while the core release proceeds.

The Fedora rehearsal is opt-in through `rehearse_optional_distributions` on
an unpublished release workflow run that passes exact-source qualification.
It uses native Fedora x86_64 and aarch64 package lifecycle reports. The
candidate verifier covers a missing or mismatched optional architecture
receipt alongside passing lanes. Enable publication only after the hosted
rehearsal and native lane evidence pass. Automatic NAS and Scoop lifecycle
jobs remain outstanding. The generic NAS bundle and Scoop manifest were
staged locally from the verified `gab3ba9ae` Nightly inventory.
