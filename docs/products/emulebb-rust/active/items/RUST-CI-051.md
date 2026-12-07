---
id: RUST-CI-051
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/342
title: Make runtime dependencies explicit and portable packages self-contained
status: OPEN
priority: Major
category: ci
labels: []
milestone: ""
created: 2026-11-16
source: Windows startup report and Phase 2 dependency closure review
---

# RUST-CI-051 - Make runtime dependencies explicit and portable packages self-contained

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/342. Project #3 owns placement.

## Current evidence

The [2026-11-15 Nightly](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261115.g23e685b8)
Windows x64 and ARM64 ZIPs imported `VCRUNTIME140.dll` and carried no
redistributable. That establishes an undeclared prerequisite relevant to
[#312](https://github.com/emulebb/emulebb-rust/issues/312). Phase 2 requests
static CRT for its Windows build. The Windows 10 x86 guest lifecycle receipt
recorded under [distribution #410](RUST-FEAT-157.md) covers the selected PE32
archive. Clean native x64 and ARM64 proof remains open.

## Acceptance

- Inspect PE imports and exercise startup, profile reopen, REST/WebUI and
  graceful shutdown for final x64 and ARM64 ZIPs on clean supported Windows
  hosts without a separately installed Visual C++ redistributable.
- Verify both portable musl archives have no ELF interpreter or shared library
  dependencies. Verify the agreed musl AppImage payload and its mount or
  extraction lifecycle. Keep GNU DEB dependencies derived from the shipped
  binary and prove installation through the package manager.
- Inspect Intel and Apple Silicon Mach-O imports and exercise the relocated DMG
  app on the supported macOS floor. Preserve platform trust, Android Bionic
  linkage and packaged dependency audits, and Ubuntu and Alpine OCI inventories.
- Record package SHA-256, producer inputs, OS and CPU, actual dependencies,
  environment, and lifecycle outcome. Update install guidance with the tested
  requirements, including Linux system CA data. Retain normal license and
  rebuild requirements for statically bundled components.

Use the maintained Builder inspections and Build Tests guest smoke. Coordinate
the package source and platform receipts through [distribution #410](RUST-FEAT-157.md)
and APK scope through [Android #226](RUST-FEAT-056.md). Leave #312 open until an
available corrected package has verified Windows evidence.
