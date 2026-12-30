---
description: Search eD2K and Kad, manage downloads and share a large library from a small, always-on host. Explore the WebUI, API, network controls and measured workloads.
---

# eMuleBB Rust

**The universal eMule daemon.** Run eD2K and Kad on a machine you can
leave on. Search from your phone, manage a queue from your desktop and
keep sharing while both browsers are closed. A single Rust process runs
the client and serves the WebUI and authenticated REST API.

<div class="docs-intro docs-actions" markdown="1">

[Download Stable](https://emulebb.org/downloads/){ .md-button .md-button--primary }
[Quick start](reference/GUIDE-GETTING-STARTED.md){ .md-button }
[Docker](https://github.com/emulebb/emulebb-rust/blob/main/packaging/docker/SETUP.md){ .md-button }

</div>

## Use eMuleBB Rust

| I want to… | Start here |
|---|---|
| Choose a build for a desktop, server, NAS, router or phone | [Platforms and installation](reference/GUIDE-DOWNLOADS-PLATFORMS.md) |
| Search, add links or recover a download | [Get started with the WebUI](reference/GUIDE-GETTING-STARTED.md) |
| Understand LowID, check port mapping or run behind a VPN | [Networking and security](reference/GUIDE-NETWORKING.md) |
| Move an installation or reopen a profile | [Storage and recovery](reference/GUIDE-RECOVERY.md) |
| Estimate the resources for a large library | [Scalability and measured workloads](reference/GUIDE-SCALABILITY.md) |

[![A desktop search with source counts and an existing download](../../assets/emulebb-rust/webui-desktop-search.png)](../../assets/emulebb-rust/webui-desktop-search.png)

*Example search in the 0.1.2 WebUI. Source counts are peer reports.*

## Built to run unattended

**Keep useful work moving.** Network and storage tasks run on independent
schedules. Events and deadlines trigger work. Queues and concurrency limits
control pressure on busy systems. For example, a file waiting for a source
can yield to another download. The daemon can negotiate another file with
an eligible peer on an existing connection.

**Resume progress.** SQLite transactions preserve related changes together.
The daemon checks saved state against available files after restart. If the
destination fills up after verification, fix the storage problem and check
the job for an automatic or manual retry.

**Keep a library available.** Incremental scans reuse verified metadata
where possible. Indexed IPv4 filtering, shared in-memory data and paginated
API responses reduce repeated work as the library grows. Kad publication
shares packet capacity with interactive traffic and slows down under pressure.

A [Linux x64 development run](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7828461865)
combined **100,000 shared files and 100,000 retained download jobs** on
one CPU with 1 GiB RAM and no swap. One transfer progressed during hashing.
The job count includes completed and stopped entries. See the
[workload breakdown](reference/GUIDE-SCALABILITY.md) for lower tiers,
restarts and limitations.

## Develop With eMuleBB Rust

Use the [REST guide](api/GUIDE-API-CONSUMERS.md) and
[OpenAPI contract](api/REST-API-OPENAPI.yaml) for your build.
[Architecture](design/architecture.md) describes the runtime and SQLite
ownership. [Contributing](reference/GUIDE-CONTRIBUTING.md) covers
workspace setup and validation.

[GitHub Actions](https://github.com/emulebb/emulebb-rust/actions)
runs tests, checks protocol behavior and qualifies individual packages.
Use [GitHub Releases](https://github.com/emulebb/emulebb-rust/releases)
to check hashes, software bills of materials and available test reports.
Choose numbered Stable releases for regular use. Nightly builds are for
testing.

## Roadmap

1. **Client · current.** The headless IPv4 eD2K/Kad client, embedded WebUI, and
   authenticated `/api/v1` endpoints ship in Stable. The current focus is
   reliable unattended transfers and sharing, correct restart recovery, and
   responsive operation with large libraries on constrained hardware. The
   database, settings, and REST/OpenAPI contracts are part of this foundation.
2. **Indexer · after the Client gate.** Add an autonomous, persistent eD2K/Kad
   observation index. The client already maintains the local index required by
   the Kad protocol.
3. **Arr · after the Indexer gate.** Add search and download integration endpoints for
   external media managers.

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
- [OpenAPI contract](api/REST-API-OPENAPI.yaml)
- [Architecture](design/architecture.md)
- [Import existing hashes](reference/GUIDE-PROFILE-IMPORT.md)
- [Future service roles](design/integrated-suite.md)
- [Agent policy](reference/AGENT-POLICY.md)
- [API and UI](reference/API-UI-POLICY.md),
  [persistence](reference/PERSISTENCE-POLICY.md),
  [protocol](reference/PROTOCOL-POLICY.md),
  [product documentation](reference/PRODUCT-DOCS-POLICY.md), and
  [code quality and test placement](reference/CODE-QUALITY.md)

Repo-local docs under `repos/emulebb-rust/docs` are pointers only.
