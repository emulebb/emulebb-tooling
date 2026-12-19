---
title: "eD2K and Kad Libraries, Hash Tools, and Utilities"
description: "Explore eD2K and Kad protocol libraries, file hash and link tools, eMule metadata readers, and aMule development utilities."
---

# Protocol Libraries and Utilities

[← Back to the eD2K inventory dashboard](../ED2K-PROJECT-INVENTORY.md) · [Prior snapshot](https://github.com/emulebb/emulebb-tooling/blob/4576da809b4180216103edb5b4a3e9bee09eee72/docs/reference/ed2k-inventory/LIBRARIES-AND-UTILITIES.md)

Reusable eD2K/Kad libraries, hashing and AICH tools, diagnostics, EC utilities, and protocol experiments.

[Ranking methodology](METHODOLOGY.md) explains the evidence behind each label.
Repository statistics and access checks are dated snapshots.

## Protocol Libraries And Utilities

### Ranking summary

| Project | Activity | Adoption | Maturity | Relevance | Latest activity |
|---|---|---|---|---|---|
| ed2k-ruby | 🟢 Active/current | ⚪ Niche | Maintained | Component candidate | 2026-08-03 |
| goed2k | 🟢 Active/current | ⚪ Niche | Active development | Component candidate | 2026-06-02 |
| jaMule | 🟢 Active/current | ⚪ Niche | Maintained | Component candidate | 2026-05-06 |
| eMule Stats | 🟡 Verification needed | ⚪ Niche | Experimental | Component candidate | 2026-12-08 |
| eNodeMeta | 🟡 Verification needed | ⚪ Niche | Active development | Component candidate | 2026-12-01 |
| Ed2kRename | 🟡 Verification needed | ⚪ Niche | Released | Component candidate | 2026-11-05 |
| ed2k-vault | 🟡 Verification needed | ⚪ Niche | Experimental | Component candidate | 2026-10-28 |
| ED2K Link Generator Toolkit | 🟡 Verification needed | ⚪ Niche | Experimental | Component candidate | 2026-10-28 |
| nodemule | 🟡 Verification needed | ⚪ Niche | Experimental | Component candidate | 2026-10-22 |
| eMule Kad extraction (`avwarez/eMule-kad`) | 🟡 Verification needed | ⚪ Niche | Reference-only | Component candidate | 2026-10-19 |
| eMule HTTP Cache | 🟡 Verification needed | ⚪ Niche | Active development | Component candidate | 2026-10-06 |
| aMule EC Profiler | 🟡 Verification needed | ⚪ Niche | Experimental | Component candidate | 2026-07-30 |
| KadGlobe | 🟡 Verification needed | ⚪ Niche | Active development | Component candidate | 2026-05-19 |
| jed2k | 🟡 Verification needed | 🟡 Visible | Stale | Component candidate | 2023-09-03 |
| kadkad | 🟡 Verification needed | ❔ Unknown | Experimental | Component candidate | Unknown |
| rust2k | 🟡 Verification needed | ❔ Unknown | Experimental | Component candidate | Unknown |
| Python-eD2k | 🟣 Archive/reference | ⚪ Niche | Reference-only | Historical reference | 2026-10-02 |
| ed2k Rust crate | ⚫ Stale/historical | ⚪ Niche | Stale | Historical reference | 2023-05-20 |
| ged2k | ⚫ Stale/historical | ⚪ Niche | Stale | Historical reference | 2023-04-13 |
| lib-ed2khash | ⚫ Stale/historical | ⚪ Niche | Reference-only | Historical reference | 2018-11-06 |
| libed2k/qmule | ⚫ Stale/historical | 🟡 Visible | Stale | Historical reference | 2016-06-02 |
| goe2k | 🟣 Archive/reference | ❔ Unknown | Reference-only | Historical reference | Unknown |

### Tier 2 — Active or maintained, niche adoption

#### ed2k-ruby

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Maintained** · **Component candidate** · **Library/tool role**
- Status: 🟢 Maintained
- Language/platform: Ruby
- Link: <https://github.com/edelkas/ed2k-ruby>
- Repo stats (GitHub, 2026-12-19):
  - `edelkas/ed2k-ruby` (public): 0 stars, 0 forks, 0 open issues. `master` head
    `3309d75d` (2026-08-03); no non-prerelease GitHub release; no GitHub-detected
    license; no head check rollup visible.
- Notes: Ruby implementation of eD2K/eDonkey2000 and extended eMule protocol concepts.

#### goed2k

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Active development** · **Component candidate** · **Library/tool role**
- Status: 🟢 Active
- Language/platform: Go
- Link: <https://github.com/monkeyWie/goed2k>
- Repo stats (GitHub, 2026-12-19):
  - `monkeyWie/goed2k` (public): 10 stars, 3 forks, 1 open issue. `main` head
    `f2a71d59` (2026-06-02); no non-prerelease GitHub release; GitHub license signal
    MIT; no head check rollup visible.
- Notes: Go ED2K client/library with `server.met`, server connection, Kad
         bootstrap/source lookup, search, downloads, upload, UPnP, and terminal UI
         support.

#### jaMule

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Maintained** · **Component candidate** · **Library/tool role**
- Status: 🟢 Maintained
- Language/platform: Java
- Link: <https://github.com/vexdev/jamule>
- Repo stats (GitHub, 2026-12-19):
  - `vexdev/jamule` (public): 6 stars, 0 forks, 1 open issue. `main` head `7aa8ff4d`
    (2026-05-06); latest release `v1.0.6` (2026-05-06); GitHub license signal MIT;
    head checks passed.
- Notes: Java aMule External Connections protocol client used by amarr. The
         canonical source is now confirmed; this is controller protocol code,
         not an eD2K/Kad wire library.

### Tier 3 — Experimental or verification required

#### eMule Stats

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active offline metadata utility
- Language/platform: PHP
- Link: [iceburn-pt/emule-stats](https://github.com/iceburn-pt/emule-stats)
- Repo stats (GitHub, 2026-12-19):
  - `iceburn-pt/emule-stats` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `11d6d5c1` (2026-12-08); no non-prerelease GitHub release; GitHub license signal
    GPL-3.0; no head check rollup visible.
- Notes: Reads eMule known.met metadata and presents file statistics with filters. Its
         documented workflow is offline.

#### eNodeMeta

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active, extension library with no recognized license
- Language/platform: Go/gRPC metadata library
- Link: <https://github.com/ModderMule/enodemeta>
- Repo stats (GitHub, 2026-12-19):
  - `ModderMule/enodemeta` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `3a557350` (2026-12-01); no non-prerelease GitHub release; no GitHub-detected
    license; head checks passed.
- Notes: Metadata/link/container model for eMule Qt spanning torrent, Usenet,
         Kademlia, eD2K, magnet, NZB, and Web links. It is an application-
         internal gRPC data contract, not a stock eD2K/Kad wire library.
         Review license and generated-code provenance before any reuse.

#### Ed2kRename

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Component candidate** · **Library/tool role**
- Status: 🟡 Released local utility; file-matching correctness unverified
- Language/platform: Python/PyQt5 Windows desktop
- Link: [z291173301/Ed2kRename](https://github.com/z291173301/Ed2kRename)
- Repo stats (GitHub, 2026-12-19):
  - `z291173301/Ed2kRename` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `b2889e33` (2026-11-05); latest release `v1.0.0` (2026-11-05); no GitHub-detected
    license; head checks passed.
- Notes: Renames local files from eD2K link metadata. The README documents size-based
         matching and an optional eD2K hash check, plus separate lists of matched
         and unmatched links.

#### ed2k-vault

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active, new hashing utility with edge cases still open
- Language/platform: Rust CLI and Slint GUI
- Link: <https://github.com/L-at-nnes/ed2k-vault>
- Repo stats (GitHub, 2026-12-19):
  - `L-at-nnes/ed2k-vault` (public): 5 stars, 0 forks, 0 open issues. `main` head
    `ebb3c57e` (2026-10-28); latest release `v0.3.0` (2026-10-28); GitHub license
    signal MIT; head checks passed.
- Notes: Generates eD2K links, part hashsets, AICH roots, HTML/CSV output, and
         `.emulecollection` files for large directory trees with incremental
         caching and parallel hashing. The author explicitly requests eMule
         fixtures for exact-part-size MD4 behavior and filename percent-
         encoding, so keep it out of compatibility fixtures until those
         boundaries are cross-checked against stock output.

#### ED2K Link Generator Toolkit

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active offline link utility
- Language/platform: Python CLI
- Link: [chocko124/ed2k-link-generator-toolkit](https://github.com/chocko124/ed2k-link-generator-toolkit)
- Repo stats (GitHub, 2026-12-19):
  - `chocko124/ed2k-link-generator-toolkit` (public): 0 stars, 0 forks, 0 open issues.
    `main` head `6d5e735f` (2026-10-28); no non-prerelease GitHub release; GitHub
    license signal MIT; head checks passed.
- Notes: The repository documents computing eD2K identities for files and folders, emitting
         links and JSON, and batch use. It pairs with a browser tool while the
         repository exposes a standalone command-line utility.

#### nodemule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active, new search-only protocol library
- Language/platform: Node.js ESM/TypeScript declarations
- Link: <https://github.com/seancheung/nodemule>
- Repo stats (GitHub, 2026-12-19):
  - `seancheung/nodemule` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `2e845ac7` (2026-10-22); no non-prerelease GitHub release; GitHub license signal
    GPL-2.0; head checks passed.
- Notes: Zero-runtime-dependency search client for eD2K server TCP/UDP and
         Kad2 UDP, with `server.met`/`nodes.dat` loaders, concurrent server
         pools, streamed merged results, filters, tests, and typed exports.
         It explicitly does not download, upload, or share files, and labels
         `0.1.0` experimental despite exercised public searches. Useful as a
         compact search-codec/API reference after independent packet review.

#### eMule Kad extraction (`avwarez/eMule-kad`)

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Reference-only** · **Component candidate** · **Library/tool role**
- Status: 🟡 Previously public source, currently unavailable
- Language/platform: C++/CMake library and CLI
- Link: <https://github.com/avwarez/eMule-kad>
- Last known stats (GitHub, 2026-10-23):
  - `avwarez/eMule-kad`: 0 stars, 0 forks, 0 open issues; default `master`;
    default-branch commit 2026-10-19 `56d2126`; no public release or check
    runs; GPL-2.0.
- Access checked 2026-12-19: GitHub returned HTTP 404. The prior public
  snapshot is retained as provenance.
- Notes: Extracts the Kad implementation from eMule Community 0.72a into a
         standalone CMake-shaped tree with a CLI. The repository has no
         README, CI, or visible compatibility record; treat it as a source-
         organization experiment and GPL reference, not an independently
         maintained Kad library.

#### eMule HTTP Cache

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active, non-stock eMule Qt extension
- Language/platform: Go server with a parallel PHP reference implementation
- Link: <https://github.com/ModderMule/emule-http-cache-go>
- Repo stats (GitHub, 2026-12-19):
  - `ModderMule/emule-http-cache-go` (public): 0 stars, 0 forks, 0 open issues. `main`
    head `5064de5e` (2026-10-06); latest release `v0.1.5` (2026-10-06); no
    GitHub-detected license; no head check rollup visible.
- Notes: Implements encrypted, expiring HTTP chunk storage addressed through
         custom eD2K-link data for eMule Qt. It documents quotas, capability
         URLs, AES-encrypted payloads, conformance tests, and the client's
         cleartext-HTTP constraint. This is a negotiated/application extension
         outside stock eMule behavior; use only as an architecture lead after
         security and licensing review.

#### aMule EC Profiler

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active, early diagnostics utility
- Language/platform: Python standard-library TCP proxy and dashboard
- Link: <https://github.com/got3nks/amule-ec-profiler>
- Repo stats (GitHub, 2026-12-19):
  - `got3nks/amule-ec-profiler` (public): 2 stars, 1 fork, 0 open issues. `main` head
    `7976cd80` (2026-07-30); no non-prerelease GitHub release; GitHub license signal
    GPL-2.0; no head check rollup visible.
- Notes: Verbatim pass-through proxy between EC clients and `amuled` that
         attributes bytes, calls, latency, flags, and tag costs by opcode and
         caller, with JSON/text session reports. Useful for measuring API
         amplification and controller behavior; it observes EC and does not
         implement or modify the eD2K/Kad wire.

#### KadGlobe

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Component candidate** · **Library/tool role**
- Status: 🟡 Active, needs protocol review
- Language/platform: Python/JavaScript
- Link: <https://github.com/floatingbit23/KadGlobe>
- Repo stats (GitHub, 2026-12-19):
  - `floatingbit23/KadGlobe` (public): 3 stars, 0 forks, 0 open issues. `main` head
    `4d1fd94f` (2026-05-19); no non-prerelease GitHub release; no GitHub-detected
    license; no head check rollup visible.
- Notes: Kademlia visualization and telemetry tool that claims live UDP/Kad probes
         and eMule metrics. Track as a diagnostics idea lead until packet behavior,
         data sources, and compatibility are reviewed.

#### jed2k

- Assessment: **🟡 Verification needed** · **🟡 Visible** · **Stale** · **Component candidate** · **Library/tool role**
- Status: 🟡 Maintained/stale
- Language/platform: Java/Android
- Link: <https://github.com/a-pavlov/jed2k>
- Repo stats (GitHub, 2026-12-19):
  - `a-pavlov/jed2k` (public): 180 stars, 44 forks, 39 open issues. `master` head
    `bc10ef8a` (2023-09-03); latest release `3.8` (2023-09-03); GitHub reports an
    unclassified license file; no head check rollup visible.
- Notes: Public Java library for eD2K networks and Android. This resolves the
         previous archive-only source gap; still review licensing and current
         protocol coverage before reuse.

#### kadkad

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Needs verification
- Language/platform: Rust
- Link: Public/local source not confirmed
- Notes: Rust Kad2 library/daemon research lead. No canonical checkout was found
         in `repos`, `workspaces`, or the listed local analysis directories
         during the 2026-09-30 refresh, and the public GitHub search found no
         credible exact-name project.

#### rust2k

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Experimental** · **Component candidate** · **Library/tool role**
- Status: 🟡 Needs verification
- Language/platform: Rust
- Link: Public/local source not confirmed
- Notes: Rust ED2K/Kad research lead. No canonical checkout was found in
         `repos`, `workspaces`, or the listed local analysis directories during
         the 2026-09-30 refresh, and the public GitHub search found no credible
         exact-name project.

### Tier 4 — Stale or historical

#### Python-eD2k

- Assessment: **🟣 Archive/reference** · **⚪ Niche** · **Reference-only** · **Historical reference** · **Library/tool role**
- Status: 🟣 Archived Python integration
- Language/platform: Python asyncio client with Go sidecar
- Link: <https://github.com/XiaoYouChR/Python-eD2k>
- Repo stats (GitHub, 2026-12-19):
  - `XiaoYouChR/Python-eD2k` (archived): 8 stars, 1 fork, 0 open issues. `main` head
    `7e773a4e` (2026-10-02); latest release `v0.2.4` (2026-10-01); GitHub license
    signal MIT; no head check rollup visible.
- Notes: Typed Python integration layer that keeps `goed2k` networking and
         durable state in a Go sidecar and uses NDJSON over stdio. Useful as a
         process-boundary and Python-controller reference, not an independent
         wire-protocol implementation.

#### ed2k Rust crate

- Assessment: **⚫ Stale/historical** · **⚪ Niche** · **Stale** · **Historical reference** · **Library/tool role**
- Status: ⚫ Stale
- Language/platform: Rust
- Link: <https://github.com/Kimundi/ed2k>
- Repo stats (GitHub, 2026-12-19):
  - `Kimundi/ed2k` (public): 2 stars, 0 forks, 0 open issues. `main` head `73fb4633`
    (2023-05-20); no non-prerelease GitHub release; GitHub license signal Apache-2.0;
    no head check rollup visible.
- Notes: ED2K hash implementation, not a full network protocol library. Useful
         for hash-behavior comparison around chunk-boundary variants.

#### ged2k

- Assessment: **⚫ Stale/historical** · **⚪ Niche** · **Stale** · **Historical reference** · **Library/tool role**
- Status: ⚫ Stale
- Language/platform: Go
- Link: <https://github.com/a-pavlov/ged2k>
- Repo stats (GitHub, 2026-12-19):
  - `a-pavlov/ged2k` (public): 4 stars, 0 forks, 0 open issues. `main` head `5a3fdb96`
    (2023-04-13); no non-prerelease GitHub release; GitHub license signal Apache-2.0;
    no head check rollup visible.
- Notes: Small Go port/lineage of `a-pavlov/jed2k`. Do not confuse it with the
         unverified local `goe2k` archive name below.

#### lib-ed2khash

- Assessment: **⚫ Stale/historical** · **⚪ Niche** · **Reference-only** · **Historical reference** · **Library/tool role**
- Status: ⚫ Historical hash utility
- Language/platform: Java/Maven
- Link: [Mordekay/lib-ed2khash](https://gitlab.com/Mordekay/lib-ed2khash)
- Repo stats (GitLab, 2026-12-19): 0 stars; `master` head `f8e0e12b`
  (2018-11-06). The project carries the GPL version 2 license text.
- Notes: Java library for calculating eD2K and AICH content identifiers. The
         public tree includes Java source, Maven metadata, and a CI definition.
         Functional correctness remains unverified.

#### libed2k/qmule

- Assessment: **⚫ Stale/historical** · **🟡 Visible** · **Stale** · **Historical reference** · **Library/tool role**
- Status: ⚫ Stale
- Language/platform: C++
- Link: <https://github.com/qmule/libed2k>
- Repo stats (GitHub, 2026-12-19):
  - `qmule/libed2k` (public): 86 stars, 27 forks, 4 open issues. `master` head
    `5408c650` (2016-06-02); latest release `release-1.0` (2015-03-24); no
    GitHub-detected license; no head check rollup visible.
- Notes: Cross-platform eDonkey protocol library inspired by libtorrent-rasterbar.

#### goe2k

- Assessment: **🟣 Archive/reference** · **❔ Unknown** · **Reference-only** · **Historical reference** · **Library/tool role**
- Status: 🟣 Archive-only
- Language/platform: Go
- Link: Local archive evidence
- Notes: Archived Go ED2K material observed under local research archives. Confirm
         canonical source before linking.
