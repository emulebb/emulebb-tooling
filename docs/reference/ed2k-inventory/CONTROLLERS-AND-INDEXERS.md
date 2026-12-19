---
title: "eMule and aMule Web UIs, Remote Apps, and eD2K Indexers"
description: "Find eMule and aMule Web UIs, Android and Apple remote apps, Docker packages, and Torznab or Sonarr and Radarr integrations for eD2K."
---

# Controllers, Indexers, and Automation

[← Back to the eD2K inventory dashboard](../ED2K-PROJECT-INVENTORY.md) · [Prior snapshot](https://github.com/emulebb/emulebb-tooling/blob/4576da809b4180216103edb5b4a3e9bee09eee72/docs/reference/ed2k-inventory/CONTROLLERS-AND-INDEXERS.md)

Automation layers, Arr adapters, native remote applications, WebUIs, containers, and indexers around eMule and aMule.

[Ranking methodology](METHODOLOGY.md) explains the evidence behind each label.
Repository statistics and access checks are dated snapshots.

## Controllers, Indexers, And Automation

### Ranking summary

| Project | Activity | Adoption | Maturity | Relevance | Latest activity |
|---|---|---|---|---|---|
| TransMule | 🟢 Active/current | 🟡 Visible | Active development | Ecosystem dependency | 2026-12-15 |
| aMuTorrent | 🟢 Active/current | 🟡 Visible | Released | Ecosystem dependency | 2026-12-12 |
| Mularr | 🟢 Active/current | 🟡 Visible | Active development | Ecosystem dependency | 2026-12-10 |
| aMulerr (formerly eMulerr) | 🟢 Active/current | 🟡 Visible | Active development | Ecosystem dependency | 2026-12-04 |
| docker-amule | 🟢 Active/current | 🟡 Visible | Maintained | Ecosystem dependency | 2026-12-03 |
| amarr | 🟢 Active/current | 🟡 Visible | Active development | Ecosystem dependency | 2026-05-06 |
| aMule Remote | 🟢 Active/current | ⚪ Niche | Released | Ecosystem dependency | 2026-12-19 |
| aMule Nuxt | 🟢 Active/current | ⚪ Niche | Active development | Ecosystem dependency | 2026-12-18 |
| eMule Qt Responsive WebUI | 🟢 Active/current | ❔ Unknown | Released | Ecosystem dependency | 2026-12-17 |
| aMule React UI | 🟢 Active/current | ⚪ Niche | Released | Ecosystem dependency | 2026-11-23 |
| hispamula-indexer | 🟢 Active/current | ⚪ Niche | Experimental | Ecosystem dependency | 2026-11-22 |
| GM_EmuleLinker | 🟢 Active/current | ⚪ Niche | Released | Ecosystem dependency | 2026-11-16 |
| aMule eD2k Link Fixer | 🟢 Active/current | ⚪ Niche | Maintained | Ecosystem dependency | 2026-11-11 |
| aMule M26 | 🟢 Active/current | ⚪ Niche | Active development | Ecosystem dependency | 2026-07-03 |
| goed2kd | 🟢 Active/current | ⚪ Niche | Maintained | Ecosystem dependency | 2026-04-09 |
| Rayload | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-12-19 |
| fn-emule | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-12-19 |
| ed2k-ios | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-12-18 |
| aMule Weekly Builds | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-12-17 |
| aMularr (`manuel-alcocer/amularr`) | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-12-16 |
| p2pwatch | 🟡 Verification needed | ⚪ Niche | Active development | Ecosystem dependency | 2026-12-15 |
| aMule Remote for Android | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-12-14 |
| eMule-Qt Remote | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-12-14 |
| eDonkeyEgg | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-12-11 |
| emule-agent | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-12-10 |
| HolyArrs njMule plugin | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-12-09 |
| MLDonkey Next | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-12-08 |
| aMule for Home Assistant | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-11-22 |
| Home Assistant eMule Add-on | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-11-22 |
| aMulio | 🟡 Verification needed | ⚪ Niche | Active development | Ecosystem dependency | 2026-11-18 |
| Motrix ED2K | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem dependency | 2026-11-17 |
| Mularr Home Assistant integration | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-10-31 |
| ed2k-indexer | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-10-26 |
| TauriMule | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-10-05 |
| aMule Modern | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem dependency | 2026-10-02 |
| aMule web controllers | 🟡 Verification needed | ❔ Unknown | Experimental | Ecosystem dependency | Unknown |

<a id="tier-4-stale-or-historical"></a>

### Tier 1 — Active with visible adoption

#### TransMule

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active
- Language/platform: Vue/Node.js/Docker
- Link: <https://github.com/Jo3l/transmule>
- Repo stats (GitHub, 2026-12-19):
  - `Jo3l/transmule` (public): 58 stars, 1 fork, 0 open issues. `main` head `3f9a7685`
    (2026-12-15); no non-prerelease GitHub release; GitHub reports an unclassified
    license file; head checks passed.
- Notes: Self-hosted download manager that unifies aMule ED2K/Kademlia,
         Transmission, and pyLoad. Useful as a modern aMule-control UI and
         file-management reference; verify ED2K search/indexer behavior before
         using it as a Servarr bridge reference.

#### aMuTorrent

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active upstream; archived eMuleBB release companion
- Language/platform: Node.js/React/Docker
- Link: [current upstream](https://github.com/got3nks/amutorrent) and
  [archived eMuleBB fork](https://github.com/emulebb/amutorrent)
- Repo stats (GitHub, 2026-12-19):
  - `got3nks/amutorrent` (public): 308 stars, 15 forks, 25 open issues. `main` head
    `53fd4b63` (2026-12-12); latest release `v3.11.0` (2026-12-11); GitHub license
    signal MIT; no head check rollup visible.
  - `emulebb/amutorrent` (archived): 2 stars, 0 forks, 0 open issues. `main` head
    `1b4c5cf5` (2026-10-11); latest release `amutorrent-v3.8.8-emulebb-v0.7.3`
    (2026-07-05); GitHub license signal MIT; head checks passed.
- Notes: Unified download manager for aMule and BitTorrent clients. It exposes eD2K workflows
         through Torznab and qBittorrent-compatible interfaces for Sonarr and
         Radarr. The original upstream name `got3nks/amule-web-controller` redirects
         to `got3nks/amutorrent`. The eMuleBB fork remains the frozen browser
         companion for eMuleBB 0.7.3.

#### Mularr

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active
- Language/platform: Web/Docker
- Link: <https://github.com/joecarl/mularr>
- Repo stats (GitHub, 2026-12-19):
  - `joecarl/mularr` (public): 195 stars, 10 forks, 4 open issues. `main` head
    `f4231d8b` (2026-12-10); latest release `v1.1.0` (2026-12-10); GitHub license
    signal MIT; head checks passed.
- Notes: New aMule-focused web UI and automation project with *Arr, Gluetun,
         Telegram, qBittorrent-compatible, and Torznab-compatible surfaces.
         Treat as a fresh controller lead until source and runtime behavior are
         reviewed.

#### aMulerr (formerly eMulerr)

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active
- Language/platform: JavaScript/Docker
- Link: <https://github.com/isc30/aMulerr>
- Repo stats (GitHub, 2026-12-19):
  - `isc30/aMulerr` (public): 95 stars, 7 forks, 5 open issues. `main` head `f1d90c47`
    (2026-12-04); latest release `2026-12-04_f1d90c4` (2026-12-04); no GitHub-detected
    license; head checks passed.
- Notes: Radarr/Sonarr bridge for eD2K/Kad. Emulates a qBittorrent API and
         exposes a Torznab surface. GitHub redirects the old `eMulerr` slug to
         `aMulerr`, and the current README explicitly calls aMulerr its
         successor; use the new name and URL in maintained references.

#### docker-amule

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Maintained** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Maintained
- Language/platform: Docker
- Link: <https://github.com/ngosang/docker-amule>
- Repo stats (GitHub, 2026-12-19):
  - `ngosang/docker-amule` (public): 294 stars, 20 forks, 2 open issues. `master` head
    `37d69f3a` (2026-12-03); latest release `3.2.0-1` (2026-10-28); GitHub license
    signal MIT; head checks passed.
- Notes: Containerized aMule deployment; useful for repeatable controller and headless
         scenarios.

#### amarr

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active
- Language/platform: Kotlin/JVM
- Link: <https://github.com/vexdev/amarr>
- Repo stats (GitHub, 2026-12-19):
  - `vexdev/amarr` (public): 62 stars, 6 forks, 20 open issues. `main` head `0876bfd0`
    (2026-05-06); latest release `v1.6.2` (2026-05-06); GitHub license signal MIT;
    head checks passed.
- Notes: aMule connector for Sonarr/Radarr that emulates a torrent client and can
         integrate Torznab-style indexers. No local checkout was present in the
         canonical workspace during the 2026-05-29 refresh.

### Tier 2 — Active or maintained, niche adoption

#### aMule Remote

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active, released native remote controller
- Language/platform: Swift for macOS, iOS/iPadOS, visionOS, tvOS, and watchOS
- Link: <https://github.com/sidimam/AmuleRemote>
- Repo stats (GitHub, 2026-12-19):
  - `sidimam/AmuleRemote` (public): 0 stars, 0 forks, 1 open issue. `main` head
    `2dfc3a74` (2026-12-19); latest release `v1.5.5-build33` (2026-12-18); GitHub
    license signal MIT; head checks passed.
- Notes: Native Apple-platform controller that speaks aMule's External
         Connections protocol and is distributed through the App Store, DMG,
         and Homebrew. It materially broadens remote-device UX but delegates
         all eD2K/Kad behavior to `amuled`; use as EC and product reference
         only.

#### aMule Nuxt

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active, needs security/runtime review
- Language/platform: TypeScript/Nuxt/Docker
- Link: <https://github.com/JuanmanDev/amule-nuxt>
- Repo stats (GitHub, 2026-12-19):
  - `JuanmanDev/amule-nuxt` (public): 4 stars, 0 forks, 0 open issues. `master` head
    `f2c7ae13` (2026-12-18); latest release `v1.20.0` (2026-10-04); GitHub license
    signal MIT; head checks failed.
- Notes: Modern aMule WebUI that implements the EC protocol directly in
         TypeScript and adds HTTP/JSON, WebSocket updates, scheduled search,
         a browser demo, and an MCP control surface. The README warns that the
         MCP endpoint is unauthenticated; keep it on a trusted network or
         behind authentication. Useful EC/API/UI reference after code and live
         behavior review.

#### eMule Qt Responsive WebUI

- Assessment: **🟢 Active/current** · **❔ Unknown** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active, released community Web UI for eMule Qt
- Language/platform: Vue 3, TypeScript, and Vite
- Link: [loxdegio/emuleqt-responsive-webui](https://gitlab.com/loxdegio/emuleqt-responsive-webui)
- Verified release: [v4.4.0](https://gitlab.com/loxdegio/emuleqt-responsive-webui/-/releases/v4.4.0) (2026-12-17).
- Source checked 2026-12-19: default HEAD [513d8b4](https://gitlab.com/loxdegio/emuleqt-responsive-webui/-/commit/513d8b4f9b2b21cb82a0812c5a89b3bcba767291)
  points at that release. GPL-3.0-or-later. Adoption count and final pipeline
  success remain unverified.
- Notes: Community UI for the eMule Qt 0.8.19 REST contract. The release
         lists a static ZIP and Linux amd64 container. The release notes
         record the initial canceled tag pipeline and paused ARM64 build.

#### aMule React UI

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active, released aMule WebUI alternative
- Language/platform: React/TypeScript/Docker over `amuleapi`
- Link: <https://github.com/alvarogl/amule-react-ui>
- Repo stats (GitHub, 2026-12-19):
  - `alvarogl/amule-react-ui` (public): 1 star, 0 forks, 0 open issues. `main` head
    `3964d782` (2026-11-23); latest release `v1.2.1` (2026-11-23); GitHub license
    signal MIT; head checks failed.
- Notes: Full browser controller for aMule 3.1's REST/SSE `amuleapi`, covering
         authentication, transfers, search, servers, Kad, shared files,
         peers, categories, preferences, logs, and statistics. The repository
         includes API tests, browser E2E coverage, container packaging, and
         deployment guidance. It is a UI/control reference and delegates all
         network behavior to aMule.

#### hispamula-indexer

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active, new integration
- Language/platform: Python/FastAPI/Docker
- Link: <https://github.com/ascalotoru/hispamula-indexer>
- Repo stats (GitHub, 2026-12-19):
  - `ascalotoru/hispamula-indexer` (public): 0 stars, 0 forks, 0 open issues. `master`
    head `a428d42c` (2026-11-22); latest release `v1.1.1` (2026-11-22); GitHub license
    signal Apache-2.0; head checks passed.
- Notes: Authenticated Torznab/Newznab scraper for a public eD2K-link catalog.
         It emits real `ed2k://` identities through an aMulerr-compatible
         magnet wrapper for downstream aMule workflows; it does not itself
         query, serve, or publish on the eD2K/Kad networks.

#### GM_EmuleLinker

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Maintained, released browser userscript
- Language/platform: JavaScript/userscript
- Link: <https://github.com/alo0/GM_EmuleLinker>
- Repo stats (GitHub, 2026-12-19):
  - `alo0/GM_EmuleLinker` (public): 7 stars, 1 fork, 0 open issues. `master` head
    `a91b01f8` (2026-11-16); latest release `v0.15` (2026-11-16); GitHub license
    signal GPL-3.0; no head check rollup visible.
- Notes: Browser helper for sending ED2K links to remote eMule/aMule/MLDonkey/system
         handlers.

#### aMule eD2k Link Fixer

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Maintained** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Maintained Chrome-family eD2K link handler
- Language/platform: WebExtension Manifest V3
- Link: [amule-org/amule-chrome-extension](https://github.com/amule-org/amule-chrome-extension)
- Repo stats (GitHub, 2026-12-19):
  - `amule-org/amule-chrome-extension` (public): 2 stars, 1 fork, 1 open issue.
    `master` head `1f514164` (2026-11-11); no non-prerelease GitHub release; GitHub
    license signal GPL-2.0; head checks passed.
- Notes: Sends eD2K links through the operating-system handler registered by aMule 3.1 or
         newer. The browser extension delegates transfers and peer participation to
         aMule.

#### aMule M26

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Active, needs runtime review
- Language/platform: Web template / Docker
- Link: <https://github.com/jjling2011/amule-m26>
- Repo stats (GitHub, 2026-12-19):
  - `jjling2011/amule-m26` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `5b54091d` (2026-07-03); latest release `v0.1.8` (2026-06-27); GitHub license
    signal GPL-2.0; no head check rollup visible.
- Notes: Modern aMule WebUI template packaged around the `ngosang/docker-amule`
         configuration model. Useful UI/packaging lead; not a protocol
         implementation by itself.

#### goed2kd

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Maintained** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟢 Maintained/early
- Language/platform: Go daemon/API
- Link: <https://github.com/chenjia404/goed2kd>
- Repo stats (GitHub, 2026-12-19):
  - `chenjia404/goed2kd` (public): 5 stars, 1 fork, 0 open issues. `master` head
    `14d71398` (2026-04-09); latest release `v0.0.3` (2026-04-03); no GitHub-detected
    license; no head check rollup visible.
- Notes: Headless daemon over `goed2k` with HTTP/JSON RPC and WebSocket events
         for server/Kad control, downloads, search, shared files, state, and
         future WebUI integration. Distinct from `goed2k-server`, which is a
         network index server rather than a client daemon.

### Tier 3 — Experimental or verification required

#### Rayload

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active Android frontend; runtime and package provenance unverified
- Language/platform: Android frontend and Aria2 Next engine
- Link: [shiwushuifeng/Rayload](https://github.com/shiwushuifeng/Rayload)
- Repo stats (GitHub, 2026-12-19):
  - `shiwushuifeng/Rayload` (public): 19 stars, 0 forks, 0 open issues. `main` head
    `789391a5` (2026-12-19); latest release `v1.0.5` (2026-12-19); GPL-3.0 declared by
    README; GitHub reports an unclassified license file; no head check rollup visible.
- Notes: The README describes a GUI that delegates eD2K and Kad to Aria2 Next. Publication
         behavior depends on the bundled engine and remains unverified for this
         package.

#### fn-emule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active fnOS package; bundled runtime unverified
- Language/platform: fnOS package, Vue and Python
- Link: [Smi13zZ/fn-emule](https://github.com/Smi13zZ/fn-emule)
- Repo stats (GitHub, 2026-12-19):
  - `Smi13zZ/fn-emule` (public): 6 stars, 0 forks, 0 open issues. `main` head
    `5751347a` (2026-12-19); latest release `v26.12.18` (2026-12-08); GitHub license
    signal MIT; no head check rollup visible.
- Notes: Provides a local Web controller around an aMule 2.3.3 bundle for fnOS. The README
         describes native network operations through the bundled daemon.

#### ed2k-ios

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 iOS remote interface; backend provenance unverified
- Language/platform: SwiftUI iOS app with embedded player
- Link: [lydxzx/ed2k-ios](https://github.com/lydxzx/ed2k-ios)
- Repo stats (GitHub, 2026-12-19):
  - `lydxzx/ed2k-ios` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `8dc02a58` (2026-12-18); no non-prerelease GitHub release; no GitHub-detected
    license; no head check rollup visible.
- Notes: The app name suggests an eD2K client. Its [Swift API
         client](https://github.com/lydxzx/ed2k-ios/blob/8dc02a582ba767a35b750c512f9d41877a3d0965/Sources/Core/APIClient.swift)
         delegates search, download management, and library playback to an HTTP
         service. No native eD2K or Kad engine was visible in the reviewed tree.

#### aMule Weekly Builds

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active third-party packaging; package provenance independently unverified
- Language/platform: Launchpad Ubuntu PPA and packaging automation
- Link: [3togo/amule-weekly-builds](https://github.com/3togo/amule-weekly-builds)
- Repo stats (GitHub, 2026-12-19):
  - `3togo/amule-weekly-builds` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `767f6b45` (2026-12-17); no non-prerelease GitHub release; no GitHub-detected
    license; no head check rollup visible.
- Notes: Tracks upstream aMule as weekly Ubuntu packages. The repository documents checking
         Launchpad publication state and matching package versions in APT indexes.
         Package supervision and network behavior come from distinct layers.

#### aMularr (`manuel-alcocer/amularr`)

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active, new and independently unverified
- Language/platform: Python/FastAPI/Docker
- Link: <https://github.com/manuel-alcocer/amularr>
- Repo stats (GitHub, 2026-12-19):
  - `manuel-alcocer/amularr` (public): 2 stars, 0 forks, 0 open issues. `main` head
    `32d227ee` (2026-12-16); no non-prerelease GitHub release; no GitHub-detected
    license; head checks passed.
- Notes: Separate from both `aMulerr` and `amarr`. It implements a Torznab
         indexer and qBittorrent-compatible download-client bridge while
         speaking aMule's External Connections protocol directly. The source
         includes unit/integration tests and container deployment, but its EC
         coverage, authentication boundaries, queue semantics, and license
         need review before reuse.

#### p2pwatch

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active, needs privacy/runtime review
- Language/platform: Python
- Link: <https://github.com/mission-titar/p2pwatch>
- Repo stats (GitHub, 2026-12-19):
  - `mission-titar/p2pwatch` (public): 0 stars, 0 forks, 6 open issues. `main` head
    `cf9bcee7` (2026-12-15); latest release `v4.1.0` (2026-10-05); GitHub license
    signal AGPL-3.0; head checks passed.
- Notes: Continuous eD2K/Kad crawler and indexer for recovery-oriented
         searches. The project states that it records file observations and
         protocol-provided pseudonymous source identifiers but not peer IPs,
         ports, or countries. Review protocol completeness, retention,
         consent, and deployment behavior independently before reuse.

#### aMule Remote for Android

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active Android controller; runtime unverified
- Language/platform: Android mobile app
- Link: [Vincenzo-Puzone/amule-remote](https://github.com/Vincenzo-Puzone/amule-remote)
- Repo stats (GitHub, 2026-12-19):
  - `Vincenzo-Puzone/amule-remote` (public): 0 stars, 0 forks, 0 open issues. `master`
    head `00db70bc` (2026-12-14); no non-prerelease GitHub release; GitHub license
    signal GPL-3.0; no head check rollup visible.
- Notes: Controls aMule 3.2 through amuleapi. The README documents search, transfers, server
         lists, and Kad status. The same developer's eMule-Qt Remote targets the
         separate eMule Qt application. The Apple-platform aMule Remote entry has a
         separate upstream.

#### eMule-Qt Remote

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active Android controller; API behavior unverified
- Language/platform: Android mobile app
- Link: [Vincenzo-Puzone/emuleqt-remote](https://github.com/Vincenzo-Puzone/emuleqt-remote)
- Repo stats (GitHub, 2026-12-19):
  - `Vincenzo-Puzone/emuleqt-remote` (public): 0 stars, 0 forks, 0 open issues. `main`
    head `fecb9f82` (2026-12-14); no non-prerelease GitHub release; GPL-3.0-or-later
    declared by README; no head check rollup visible.
- Notes: The README describes a remote controller for eMule Qt. The controlled desktop
         application performs all peer and server operations.

#### eDonkeyEgg

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Released Windows download shell; bundled runtime provenance unverified
- Language/platform: WinUI 3 (main release) and WPF/.NET Framework (Portable sibling)
- Link: [shadiao103az/eDonkeyEgg](https://github.com/shadiao103az/eDonkeyEgg)
- Repo stats (GitHub, 2026-12-19):
  - `shadiao103az/eDonkeyEgg` (public): 5 stars, 0 forks, 0 open issues. `main` head
    `b4aa4967` (2026-12-11); latest release `v3.0.0` (2026-12-11); no GitHub-detected
    license; no head check rollup visible.
  - `shadiao103az/eDonkeyEggPortable` (public): 1 star, 0 forks, 0 open issues. `main`
    head `65c2bd27` (2026-12-11); no non-prerelease GitHub release; GitHub license
    signal MIT; no head check rollup visible.
- Notes: Wraps eMule 0.50a for eD2K and MonoTorrent for BitTorrent. The same author's
         [Portable edition](https://github.com/shadiao103az/eDonkeyEggPortable),
         formerly MiniGet, targets Windows 7 through 11. Both delegate eD2K wire
         behavior to the bundled engine.

#### emule-agent

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active aMule controller; runtime unverified
- Language/platform: Python CLI and Claude integration
- Link: [macmagic/emule-agent](https://github.com/macmagic/emule-agent)
- Repo stats (GitHub, 2026-12-19):
  - `macmagic/emule-agent` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `dea5aa4a` (2026-12-10); latest release `1.0.0` (2026-12-10); GitHub license
    signal MIT; no head check rollup visible.
- Notes: The published controller calls aMule's Web interface for status, search, queueing,
         and downloads. Network operations remain in aMule.

#### HolyArrs njMule plugin

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Experimental njMule integration
- Language/platform: Go plugin for HolyArrs
- Link: [victorespi81/holyarrs-njmule-plugin](https://github.com/victorespi81/holyarrs-njmule-plugin)
- Repo stats (GitHub, 2026-12-19):
  - `victorespi81/holyarrs-njmule-plugin` (public): 0 stars, 0 forks, 0 open issues.
    `main` head `07e4a42e` (2026-12-09); no non-prerelease GitHub release; GitHub
    license signal MIT; no head check rollup visible.
- Notes: Uses njMule's JSON API to search and queue eD2K links. It translates source counts
         for Torznab-style results and documents limited completion and
         download-removal coverage. It delegates peer traffic to njMule.

#### MLDonkey Next

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Released MLDonkey control UI; back-end interoperability unverified
- Language/platform: Web UI and Android/Linux application
- Link: [carlonluca/mldonkey-next](https://github.com/carlonluca/mldonkey-next)
- Repo stats (GitHub, 2026-12-19):
  - `carlonluca/mldonkey-next` (public): 32 stars, 2 forks, 2 open issues. `master`
    head `80ebec2c` (2026-12-08); latest release `v1.11.2` (2026-12-08); GitHub
    license signal GPL-3.0; no head check rollup visible.
- Notes: Modern download control frontend for MLDonkey. Releases provide Android packages and
         Linux AppImage builds. The MLDonkey daemon handles eD2K/eMule networking.

#### aMule for Home Assistant

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Released aMule package and automation integration
- Language/platform: Home Assistant app, browser UI, sensors, and controls
- Link: [jmanera/ha-amule](https://github.com/jmanera/ha-amule)
- Repo stats (GitHub, 2026-12-19):
  - `jmanera/ha-amule` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `47c8de45` (2026-11-22); latest release `v1.0.0` (2026-11-22); GitHub license
    signal Apache-2.0; head checks passed.
- Notes: Packages aMule with a modern Web UI. Its separate Home Assistant integration exposes
         controls, transfer and queue sensors, shared-file counts, and events. The
         bundled daemon handles eD2K and Kad.

#### Home Assistant eMule Add-on

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active Wine bundle; package runtime unverified
- Language/platform: Home Assistant OS, Wine, browser desktop
- Link: [stefanodr/ha-addon-emule](https://github.com/stefanodr/ha-addon-emule)
- Repo stats (GitHub, 2026-12-19):
  - `stefanodr/ha-addon-emule` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `ab059dc2` (2026-11-22); latest release `v0.2.0` (2026-11-22); no GitHub-detected
    license; no head check rollup visible.
- Notes: Packages the Windows eMule Community 0.70b client with Wine and exposes its existing
         interface in Home Assistant. The upstream client performs network
         operations.

#### aMulio

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active, incomplete end-to-end media integration
- Language/platform: Python/FastAPI Stremio bridge over aMule 3.1 `amuleapi`
- Link: <https://github.com/alexruperez/amulio>
- Repo stats (GitHub, 2026-12-19):
  - `alexruperez/amulio` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `b25b55a4` (2026-11-18); no non-prerelease GitHub release; GitHub license signal
    Apache-2.0; head checks passed.
- Notes: Exposes a self-hosted aMule library as a private Stremio catalog,
         uses signed stream URLs, enqueues selected eD2K links, and streams
         completed files from allowlisted paths. Its README says live
         discovery, queueing, progress, and cancellation are validated while
         controlled completion/playback remains pending. It is a controller
         and media UX reference, not an eD2K/Kad implementation.

#### Motrix ED2K

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Released Motrix desktop fork; eD2K runtime behavior unverified
- Language/platform: Motrix frontends for macOS and Windows
- Link: [a2109246162-tech/motrix-ed2k](https://github.com/a2109246162-tech/motrix-ed2k)
- Repo stats (GitHub, 2026-12-19):
  - `a2109246162-tech/motrix-ed2k` (public): 0 stars, 0 forks, 0 open issues. `main`
    head `b1bd8160` (2026-11-17); latest release `v2.4.2-ed2k.1` (2026-11-17); GitHub
    reports an unclassified license file; no head check rollup visible.
- Notes: This fork bundles an Aria2 Next 3.1.0 engine for eD2K and Kad. The same owner's
         [Windows
         package](https://github.com/a2109246162-tech/motrix-ed2k-windows/releases/tag/v2.4.2-ed2k-win)
         is a sibling distribution. The project describes reciprocal sharing.
         Verification of the bundled engine, policy, and licensing remains open.

#### Mularr Home Assistant integration

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active, new derivative integration
- Language/platform: Python Home Assistant custom component/HACS package
- Link: <https://github.com/evlas/Mularr>
- Repo stats (GitHub, 2026-12-19):
  - `evlas/Mularr` (public): 1 star, 0 forks, 1 open issue. `main` head `6819fa4a`
    (2026-10-31); latest release `v1.0.3` (2026-10-31); GitHub license signal GPL-3.0;
    no head check rollup visible.
- Notes: Home Assistant integration for monitoring and automating a Mularr
         instance through sensors, switches, buttons, and a coordinator/API
         layer. It is two controller layers removed from the wire and should
         be evaluated for home-automation UX only.

#### ed2k-indexer

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Recent source activity, deployment unverified
- Language/platform: Python
- Link: <https://github.com/tronarite/ed2k-indexer>
- Repo stats (GitHub, 2026-12-19):
  - `tronarite/ed2k-indexer` (public): 2 stars, 0 forks, 0 open issues. `main` head
    `54681e89` (2026-10-26); no non-prerelease GitHub release; GitHub license signal
    MIT; no head check rollup visible.
- Notes: Self-hosted Torznab-compatible indexer for Radarr/Sonarr and eMule workflows.

#### TauriMule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active, new alpha
- Language/platform: Rust/Tauri/TypeScript Windows front end over `amuled`
- Link: <https://github.com/alexwing/Taurimule>
- Repo stats (GitHub, 2026-12-19):
  - `alexwing/Taurimule` (public): 2 stars, 0 forks, 0 open issues. `main` head
    `31998d75` (2026-10-05); latest release `v0.3.0` (2026-10-05); GitHub license
    signal GPL-3.0; head checks passed.
- Notes: New lightweight Windows UI/orchestration layer that bundles or drives
         the existing aMule daemon through the External Connections protocol;
         it does not implement the eD2K/Kad wire. The initial repository was
         produced in seven commits on one day and already included a broad UI,
         four translations, manuals, screenshots, and release packaging. That
         is evidence of rapid or agent-accelerated construction, not by itself
         evidence of runtime maturity; the author does not explicitly label it
         vibe-coded. Track its multi-tab search, import, filename-cleanup,
         Tauri/EC, and desktop-packaging ideas. Verify the bundled `amuled`
         binary's provenance, redistribution terms, EC coverage, and live
         behavior before treating the package as a compatibility reference.

#### aMule Modern

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Active, new desktop shell needing runtime review
- Language/platform: C#/Avalonia desktop front end for aMule 3.0.1
- Link: <https://github.com/eduardoddddddd/amule-modern>
- Repo stats (GitHub, 2026-12-19):
  - `eduardoddddddd/amule-modern` (public): 0 stars, 0 forks, 0 open issues. `main`
    head `40fc1b96` (2026-10-02); no non-prerelease GitHub release; GitHub license
    signal GPL-2.0; no head check rollup visible.
- Notes: Windows/macOS shell that controls a local aMule daemon over EC. The
         source includes tests and launch/build scripts but no reviewed CI or
         release artifacts. Treat its desktop composition and EC mapping as a
         fresh lead, not as proof of complete aMule behavior.

#### aMule web controllers

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Experimental** · **Ecosystem dependency** · **Controller/indexer role**
- Status: 🟡 Needs verification
- Language/platform: Web/API tooling
- Link: Public search lead
- Notes: Generic bucket for web/API control projects not yet split out above.
         Current named examples include aMuTorrent, TransMule, Mularr, aMulerr,
         amarr, aMularr, aMulio, aMule Nuxt, TauriMule, aMule Remote, aMule
         Modern, and goed2kd.
