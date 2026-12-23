---
description: Run the eMuleBB Rust daemon for unattended downloads and long-running sharing of large eD2K and Kad libraries. See platforms and workload evidence.
---

# eMuleBB Rust

**The universal eMule daemon.** eMuleBB Rust runs as a headless daemon and
acts as a client on the eD2K and Kad networks. Use the embedded WebUI or
authenticated REST API to find files and manage transfers. Keep downloads and
large shared libraries available while you are away. The daemon can run on a
supported PC, Android device, NAS, or server, and you can manage it from a
browser on another device.

Choose the latest numbered Stable release for regular use. Dated Nightly
prereleases are available for testing.

## Use eMuleBB Rust

- Choose a native package for Windows, Linux, or macOS, a Linux container,
  the signed Android APK, or a native Android shell archive.
  [Downloads and platforms](reference/GUIDE-DOWNLOADS-PLATFORMS.md)
- Launch the daemon, set up networking and sharing, and manage transfers from
  a desktop or phone.
  [Getting started](reference/GUIDE-GETTING-STARTED.md)

## Built to run unattended

Linux development builds ran for 30 minutes with one CPU, 256 MiB of RAM,
no swap, 1,000 shared files and 1,000 retained jobs. Both
[x64](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7824488628)
and [ARM64](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7829908337)
resumed a verified partial download after restart. When the destination ran
out of inodes, the same job completed after space was freed.

[Larger Linux tests](https://github.com/emulebb/emulebb-rust/issues/351)
verified 50,000 shared files at 512 MiB and 100,000 at 1 GiB. Both used one
CPU, no swap and 100,000 retained jobs. These results describe the tested
workloads. Memory use depends on the size and activity of your library.

[GitHub Actions](https://github.com/emulebb/emulebb-rust/actions) builds and
qualifies release packages. Release assets include checksums, software bills of
materials (SBOMs), and package reports where available. Dependabot proposes
dependency updates and CodeQL scans the source.

## Develop With eMuleBB Rust

- [API consumers](api/GUIDE-API-CONSUMERS.md): make an authenticated request and
  follow the canonical OpenAPI contract.
- [Contributors](reference/GUIDE-CONTRIBUTING.md): find the owning repository,
  set up managed workspace branches and run supported checks.

[GitHub Releases](https://github.com/emulebb/emulebb-rust/releases)

## Roadmap

1. **Client · current.** The headless IPv4 eD2K/Kad client, embedded WebUI, and
   authenticated `/api/v1` ship in Stable. The current focus is
   reliable unattended transfers and sharing, correct restart recovery, and
   responsive operation with large libraries on constrained hardware. The
   database, settings, and REST/OpenAPI contracts are part of this foundation.
2. **Indexer · after the Client gate.** Add an autonomous, persistent eD2K/Kad
   observation index. The client already maintains the local index required by
   the Kad protocol.
3. **Arr · after the Indexer gate.** Add Torznab and the qBittorrent API subset
   required by Arr integrations.

The [Client qualification targets](design/PUBLIC-FOUNDATION.md#required-proof)
pair 50,000 library contents with 512 MiB and 100,000 with 1 GiB. Both tiers
use 100,000 retained download jobs, one CPU, and no swap. These are container
qualification targets. Physical-device results have their own evidence.
Follow [mixed load](https://github.com/emulebb/emulebb-rust/issues/351) and
[Kad checkpoint cadence and lifecycle](https://github.com/emulebb/emulebb-rust/issues/354)
for open proof, and use the
[SQLite contention result](https://github.com/emulebb/emulebb-rust/issues/352)
within its recorded scope.

[Release Scope](RELEASE-SCOPE.md) defines the current release boundary and
the gates for later phases.
[Project #3](https://github.com/orgs/emulebb/projects/3) tracks current work.

## Product And Engineering References

This is the canonical home for Rust product documentation. The shipped WebUI,
product docs, and release notes are English-only. The organization website
also provides localized homepages and FAQs.

- [Rust issues](https://github.com/emulebb/emulebb-rust/issues)
- Forward OpenAPI contract:
  [`api/REST-API-OPENAPI.yaml`](api/REST-API-OPENAPI.yaml)
- Architecture: [`design/architecture.md`](design/architecture.md)
- Stock/MFC hash import: [operator guide](reference/GUIDE-PROFILE-IMPORT.md)
- Forward integrated-suite design:
  [`design/integrated-suite.md`](design/integrated-suite.md)
- Agent policy: [`reference/AGENT-POLICY.md`](reference/AGENT-POLICY.md)
- Task-routed policies:
  [`API and UI`](reference/API-UI-POLICY.md),
  [`persistence`](reference/PERSISTENCE-POLICY.md),
  [`protocol`](reference/PROTOCOL-POLICY.md),
  [`product documentation`](reference/PRODUCT-DOCS-POLICY.md), and
  [`code quality and test placement`](reference/CODE-QUALITY.md)

Repo-local docs under `repos/emulebb-rust/docs` are pointers only.
