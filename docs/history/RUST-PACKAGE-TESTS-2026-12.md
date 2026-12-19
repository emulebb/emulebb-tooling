---
title: eMuleBB Rust package tests from December 2026
description: Dated installation, device, and runtime receipts retained for release engineering.
robots: noindex,follow
search:
  exclude: true
---

# Rust Package Tests From December 2026

For current downloads and installation, see the [platform guide](../products/emulebb-rust/reference/GUIDE-DOWNLOADS-PLATFORMS.md).

## Dated Proof, Not A Blanket Support Claim

The package rehearsals used both released and retained Nightly assets.

| Artifact | Exact package rehearsal |
| --- | --- |
| Windows 10 x86 ZIP from `1881bf51` | Local rehearsal on December 6, 2026 in a native 32-bit Windows 10 Enterprise LTSC 2021 guest, build 19044. The exact ZIP served its WebUI assets, passed authenticated REST, retained a verified 12 MiB transfer across restart, completed 16 parallel hash-verified deliveries, and shut down cleanly. [Windows package tracking](https://github.com/emulebb/emulebb-rust/issues/342) |
| Debian packages from `ab3ba9ae` | Debian 13 and Ubuntu 24.04, both x64 and ARM64. Native package-manager install, authenticated runtime, removal, and profile retention. [Run](https://github.com/emulebb/emulebb-build/actions/runs/47324249167) |
| AppImage and static musl archives from `66932609` | Ubuntu 24.04 on x64 and ARM64. AppImage FUSE mount and unmount, authenticated runtime, and platform CA validation for static musl. [Run](https://github.com/emulebb/emulebb-build/actions/runs/47326263569) |
| Arch x64 and Alpine x64 and ARM64 candidates from `ab3ba9ae` | Native package-manager install and authenticated runtime in matching QEMU guests, removal, and profile retention. [Run](https://github.com/emulebb/emulebb-build/actions/runs/47326762322) |
| Fedora 45 RPM candidates from `66932609` | DNF lifecycle passed on native x64 and ARM64 with the original Nightly GNU payloads. The workflow retained the RPMs and reports. [Run](https://github.com/emulebb/emulebb-rust/actions/runs/47328367625) |
| OpenWrt 25.12.6 candidates from `ab3ba9ae` | The x64 and `armsr/armv8` ARM64 firmware guests passed APK installation, authenticated WebUI, TCP and UDP peer checks across two boots, and profile retention after removal. [x64 guest receipt](https://github.com/emulebb/emulebb-build/actions/runs/47331016630/artifacts/15840811181) · [ARM64 guest receipt](https://github.com/emulebb/emulebb-build/actions/runs/47335520624/artifacts/15840098560) |
| Universal2 candidate DMG from `ab3ba9ae` | One identical DMG ran natively on macOS 15.7.9 Intel and 15.8.2 Apple Silicon. [Run](https://github.com/emulebb/emulebb-build/actions/runs/47321033270) |
| Generic NAS Compose from `ab3ba9ae` | Both `amd64` and `arm64` passed mount ownership, read-only share access, authenticated WebUI, TCP and UDP peer checks, and transfer resume through restart and container replacement. Vendor-specific deployments need separate evidence. [Run](https://github.com/emulebb/emulebb-build/actions/runs/47334029698) |
| Synology DSM and QNAP QTS from Stable 0.1.0 | Both CPUs passed static package checks. Check the release notes for hardware lifecycle results before relying on a vendor package. [Stable assets and checks](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0#additional-packages) |

Published nightly
[`0.1.0-beta.2.nightly.20261110.g78f74541`](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261110.g78f74541)
binds product and workflow source `78f74541ad9985ccc5cfe6987e1c2e3b41134249`.
[Run 42761216405, attempt 2](https://github.com/emulebb/emulebb-rust/actions/runs/42761216405/attempts/2)
completed 31 jobs and published 81 assets, including both native Android shell
archives. GitHub's automatic source archives are additional, separate files.

Eight native/musl package reports cover startup, API/WebUI assets, a synthetic
local transfer, partial restart and shutdown on their native hosted CPU/OS.
Public discovery was disabled for those local tests. Rendered-browser proof is
recorded for Windows x64; asset checks on other platforms are not equivalent.
Native OCI smoke/security evidence covers Ubuntu/Alpine on both CPUs under its
configured policy, not a zero-vulnerability guarantee.

Independent publication verification checked small metadata/hashes and registry
objects; it did not locally execute the large packages or pull image layers.
Later main revisions need their own publication evidence. Deep public-network
evidence is concentrated on Windows/Linux x64. None of this proves current-head
100k-file performance, long-soak reliability, universal minimum-OS support or
universal Android device operation or Termux runtime support.

### Storage-mode emulator qualification

The three-ABI debug APK from Rust `4f60ccc3c8412c644ecf092d0ab7249bd54cb58e`
passed hosted x86_64 smoke on Android 9, 10, and 11 and on Android TV API 36.
Android 9–10 used app-managed folders. Android 11 used the public
`Download/eMuleBB` exchange folders with the grant. The TV guest used
app-managed folders and passed D-pad Start and Stop. All four ran the APK
with SHA-256 `be17309d531bf35ec9492e05eb260841ad4831a1c217729857131711161c1a2c`.
The retail results below are from an earlier debug build.
[Hosted smoke](https://github.com/emulebb/emulebb-build/actions/runs/47375458245)

### Retail smoke on 2026-12-04

- **NVIDIA SHIELD TV Pro (2019), Android TV 11 (API 30).** The installer
  selected `arm64-v8a` from the three-ABI debug APK. TV launcher discovery,
  D-pad Start and Stop, and authenticated LAN WebUI passed. The daemon
  verified and delivered a 3.22 MiB download to app-managed Incoming.
  A separate manual all-files test passed sharing from public Downloads,
  verified delivery to public Downloads, and playback in a separate player.
- **Fire TV Stick 4K Max (2nd gen), Fire OS 8.1.8.6 (API 30).** The same
  debug APK selected `armeabi-v7a`. D-pad control, authenticated LAN WebUI,
  and app-managed delivery verified by the daemon passed. The completed
  job was retained after restart. In a separate shared-storage test, the
  Settings screen offered all-files access but the grant did not take
  effect. The daemon saved a verified file to public Downloads but could
  not share a pre-existing file from there. Playback remains unverified.
- **Samsung Galaxy A41 (Android 12, API 31) and Galaxy S22+ (Android 16,
  API 36).** Both selected `arm64-v8a` from the same debug APK. Each served
  authenticated REST and WebUI over the LAN, rejected unauthenticated API
  requests with HTTP 401, and delivered a verified 3.22 MiB download with
  the display dozing. Both WebUI listeners closed after shutdown.
- **Raspberry Pi, Debian 13 ARM64.** The published static musl archive passed
  authenticated REST and WebUI, graceful shutdown, and restart with the same
  profile. A direct LAN transfer delivered a verified 3.22 MiB file. A
  separate two-daemon test timed out waiting for a verified partial transfer.
  Partial-transfer resume on this Pi remains unverified.

Each phone returned HTTP 200 on all 100 authenticated status requests at
concurrency four. These are short, client-observed LAN latency samples.

| Device | Median | p95 |
| --- | ---: | ---: |
| Galaxy A41 | 26.4 ms | 77.0 ms |
| Galaxy S22+ | 24.0 ms | 36.5 ms |

The Android runs used the debug APK from Rust
`f0159e0c24b388cf23689bd1aed2ac15f1a17274` with package SHA-256
`009dbd8bfc840a043d357336eec8b3da6fe491b3b9f30aa09d9b79b11cf50f28`.
The [signed SHIELD standby check](#signed-shield-standby) used the December 5
Nightly with a retained profile. Fresh-profile signed lifecycle coverage, Fire
TV Stick HD and SHIELD tube runtime, and full-run transfer endurance remain
pending.
[Debug APK artifact](https://github.com/emulebb/emulebb-build/actions/runs/47318529664/artifacts/15835290329)

The Pi ran the ARM64 musl archive from Rust
`ab3ba9aee8b34e9bcfcb3bb9d210ff8386cf67f5` with package SHA-256
`d840364f2a30aef1146d3f56c2b1381b6d9b6759cd2e80d14683287dc0c74aa8`.
[Published Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261130.gab3ba9ae)

### Signed SHIELD standby

On December 6, 2026, a 2019 NVIDIA SHIELD TV Pro with Android TV 11 (API 30)
ran the December 5 signed Nightly APK as ARM64. At the final check the same daemon
had been running in the foreground service for 26 h 16 m 40 s. The LAN WebUI
returned HTTP 200 in standby with the display off. Transfer completion
throughout the run, USB storage and fresh-profile lifecycle remain unverified.
[Tested December 5 Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261205.g27d5902a)
