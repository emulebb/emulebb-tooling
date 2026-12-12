---
id: RUST-FEAT-060
workflow: github
product: emulebb-rust
phase: Phase 1
github_issue: https://github.com/emulebb/emulebb-rust/issues/230
title: Support ChromeOS through Android and Crostini lanes
status: OPEN
priority: Minor
category: feature
labels: [rust, chromeos, android, linux, packaging, portability, distribution-expansion]
milestone: post-beta-follow-ups
created: 2026-11-04
source: operator-approved universal-platform expansion 2026-11-04
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/230. This local document owns the durable engineering contract.

# RUST-FEAT-060 - Support ChromeOS through Android and Crostini lanes

## Distribution Intake Acceptance

This is optional environment expansion with unchanged phase ownership, not an
independent core Client or Beta 3 gate. APK/signing holds remain in force.

- [ ] Reuse existing GNU/musl and Android owners; do not create another daemon,
      protocol fork, Chrome extension or product-state authority.
- [ ] Qualify Crostini separately from the Android APK path. Native Android
      shell archive checks cover compilation and ELF properties.
- [ ] Qualify real Chromebook architecture/version/policy, storage exchange,
      ports, sleep/background behavior and lifecycle. Generic Linux/emulator
      evidence or remote browser control is insufficient; no device purchase is
      authorized by intake.

## Summary

Support ChromeOS through its maintained Android application and Linux/Crostini
execution environments. Reuse the Android APK and supported Linux daemon rather
than introducing a ChromeOS protocol fork, Chrome extension, or third product
state model.

## Current State

- ChromeOS is not a supported platform or retained runtime-evidence lane.
- Many Chromebooks can run Android applications, Linux/Crostini, or both, but
  architecture, filesystem exchange, port forwarding, sleep, and background
  behavior differ by device and administrator policy.
- RUST-FEAT-056 owns the APK. The [December 10 full Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261210.g808e0c01)
  includes a signed universal APK and Android lifecycle evidence. ChromeOS
  still needs its own physical-device evidence.
- RUST-FEAT-057 adds native musl archives alongside glibc packages. The portable
  musl artifact can seed Crostini qualification without assuming the guest has
  the glibc version required by a hosted GNU build.
- Neither generic Linux nor Android emulator evidence qualifies a Chromebook.
  ChromeOS ARC and Crostini device evidence remains outstanding.
- No physical test devices are currently available. Keep representative x64
  and ARM64 ChromeOS checks pending until real hardware can be selected.

## Intended Shape

- Prefer the Android APK on devices with a supported Android runtime.
- Support the native Linux daemon inside Crostini where Linux development is
  enabled, using the normal authenticated WebUI in the Chrome browser.
- Publish one ChromeOS support matrix that records device architecture, ChromeOS
  channel/version class, Android runtime availability, and Crostini availability.
- Keep profiles independent when both lanes are installed; do not share a live
  SQLite database between Android and Crostini.

## Scope Constraints

- No Chrome extension or ChromeOS-specific protocol implementation.
- Managed devices that prohibit Android sideloading or Crostini are explicitly
  unsupported rather than bypassed.
- ChromeOS host paths and content-provider paths must cross documented storage
  boundaries; neither runtime may assume transparent access to the other.
- Public support requires real-device evidence, not an Android emulator or
  generic Debian container relabeled as ChromeOS.

## Acceptance Criteria

- [ ] The support matrix defines applicable Android and Crostini lanes for
      representative x64 and ARM64 Chromebooks.
- [ ] The signed APK installs through a documented supported path and proves
      foreground lifecycle, WebUI, storage import/export, local transfer,
      restart, and shutdown on ChromeOS Android.
- [ ] The supported Linux package installs in Crostini and proves profile
      persistence, WebUI access through Chrome, local transfer, restart/resume,
      and shutdown.
- [ ] Sleep/wake, network transition, ChromeOS update, application/container
      restart, and low-storage behavior have bounded evidence for each lane.
- [ ] User-visible import/export between ChromeOS files and the selected runtime
      preserves exact payload size and SHA-256.
- [ ] LAN/public exposure, port forwarding, NAT, and unsupported VPN behavior
      are explicit and never silently weakened by the ChromeOS boundary.
- [ ] The Android, Linux, and existing supported-platform gates remain green.

## Validation

- Persisted device harness selecting Android or Crostini by declared capability.
- Representative x64 and ARM64 Chromebook lifecycle and deterministic local-
  transfer smokes.
- Storage exchange, sleep/wake, network change, update, and restart campaigns.
- Exact APK/Linux artifact and device evidence with private identifiers scrubbed.

### Stable 0.1.0 tester intake

Recruit one volunteer with an x86-64 Chromebook and one with an ARM64
Chromebook. Each device needs both a working Linux development environment
(Crostini) and an Android runtime that can install the signed release APK and
update it in place through a supported path. Confirm those capabilities before
booking a test. Use disposable profiles and synthetic files on a controlled
test network. Keep volunteer contact details and device identifiers in the
operator's private record. Obtain outreach approval before sharing the brief.

> Help qualify eMuleBB Rust 0.1.0 on a Chromebook. We need one x86-64 device
> and one ARM64 device. On each device, the volunteer will install and update
> the signed Android app and the matching Linux package in Crostini, then
> check the WebUI, a test download, restart and shutdown. Please share your CPU
> architecture, ChromeOS version and channel, and whether your device permits
> both Linux development and signed Android APK installation. Share those
> details privately with the coordinator.

For each device, the coordinator supplies the selected old and new package
links, their SHA-256 digests, the exact candidate source and harness revisions,
and the expected synthetic payload size and SHA-256. Use the signed universal
APK for Android and the matching Debian package in Crostini. Check the package
hashes before installation and check the Debian package's declared dependencies
against the installed container. Record the actual ChromeOS version and channel,
Crostini distribution, and Android version and ABI.

1. Install the old package through each runtime's supported package route.
   Start Android with **Start** and Crostini with `emulebb-rust --profile
   <writable-profile>`. Use a separate disposable profile for each route.
   Open the WebUI from Chrome and confirm the selected old build.
2. Use the supplied local test transfer. Preserve completed history and pause
   with a partially received payload. Set the supplied settings override and
   leave the designated defaults unset. Stop gracefully and keep the old package
   and an offline profile copy for restore.
3. Replace the package through the same route. Confirm the first start takes
   the migration backup, retains profile identity and the saved override,
   applies the new unset defaults, and preserves the bootstrap TOML where
   present. Attempt a concurrent start and record the ownership check.
4. Resume the partial transfer and compare its completed size and SHA-256 with
   the supplied values. Check ChromeOS file exchange, restart and graceful
   stop. Restore the old package and offline profile copy in the disposable
   environment and verify the old profile opens.
5. Return one report per runtime with the source SHA, package digest, harness
   revision, test session ID, OS version, CPU, device class and outcome. Include
   the old package identity, backup order, partial byte count and final payload
   hash. Send the coordinator a redacted report and keep personal details,
   device identifiers and private paths out of release evidence.

Stable 0.1.0 retains the signed Android APK and both Debian package
architectures in its release inventory. Run available automated checks for
the two package routes. Collect the four Chromebook device results from
community reports after publication, with the source and package identified
for each result.

## Dependencies

RUST-FEAT-056 owns the Android artifact and device lifecycle. The supported
glibc or musl Linux package owns the Crostini daemon. This item owns only the
ChromeOS integration, support matrix, and device evidence.

## Audit Release Placement

This remains parallel follow-up work and does not independently block Beta 3.
Its existing Client, Indexer, or Arr phase ownership remains unchanged;
non-gating Beta 3 placement does not bypass the separate whole-phase gates.

## Audit Reconciliation (2026-11-09)

The complete audit collection was reconciled against current source and
owning issues. The following are retained findings, corrected assumptions,
or required evidence for this owner; inspection does not replace runtime proof.

- `emulebb-rust-prompt_audit_findings_multi-platform.md` section platform-evidence (existing): Windows/Linux are Beta 3 gates. macOS and extended target qualification continue in parallel, with per-target limitations and no stronger support claim than retained runtime evidence.

### Scoped Follow-up Acceptance

- [ ] Required Windows/Linux proof is recorded under the candidate owner.
- [ ] Optional target status distinguishes compile, package and runtime evidence.
