# eMuleBB Rust

**The universal eMule daemon.** eMuleBB Rust runs as a headless daemon and
acts as a client on the eD2K and Kad networks. Use the embedded WebUI or
authenticated REST API to find, download, and share files. Leave the daemon
running on an Android phone, a PC, a NAS, or Linux on IBM Z and manage it
from a browser on another device.

**Active beta, led by CI-gated nightly builds.** Beta 3 is the next development
target, without a release date. Its publication hold remains in force.

## Use eMuleBB Rust

- Choose a native package for Windows, Linux, or macOS, a Linux container,
  the signed Android APK, or a native Android shell archive.
  [Downloads and platforms](reference/GUIDE-DOWNLOADS-PLATFORMS.md)
- Launch the daemon, open the WebUI, and set up networking and sharing.
  [Getting started](reference/GUIDE-GETTING-STARTED.md)

## Built to run unattended

Linux stress tests verified a 50,000-file shared library at 512 MiB and a
100,000-file library at 1 GiB. Both ran with one CPU, no swap, and 100,000
retained download jobs. They verified a transfer, Kad activity, and restart
recovery. These are workload results, rather than minimum hardware specs.
[Mixed-load qualification](https://github.com/emulebb/emulebb-rust/issues/351)

[GitHub Actions](https://github.com/emulebb/emulebb-rust/actions) builds and
qualifies release packages. Release assets include checksums, software bills of
materials (SBOMs), and package reports where available. Dependabot proposes
dependency updates and CodeQL scans the source.

## Develop With eMuleBB Rust

- [API consumers](api/GUIDE-API-CONSUMERS.md): make an authenticated request and
  follow the canonical OpenAPI contract.
- [Contributors](reference/GUIDE-CONTRIBUTING.md): find the owning repository,
  set up managed workspace branches and run supported checks.

Choose the latest numbered Stable release when available. For public testing,
choose a dated Nightly prerelease. [Downloads](https://github.com/emulebb/emulebb-rust/releases/latest) · [All releases](https://github.com/emulebb/emulebb-rust/releases)

## Roadmap

1. **Client · current.** The headless IPv4 eD2K/Kad client, embedded WebUI, and
   authenticated `/api/v1` are available in Nightlies. The current focus is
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
Follow [mixed load](active/items/RUST-CI-052.md) and
[Kad checkpoint cadence and lifecycle](active/items/RUST-CI-055.md)
for open proof, and use the
[SQLite contention result](https://github.com/emulebb/emulebb-rust/issues/352)
within its recorded scope.

[Release Scope](RELEASE-SCOPE.md) owns the gates and Beta 3 hold.
[Project #3](https://github.com/orgs/emulebb/projects/3) tracks current work.

## Product And Engineering References

This is the canonical home for Rust product documentation. The shipped WebUI,
product docs, and release notes are English-only. The organization website
also provides localized homepages and FAQs.

- Active backlog: [`active/INDEX.md`](active/INDEX.md)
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
