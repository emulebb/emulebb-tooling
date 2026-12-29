---
title: eD2K and eDonkey2000 project directory
description: Find eMule and aMule clients, eD2K server software, Kad bootstrap tools, protocol libraries, and eDonkey2000 archives in a source-checked project directory.
---

# eD2K Project Inventory

Inventory review: 2026-12-19

Find software and historical sources for the eDonkey2000 (eD2K) network and
the Kad overlay used by eMule and aMule. Start with [clients](ed2k-inventory/CLIENTS.md)
for native applications and front ends, [servers and bootstrap tools](ed2k-inventory/SERVERS-AND-BOOTSTRAP.md)
for network infrastructure, or [controllers and indexers](ed2k-inventory/CONTROLLERS-AND-INDEXERS.md)
for automation and WebUIs.

Each entry identifies the project's role, maintenance evidence, and available
source or release links. Historical projects remain useful for protocol and
source research. Review their present status before choosing a dependency.
For interoperability tests, the workspace selects the
[official aMule and eD2K server sources](WORKSPACE-OPERATIONS-POLICY.md#managed-repositories)
at run time. The dates and releases below describe the inventory review.

The [eMule Today ecosystem directory](https://emule-today.pages.dev/ecosystem/)
is maintained in parallel using the same evidence and classification rules.
It presents the ecosystem for readers choosing what to run. This inventory
also records detailed upstream evidence and historical sources.

## Dashboard

The inventory contains **159 detailed entries** across nine categories.
The December review retained all 130 previous entries and added 29.
Unavailable and historical sources retain their evidence dates. Each category
links to a ranked section and the [methodology](ed2k-inventory/METHODOLOGY.md)
defines the status, adoption, and participation markers.

| Category | Entries | Status | Adoption |
|---|---:|---|---|
| [Servers](ed2k-inventory/SERVERS-AND-BOOTSTRAP.md#ed2k-server-software) | 11 | 🟢4 🟡1 🟣2 ⚫4 | 🟢0 🟡1 ⚪8 ❔2 |
| [Bootstrap](ed2k-inventory/SERVERS-AND-BOOTSTRAP.md#server-lists-and-bootstrap-infrastructure) | 8 | 🟢4 🟡1 🟣0 ⚫3 | 🟢2 🟡2 ⚪2 ❔2 |
| [References](ed2k-inventory/PROTOCOLS-AND-ADJACENT.md#protocol-references) | 4 | 🟢1 🟡0 🟣0 ⚫3 | 🟢0 🟡0 ⚪0 ❔4 |
| [Clients](ed2k-inventory/CLIENTS.md#modern-clients-forks-and-front-ends) | 44 | 🟢16 🟡19 🟣2 ⚫7 | 🟢6 🟡7 ⚪25 ❔6 |
| [Automation](ed2k-inventory/CONTROLLERS-AND-INDEXERS.md#controllers-indexers-and-automation) | 36 | 🟢15 🟡21 🟣0 ⚫0 | 🟢0 🟡6 ⚪28 ❔2 |
| [Libraries](ed2k-inventory/LIBRARIES-AND-UTILITIES.md#protocol-libraries-and-utilities) | 22 | 🟢3 🟡13 🟣2 ⚫4 | 🟢0 🟡2 ⚪17 ❔3 |
| [Adjacent P2P](ed2k-inventory/PROTOCOLS-AND-ADJACENT.md#adjacent-agent-built-p2p-watchlist) | 4 | 🟢0 🟡3 🟣0 ⚫1 | 🟢0 🟡0 ⚪4 ❔0 |
| [Historical Mods](ed2k-inventory/HISTORICAL-AND-ARCHIVES.md#historical-emule-mods-and-source-archives) | 23 | 🟢0 🟡2 🟣21 ⚫0 | 🟢0 🟡0 ⚪3 ❔20 |
| [Archives](ed2k-inventory/HISTORICAL-AND-ARCHIVES.md#public-archive-collections) | 7 | 🟢2 🟡1 🟣4 ⚫0 | 🟢0 🟡3 ⚪2 ❔2 |

## Selected Current Projects { #competitive-snapshot }

GitHub stars and releases were checked on 2026-12-19. The eMuleBB Rust
release was updated on 2026-12-23. Stars measure repository
visibility across all supported protocols. The detailed assessments track
maintenance, maturity, and participation separately.

| Project | GitHub stars | Published version | eD2K / Kad role |
|---|---:|---|---|
| [Gopeed][gopeed] | 30,187 | [v2.0.0][gopeed-release] | Multi-protocol downloader with native eD2K support. Contribution unverified. |
| [FluxDown][fluxdown] | 6,718 | [v0.6.14][fluxdown-release] | 🔴 [Download-only on eD2K][fluxdown-ed2k]. |
| [eMule Community][emule-community] | 1,307 | [0.72a][emule-community-release] | Windows continuation of the original eMule client, including ARM64. |
| [aMule][amule] | 498 | [3.2.0][amule-release] | Long-running cross-platform eD2K and Kad client. |
| [eMule Qt][emule-qt] | 120 | [v0.8.23][emule-qt-release] | Qt port with a tagged eD2K upload queue and desktop packages. |
| [Rucio][rucio] | 63 | [0.50.0][rucio-release] | Distinct peer-to-peer client with a partial eMule bridge. |
| [Ember P2P][ember] | 51 | [v1.8.6][ember-release] | Client with protocol extensions. |
| [njMule][njmule] | 44 | [v0.9.0][njmule-release] | Rust eD2K and Kad engine with desktop, Web, and headless modes. |
| [Rust eD2K server][rust-server] | 37 | [v0.9.91][rust-server-release] | eDonkey2000 indexing server. |
| [eMuleBB Rust][emulebb-rust] | 16 | [0.1.1 Stable][emulebb-rust-release] | Headless eD2K and Kad client with an embedded WebUI and REST API. |
| [MyMule][mymule] | 16 | [v1.3.17][mymule-release] | Go client with a WebUI and automation integrations. |
| [OctoMX][octomx] | 14 | [v6.12.0][octomx-release] | C++/Qt multi-network client with eD2K/Kad and a shared-file upload path. |
| [eMuleRust][emulerust] | 6 | [v0.2.0-RC3][emulerust-release] | Independent Rust release candidate targeting eMule compatibility. |
| [QtMule][qtmule] | — | Unreleased | Separate GitLab C++/Qt project with eD2K paths and Kad scaffolding. |

[gopeed]: https://github.com/GopeedLab/gopeed
[gopeed-release]: https://github.com/GopeedLab/gopeed/releases/tag/v2.0.0
[fluxdown]: https://github.com/zerx-lab/FluxDown
[fluxdown-release]: https://github.com/zerx-lab/FluxDown/releases/tag/v0.6.14
[fluxdown-ed2k]: https://github.com/zerx-lab/FluxDown/blob/v0.6.14/website-v2/src/content/docs/en/protocols/ed2k.md
[emule-community]: https://github.com/irwir/eMule
[emule-community-release]: https://github.com/irwir/eMule/releases/tag/eMule_v0.72a-community
[amule]: https://github.com/amule-org/amule
[amule-release]: https://github.com/amule-org/amule/releases/tag/3.2.0
[emule-qt]: https://github.com/ModderMule/emule-qt
[emule-qt-release]: https://github.com/ModderMule/emule-qt/releases/tag/v0.8.23
[rucio]: https://github.com/ogarcia/rucio
[rucio-release]: https://github.com/ogarcia/rucio/releases/tag/0.50.0
[ember]: https://github.com/untaimed18/Ember-P2P
[ember-release]: https://github.com/untaimed18/Ember-P2P/releases/tag/v1.8.6
[njmule]: https://github.com/njMule/njMule
[njmule-release]: https://github.com/njMule/njMule/releases/tag/v0.9.0
[rust-server]: https://github.com/andrey23127/ed2k-server
[rust-server-release]: https://github.com/andrey23127/ed2k-server/releases/tag/v0.9.91
[emulebb-rust]: https://github.com/emulebb/emulebb-rust
[emulebb-rust-release]: https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.1
[mymule]: https://github.com/i234dev/MyMule
[mymule-release]: https://github.com/i234dev/MyMule/releases/tag/v1.3.17
[octomx]: https://github.com/robtacconelli/OctoMX
[octomx-release]: https://github.com/robtacconelli/OctoMX/releases/tag/v6.12.0
[emulerust]: https://github.com/laurentgeynet-ux/eMule-Rust
[emulerust-release]: https://github.com/laurentgeynet-ux/eMule-Rust/releases/tag/v0.2.0-RC3
[qtmule]: https://gitlab.com/qtmule/QtMule

### eMuleBB Rust status { #how-good-are-we }

eMuleBB Rust is a headless eD2K and Kad client. Its first numbered Stable
release appeared on 2026-12-17. [Stable 0.1.1][emulebb-rust-release] adds
OpenBSD ARM64 and a responsive WebUI with shared phone and desktop URLs.
See the [Rust release scope](../products/emulebb-rust/RELEASE-SCOPE.md)
and the [client entries](ed2k-inventory/CLIENTS.md) for platform support,
participation warnings and the evidence behind the classifications.

## Category Index

## ED2K Server Software

Server implementations from experimental code to historical source. **11 entries**; status mix 🟢 4 · 🟡 1 · 🟣 2 · ⚫ 4. [Open the ranked details →](ed2k-inventory/SERVERS-AND-BOOTSTRAP.md#ed2k-server-software)

## Server Lists And Bootstrap Infrastructure

Server-list services, harvesters, nodes.dat, and bootstrap guidance. **8 entries**; status mix 🟢 4 · 🟡 1 · 🟣 0 · ⚫ 3. [Open the ranked details →](ed2k-inventory/SERVERS-AND-BOOTSTRAP.md#server-lists-and-bootstrap-infrastructure)

## Protocol References

Historical protocol documentation and implementation references. **4 entries**; status mix 🟢 1 · 🟡 0 · 🟣 0 · ⚫ 3. [Open the ranked details →](ed2k-inventory/PROTOCOLS-AND-ADJACENT.md#protocol-references)

## Modern Clients, Forks, And Front Ends

Current clients, rewrites, forks, wrappers, and front ends. **44 entries**; status mix 🟢 16 · 🟡 19 · 🟣 2 · ⚫ 7. [Open the ranked details →](ed2k-inventory/CLIENTS.md#modern-clients-forks-and-front-ends)

## Controllers, Indexers, And Automation

Automation, Arr adapters, WebUIs, remotes, containers, and indexers. **36 entries**; status mix 🟢 15 · 🟡 21 · 🟣 0 · ⚫ 0. [Open the ranked details →](ed2k-inventory/CONTROLLERS-AND-INDEXERS.md#controllers-indexers-and-automation)

## Protocol Libraries And Utilities

Reusable protocol libraries, diagnostics, hashing tools, and experiments. **22 entries**; status mix 🟢 3 · 🟡 13 · 🟣 2 · ⚫ 4. [Open the ranked details →](ed2k-inventory/LIBRARIES-AND-UTILITIES.md#protocol-libraries-and-utilities)

## Adjacent Agent-Built P2P Watchlist

Clean-slate and adjacent P2P work outside confirmed stock behavior. **4 entries**; status mix 🟢 0 · 🟡 3 · 🟣 0 · ⚫ 1. [Open the ranked details →](ed2k-inventory/PROTOCOLS-AND-ADJACENT.md#adjacent-agent-built-p2p-watchlist)

## Historical eMule Mods And Source Archives

Mod families, source mirrors, and incomplete historical evidence. **23 entries**; status mix 🟢 0 · 🟡 2 · 🟣 21 · ⚫ 0. [Open the ranked details →](ed2k-inventory/HISTORICAL-AND-ARCHIVES.md#historical-emule-mods-and-source-archives)

## Public Archive Collections

Public and local preservation collections. **7 entries**; status mix 🟢 2 · 🟡 1 · 🟣 4 · ⚫ 0. [Open the ranked details →](ed2k-inventory/HISTORICAL-AND-ARCHIVES.md#public-archive-collections)

## Research And Maintenance

- [Ranking, status, adoption, warning, and refresh methodology](ed2k-inventory/METHODOLOGY.md)
- [eMule Today ecosystem directory](https://emule-today.pages.dev/ecosystem/)
- [Negotiated fast server publishing snapshot](ed2k-inventory/PROTOCOLS-AND-ADJACENT.md#negotiated-fast-server-publishing-snapshot)
- [Historical preservation ranking](ed2k-inventory/HISTORICAL-AND-ARCHIVES.md)
- [September and October 2026 verification and discovery notes](https://github.com/emulebb/emulebb-tooling/blob/4576da809b4180216103edb5b4a3e9bee09eee72/docs/reference/ED2K-PROJECT-INVENTORY.md)
