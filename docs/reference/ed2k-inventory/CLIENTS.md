---
title: "eD2K and Kad Clients: eMule, aMule, and Modern Forks"
description: "Compare eMule, aMule, and modern eD2K and Kad clients by platform, release activity, native protocol support, and file sharing behavior."
---

# Modern eD2K Clients, Forks, and Front Ends

[← Back to the eD2K inventory dashboard](../ED2K-PROJECT-INVENTORY.md) · [Prior snapshot](https://github.com/emulebb/emulebb-tooling/blob/4576da809b4180216103edb5b4a3e9bee09eee72/docs/reference/ed2k-inventory/CLIENTS.md)

Current clients are ranked by activity and public adoption. The capability tier
records download-only implementations separately from clients with upload participation.

[Ranking methodology](METHODOLOGY.md) explains the evidence behind each label.
Repository statistics and access checks are dated snapshots.

## Modern Clients, Forks, And Front Ends

### Ranking summary

| Project | Activity | Adoption | Maturity | Relevance | Latest activity | GitHub stars | Participation |
|---|---|---|---|---|---|---:|---|
| Gopeed | 🟢 Active/current | 🟢 Established | Active development | Direct competitor/watchlist | 2026-12-19 | 30,187 | ❔ Contribution mode not independently classified |
| aMule | 🟢 Active/current | 🟢 Established | Active development | Direct competitor/watchlist | 2026-12-19 | 498 | 🟢 Upload queue and peer upload verified in tagged source |
| eMule Qt | 🟢 Active/current | 🟡 Visible | Active development | Direct competitor/watchlist | 2026-12-19 | 120 | 🟢 Upload and sharing observed in released source |
| aria2-next | 🟢 Active/current | 🟢 Established | Released | Direct competitor/watchlist | 2026-12-15 | 914 | 🟢 Upload/share behavior documented |
| Ember | 🟢 Active/current | 🟡 Visible | Active development | Direct competitor/watchlist | 2026-12-13 | 51 | ❔ Contribution mode not independently classified |
| rucio | 🟢 Active/current | 🟡 Visible | Released | Direct competitor/watchlist | 2026-12-07 | 63 | 🟢 Uploads verified chunks and seeds completed files |
| eMule Community | 🟢 Active/current | 🟢 Established | Maintained | Direct competitor/watchlist | 2026-08-20 | 1,307 | 🟢 Upload queue verified in tagged source |
| eMuleAI | 🟢 Active/current | 🟡 Visible | Active development | Direct competitor/watchlist | 2026-07-25 | 84 | ❔ Contribution mode not independently classified |
| emulebb-rust | 🟢 Active/current | ⚪ Niche | Stable | Direct competitor/watchlist | 2026-12-18 | 16 | 🟢 Shares files and seeds completed downloads |
| aMule Android Preview | 🟢 Active/current | ⚪ Niche | Released | Ecosystem watchlist | 2026-12-17 | 10 | 🟢 Sharing documented by the bundled aMule app |
| Mulee | 🟢 Active/current | ⚪ Niche | Experimental | Ecosystem watchlist | 2026-12-07 | 3 | ❔ Contribution mode not independently classified |
| eMule eSE LiveTV | 🟢 Active/current | ⚪ Niche | Active development | Ecosystem watchlist | 2026-11-15 | 21 | ❔ Contribution mode not independently classified |
| eMule Next | 🟢 Active/current | ⚪ Niche | Experimental | Direct competitor/watchlist | 2026-11-08 | 8 | ❔ Contribution mode not independently classified |
| eMuleRust (`laurentgeynet-ux/eMule-Rust`) | 🟢 Active/current | ⚪ Niche | Experimental | Direct competitor/watchlist | 2026-10-18 | 6 | 🟢 Upload/share behavior documented |
| macMule | 🟢 Active/current | ⚪ Niche | Maintained | Ecosystem watchlist | 2026-02-14 | 25 | ❔ Contribution mode not independently classified |
| njMule | 🟡 Verification needed | ⚪ Niche | Released | Direct competitor/watchlist | 2026-12-19 | 44 | 🟢 Upload and sharing observed in released source |
| OctoMX | 🟡 Verification needed | ⚪ Niche | Released | Direct competitor/watchlist | 2026-12-19 | 14 | 🟢 Upload and sharing observed in released source |
| QtMule | 🟡 Verification needed | ❔ Unknown | Experimental | Ecosystem watchlist | 2026-12-19 | Unknown | 🟢 File publishing and upload queue observed in source |
| lphant-cli | 🟡 Verification needed | ⚪ Niche | Released | Direct competitor/watchlist | 2026-12-18 | 0 | 🟢 eD2K uploader present in released source |
| MyMule | 🟡 Verification needed | ⚪ Niche | Released | Direct competitor/watchlist | 2026-12-13 | 16 | 🟢 Upload/share behavior documented |
| FileCentipede | 🟡 Verification needed | 🟢 Established | Released | Direct competitor/watchlist | 2026-12-09 | 10,963 | ❔ Contribution mode not independently classified |
| eMuleMac | 🟡 Verification needed | ⚪ Niche | Released | Ecosystem watchlist | 2026-12-08 | 0 | 🟢 Documented uploads through aMule |
| MLDonkey (OCaml 5 fork) | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem watchlist | 2026-12-04 | 17 | ❔ Contribution mode not independently classified |
| avwarez eMule build/fork | 🟡 Verification needed | ⚪ Niche | Active development | Ecosystem watchlist | 2026-11-25 | 4 | ❔ Contribution mode not independently classified |
| ed2k-client (Python) | 🟡 Verification needed | ⚪ Niche | Experimental | Direct competitor/watchlist | 2026-11-08 | 1 | 🟢 Optional upload/share support documented |
| rmule | 🟡 Verification needed | ⚪ Niche | Experimental | Direct competitor/watchlist | 2026-11-02 | 0 | 🟢 Upload/share behavior documented |
| Kelpie | 🟡 Verification needed | ⚪ Niche | Experimental | Ecosystem watchlist | 2026-10-02 | 12 | ❔ Contribution mode not independently classified |
| AmuleD v2 Python | 🟡 Verification needed | ⚪ Niche | Active development | Ecosystem watchlist | 2026-09-29 | 0 | ❔ Contribution mode not independently classified |
| padMule | 🟡 Verification needed | ⚪ Niche | Experimental | Direct competitor/watchlist | 2026-08-14 | 3 | 🟡 Full peer with optional policy-incompatible Leech Mode |
| HydraP2P | 🟡 Verification needed | ❔ Unknown | Experimental | Ecosystem watchlist | Unknown | Unknown | ❔ Contribution mode not independently classified |
| iMule | 🟡 Verification needed | ❔ Unknown | Reference-only | Ecosystem watchlist | Unknown | Unknown | ❔ Contribution mode not independently classified |
| xMule/lMule | 🟡 Verification needed | ❔ Unknown | Reference-only | Ecosystem watchlist | Unknown | Unknown | ❔ Contribution mode not independently classified |
| eMuleBB | 🟣 Archive/reference | ⚪ Niche | Stable | Workspace baseline | 2026-12-11 | 43 | ❔ Contribution mode not independently classified |
| Envy | ⚫ Stale/historical | 🟡 Visible | Stale | Historical reference | 2026-08-07 | 54 | ❔ Contribution mode not independently classified |
| p2p-overlord | ⚫ Stale/historical | ❔ Unknown | Reference-only | Historical reference | 2026-06-11 | 0 | ❔ Contribution mode not independently classified |
| MLDonkey | ⚫ Stale/historical | 🟡 Visible | Stale | Historical reference | 2025-01-28 | 345 | ❔ Contribution mode not independently classified |
| Hathi | ⚫ Stale/historical | ⚪ Niche | Reference-only | Historical reference | 2022-04-18 | 1 | 🟢 Upload/share behavior documented |
| Shareaza | ⚫ Stale/historical | 🟡 Visible | Stale | Historical reference | 2019-08-07 | 128 | ❔ Contribution mode not independently classified |
| JMule | ⚫ Stale/historical | ⚪ Niche | Reference-only | Historical reference | 2015-02-22 | 2 | ❔ Contribution mode not independently classified |
| Lphant | ⚫ Stale/historical | ⚪ Niche | Reference-only | Historical reference | 2012-05-19 | 26 | ❔ Contribution mode not independently classified |
| eMule Plus | 🟣 Archive/reference | ❔ Unknown | Reference-only | Historical reference | Unknown | Unknown | ❔ Contribution mode not independently classified |
| FluxDown | 🟢 Active/current | 🟢 Established | Active development | Direct competitor/watchlist | 2026-12-19 | 6,718 | 🔴 Download-only; no upload contribution |
| fastdl | 🟡 Verification needed | ⚪ Niche | Released | Direct competitor/watchlist | 2026-12-19 | 1 | 🔴 Download-only source path |
| PanMule | 🟡 Verification needed | ⚪ Niche | Experimental | Direct competitor/watchlist | 2026-12-04 | 0 | 🔴 Download-only; no upload contribution |

### Tier 1 — Active with visible adoption

#### Gopeed

- Assessment: **🟢 Active/current** · **🟢 Established** · **Active development** · **Direct competitor/watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Active, multi-protocol client with native eD2K integration
- Language/platform: Go core with Flutter desktop, mobile, and Web clients
- Link: <https://github.com/GopeedLab/gopeed>
- Repo stats (GitHub, 2026-12-19):
  - `GopeedLab/gopeed` (public): 30,187 stars, 1,983 forks, 364 open issues. `main`
    head `b286a50e` (2026-12-19); latest release `v2.0.0` (2026-11-25); GitHub license
    signal GPL-3.0; head checks failed.
- Notes: eD2K support landed immediately before `v1.9.3` and the current
         fetcher integrates `monkeyWie/goed2k` for real transfers, resume
         state, peer statistics, configuration, and task lifecycle; it is not
         merely an `ed2k://` handler. Its very large user-facing footprint
         makes it the most visible newly identified eD2K-capable product in
         this sweep. Several reviewed head build jobs were failed or
         cancelled, and protocol behavior inherits `goed2k`; verify stock
         compatibility independently and do not use GPL-3.0 code in the
         GPL-2.0-only eMuleBB Rust tree.

#### aMule

- Assessment: **🟢 Active/current** · **🟢 Established** · **Active development** · **Direct competitor/watchlist** · **🟢 Upload queue and peer upload verified in tagged source**
- Status: 🟢 Active
- Language/platform: Cross-platform C++/wxWidgets
- Current upstream: [amule-org/amule](https://github.com/amule-org/amule). The
  [amule-project predecessor](https://github.com/amule-project/amule) preserves the earlier source and releases.
- Repo stats (GitHub, 2026-12-19):
  - `amule-org/amule` (public): 498 stars, 47 forks, 28 open issues. `master` head
    `cc0d642f` (2026-12-19); latest release `3.2.0` (2026-10-28); GPL-2.0-or-later
    declared in LICENSE.md; head checks failed.
  - `amule-project/amule` (public): 1,367 stars, 310 forks, 21 open issues. `master`
    head `6a110563` (2026-06-25); latest release `3.0.0` (2026-06-08); GitHub license
    signal GPL-2.0; head checks passed.
- Local reference (2026-10-19): managed `repos\amule` at
  `cfc357134e97561685a91c6822222493d39c7de2`; snapshot used in
  source, build, and offline parity work.
- Notes: The 3.2.0 tag contains the [upload queue](https://github.com/amule-org/amule/blob/3.2.0/src/UploadQueue.cpp)
         and [peer upload code](https://github.com/amule-org/amule/blob/3.2.0/src/UploadClient.cpp).
         The aMule 3.2.0 release notes document opt-in IPv6, server-coordinated NAT
         traversal, uTP, and QUIC build options. The historical `emulebb/amule`
         Windows fork remains a remote of the managed clone. PR #1715 merged on
         2026-10-29 and reports isolated accelerated publication against
         `ed2k-server v0.9.81`. Large public-server load remains outside that
         evidence.

#### eMule Qt

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Direct competitor/watchlist** · **🟢 Upload and sharing observed in released source**
- Status: 🟢 Active
- Language/platform: Qt 6/C++23
- Link: <https://github.com/ModderMule/emule-qt>
- Repo stats (GitHub, 2026-12-19):
  - `ModderMule/emule-qt` (public): 120 stars, 12 forks, 11 open issues. `main` head
    `30426ccb` (2026-12-19); latest release `v0.8.23` (2026-12-18); GitHub license
    signal GPL-2.0; no head check rollup visible.
- Derivatives: [queenyjohns/emule-qt-no-ads](https://github.com/queenyjohns/emule-qt-no-ads/releases/tag/v0.8.23)
  issued v0.8.23 with six assets on 2026-12-18. [KuwaLee/emule-qt](https://github.com/KuwaLee/emule-qt)
  uses a personal branch for peer endpoint and hostname UI changes and had no release.
  The WebUI and Android remote controller appear in the controller inventory.
- Notes: Modern C++/Qt client with eD2K, Kad, IPv6, and BitTorrent support described by
         upstream.
         [v0.8.23](https://github.com/ModderMule/emule-qt/releases/tag/v0.8.23)
         ships Windows, macOS, and Linux packages. Its tagged tree contains the
         [upload
         client](https://github.com/ModderMule/emule-qt/blob/v0.8.23/src/core/client/UploadClient.cpp),
         [upload queue
         tests](https://github.com/ModderMule/emule-qt/blob/v0.8.23/tests/tst_UploadQueue.cpp),
         and Kad publication state. The October snapshot recorded stock-style
         200-file/60-second publishing. Current IPv6, alternate-network features,
         and wire parity are separate verification questions. See the [project
         homepage](https://emule-qt.org/).

#### aria2-next

- Assessment: **🟢 Active/current** · **🟢 Established** · **Released** · **Direct competitor/watchlist** · **🟢 Upload/share behavior documented**
- Status: 🟢 Active, released, needs protocol review
- Language/platform: C++20; Windows, macOS, Linux, and Android
- Link: <https://github.com/AnInsomniacy/aria2-next>
- Repo stats (GitHub, 2026-12-19):
  - `AnInsomniacy/aria2-next` (public): 914 stars, 41 forks, 3 open issues. `main`
    head `86d0a1b1` (2026-12-15); latest release `v3.1.5` (2026-12-15); GitHub license
    signal GPL-2.0; head checks passed.
- Notes: New download engine preserving aria2 command-line, configuration,
         session, and JSON-RPC surfaces while adding a native eD2K/Kad
         implementation. Its README claims server and Kad source/search,
         verified transfers, upload queues, credits, obfuscation, persisted
         identity, sharing, and wire checks against aMule. Source review on
         2026-10-13 found that `ServerSession` offers at most the first 200
         shareable entries and repeats that selection every ten minutes; it
         has no continuation cursor or negotiated pace. Treat the broader
         claims as a strong interoperability lead, not an oracle, until code
         and live traces are independently reviewed. `FateLightX/AriaLite` is
         a current macOS front end that bundles this engine.

#### Ember

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Direct competitor/watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Active, protocol-extension caution
- Language/platform: Rust/Tauri/Svelte; Windows and Linux packages
- Link: <https://github.com/untaimed18/Ember-P2P>
- Repo stats (GitHub, 2026-12-19):
  - `untaimed18/Ember-P2P` (public): 51 stars, 1 fork, 6 open issues. `main` head
    `0b56313f` (2026-12-13); latest release `v1.8.6` (2026-12-13); GitHub license
    signal GPL-3.0; head checks passed.
- Notes: Ground-up client that implements eD2K/Kad interoperation but also
         enables its own encrypted Ember DHT and an Ember-only peer-exchange
         opcode. Those additions make it a useful implementation and adoption
         lead, but not a stock-compatible default-behavior reference for
         eMuleBB. Its README documents remaining end-to-end gaps. All eight
         checks on the `v1.7.4` release commit passed, while two of seven checks
         on the reviewed default-branch commit were failing.

#### rucio

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Released** · **Direct competitor/watchlist** · **🟢 Uploads verified chunks and seeds completed files**
- Status: 🟢 Active, released, partial eMule bridge
- Language/platform: Rust; daemon, CLI, embedded WebUI, containers, and
  optional Tauri desktop shell
- Link: <https://github.com/ogarcia/rucio>
- Repo stats (GitHub, 2026-12-19):
  - `ogarcia/rucio` (public): 63 stars, 2 forks, 1 open issue. `master` head
    `24a93b7e` (2026-12-07); latest release `0.50.0` (2026-10-28); GitHub license
    signal GPL-3.0; head checks passed.
- Notes: New Rust P2P file-sharing product inspired by eMule and MLDonkey. Its
         primary network is a separate libp2p stack using Kademlia discovery,
         Gossipsub keyword search, BLAKE3 content identities, and `rucio:`
         links. The optional `rucio-emule` bridge can bootstrap Kad2, search
         keywords and sources, download `ed2k://` files, upload verified
         partial chunks, and continue seeding completed files. It is not a
         full eMule replacement: the audited scope has no eD2K server leg or
         AICH, intentionally omits RSA secure identification, and advertises
         no client-UDP reask, source exchange, or shared-directory browsing.
         The project has substantive Rust CI (`fmt`, Clippy with
         `-D warnings`, and all-feature tests); all checks on the reviewed
         default branch and `0.49.0` release commit passed, but its scripted
         E2E lane excludes the live eMule leg. The local HTTP API defaults to
         loopback but has no built-in authentication when exposed. Treat Rucio
         as a strong daemon/product-packaging and clean network-separation reference;
         require independent wire traces before using its eMule behavior as an
         oracle, and do not copy GPL-3.0-only implementation code into the
         GPL-2.0-only eMuleBB Rust tree.

#### eMule Community

- Assessment: **🟢 Active/current** · **🟢 Established** · **Maintained** · **Direct competitor/watchlist** · **🟢 Upload queue verified in tagged source**
- Status: 🟢 Maintained
- Language/platform: Windows, C++/MFC
- Link: <https://github.com/irwir/eMule>
- Repo stats (GitHub, 2026-12-19):
  - `irwir/eMule` (public): 1,307 stars, 116 forks, 0 open issues. `master` head
    `88a8c8f2` (2016-04-10); latest release `eMule_v0.72a-community` (2026-08-20); no
    GitHub-detected license; no head check rollup visible.
- Notes: Community continuation of classic eMule. The [0.72a release tag](https://github.com/irwir/eMule/blob/eMule_v0.72a-community/srchybrid/UploadQueue.cpp)
         includes the upload queue implementation. The `v0.72a` release branch at `ac3d52ea`
         tracks the current stable distribution, including Windows ARM64 support.
         The default branch preserves older source. Managed app worktrees retain the
         community baseline and tracing reference.

#### eMuleAI

- Assessment: **🟢 Active/current** · **🟡 Visible** · **Active development** · **Direct competitor/watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Active
- Language/platform: Windows, C++/MFC
- Link: <https://github.com/eMuleAI/eMuleAI>
- Repo stats (GitHub, 2026-12-19):
  - `eMuleAI/eMuleAI` (public): 84 stars, 8 forks, 39 open issues. `master` head
    `a2f05dc8` (2026-07-25); latest release `eMuleAI_v1.6` (2026-07-25); no
    GitHub-detected license; no head check rollup visible.
- Notes: Modern eMule fork with UI, performance, and feature ideas already used as
         comparative reference in tooling docs.

### Tier 2 — Active or maintained, niche adoption

#### emulebb-rust

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Stable** · **Direct competitor/watchlist** · **🟢 Shares files and seeds completed downloads**
- Status: 🟢 Active, stable forward client
- Language/platform: Rust; headless multiplatform daemon plus embedded SPA WebUI
- Link: <https://github.com/emulebb/emulebb-rust>
- Repo stats (GitHub, 2026-12-19):
  - `emulebb/emulebb-rust` (public): 16 stars, 1 fork, 157 open issues. `main` head
    `fa96b7e4` (2026-12-18). GitHub reported GPL-2.0 and the head checks passed.
- Verified release: [rust-v0.1.1](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.1) (2026-12-23).
- Notes: Headless eD2K and Kad client with an embedded browser UI and authenticated REST API.
         Stable 0.1.1 adds OpenBSD ARM64 packages and a responsive WebUI with
         shared desktop and phone URLs. The Rust source is a separate implementation
         from the archived eMuleBB Windows product.

#### aMule Android Preview

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Released** · **Ecosystem watchlist** · **🟢 Sharing documented by the bundled aMule app**
- Status: 🟢 Active, released Android package for aMule
- Language/platform: Kotlin/Jetpack Compose Android shell with ARM64 aMule
  daemon and WebUI binaries
- Link: [amule-org/amule-android](https://github.com/amule-org/amule-android)
  (redirected from `XG-DL/amule-android-preview`)
- Repo stats (GitHub, 2026-12-19):
  - `amule-org/amule-android` (public): 10 stars, 1 fork, 1 open issue. `main` head
    `8e305df2` (2026-12-17); latest release `v0.1.11` (2026-12-14); GPL-2.0-or-later
    declared by upstream; head checks passed.
- Notes: Ships patched aMule 3.2.0 binaries with an integrated local UI and remote-control
         mode. The README documents sharing of completed files, an Android emulator
         smoke test, and upstream pinning. IPv6, geolocation, uTP, QUIC, and native
         translation catalogs are disabled in this packaged core. Runtime
         interoperability was not independently replayed for this inventory.

#### Mulee

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Experimental** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Active, new native macOS front end over aMule
- Language/platform: Swift/macOS application bundling `amuled`
- Link: <https://github.com/cqagc/mulee>
- Repo stats (GitHub, 2026-12-19):
  - `cqagc/mulee` (public): 3 stars, 0 forks, 0 open issues. `main` head `1e9bf383`
    (2026-12-07); latest release `v0.1.13` (2026-12-07); GitHub license signal
    GPL-3.0; no head check rollup visible.
- Notes: Polished Apple-Silicon download manager for HTTP, BitTorrent, eD2K,
         and video. It bundles a pinned aMule daemon as the eD2K engine and
         adds signed/notarized packaging, link handlers, browser extensions,
         native status surfaces, previews, sleep/disk handling, and port-
         forwarding guidance. Treat it as a product/UX and packaging
         reference, not an independent eD2K/Kad implementation.

#### eMule eSE LiveTV

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Active development** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Active
- Language/platform: Windows, C++/Node.js
- Link: <https://github.com/diad87/eMule-eSE-LiveTV>
- Repo stats (GitHub, 2026-12-19):
  - `diad87/eMule-eSE-LiveTV` (public): 21 stars, 4 forks, 0 open issues. `main` head
    `d08f8b07` (2026-08-02); latest release `v0.70b-eSE9.3.0` (2026-11-15); GitHub
    license signal GPL-2.0; head checks passed.
- Notes: eMule mod exploring P2P live TV over Kad/eD2K with HLS and Node.js web UI.
         No local checkout was present in the canonical workspace during the
         2026-05-29 refresh.

#### eMule Next

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Experimental** · **Direct competitor/watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Active, beta
- Language/platform: Windows C++/MFC
- Link: <https://github.com/favoritejonny/Emule-Next>
- Repo stats (GitHub, 2026-12-19):
  - `favoritejonny/Emule-Next` (public): 8 stars, 0 forks, 1 open issue. `main` head
    `417408d1` (2026-11-08); public prerelease `v1.0.0-beta.1` (2026-09-27); GitHub
    license signal GPL-2.0; head checks passed.
- Notes: Independent eMule Community fork with Win32/x64 portable packages,
         refreshed UI assets, 43 languages, CI, checksums, and SBOM release
         evidence. Treat it as a young fork and validate substantive runtime
         changes separately from packaging and presentation work.

#### eMuleRust (`laurentgeynet-ux/eMule-Rust`)

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Experimental** · **Direct competitor/watchlist** · **🟢 Upload/share behavior documented**
- Status: 🟢 Active, released candidate, independent verification required
- Language/platform: Rust/Flutter; Tokio daemon, JSON-RPC API, Windows and
  experimental Linux desktop bundles, CLI, and MCP server
- Link: <https://github.com/laurentgeynet-ux/eMule-Rust>
- Repo stats (GitHub, 2026-12-19):
  - `laurentgeynet-ux/eMule-Rust` (public): 6 stars, 0 forks, 0 open issues. `master`
    head `fbbea832` (2026-10-18); latest release `v0.2.0-RC3` (2026-10-17); GitHub
    license signal GPL-2.0; head checks passed.
- Notes: Young ground-up client targeting eMule 0.72a wire behavior. Source
         review found broad eD2K/Kad coverage including SX1/SX2, AICH, secure
         identification, client UDP, upload/download paths, and legacy import
         formats. All four checks on the reviewed default branch and all six
         release checks passed. The release reports pinned loopback
         interoperability with eMule 0.50a, eMule 0.72a, and aMule 3.1.0 plus
         a supervised public-network bench, but that evidence remains
         project-authored and needs independent traces before oracle use.
         Current docs retain gaps around peer chat/shared-file browsing,
         preview, outbound direct callback, and parts of port-test and Kad
         firewall behavior; the release also observed LowID despite UPnP.
         There is no fuzz or CodeQL workflow, and `cargo deny` is non-blocking.
         The protocol crate forbids unsafe code, but the daemon contains small
         Windows/ICMP unsafe FFI surfaces, so the README's tree-wide memory-
         safety wording is broader than the source.

#### macMule

- Assessment: **🟢 Active/current** · **⚪ Niche** · **Maintained** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟢 Maintained, packaging-only
- Language/platform: macOS application bundle around eMule Community and Wine
- Link: <https://github.com/mderouet/macMule>
- Repo stats (GitHub, 2026-12-19):
  - `mderouet/macMule` (public): 25 stars, 2 forks, 0 open issues. `master` head
    `511f3fe9` (2026-02-14); latest release `v0.70b` (2026-02-14); GitHub license
    signal GPL-2.0; no head check rollup visible.
- Notes: Build and packaging wrapper for running the current eMule Community
         x64 client through Wine on Apple Silicon and Intel macOS. It does not
         implement eD2K/Kad itself; protocol behavior remains the bundled
         eMule build's behavior.

### Tier 3 — Experimental or verification required

#### njMule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Direct competitor/watchlist** · **🟢 Upload and sharing observed in released source**
- Status: 🟡 Active, released; interoperability needs verification
- Language/platform: Rust engine, Tauri/Vue desktop frontend, Web UI, and headless Linux
- Link: <https://github.com/njMule/njMule>
- Repo stats (GitHub, 2026-12-19):
  - `njMule/njMule` (public): 44 stars, 3 forks, 1 open issue. `main` head `d1895803`
    (2026-12-19); latest release `v0.9.0` (2026-12-13); GitHub license signal GPL-3.0;
    head checks passed.
- Notes: October's initial Java/JavaFX entry predates the native Rust rewrite. The [v0.9.0
         release](https://github.com/njMule/njMule/releases/tag/v0.9.0) ships
         desktop packages and a static Linux ARM64 build. It documents persisted
         upload queue wait times, share exclusions, and less blocking during
         large-library hashing. The tagged [upload manager
         tests](https://github.com/njMule/njMule/blob/v0.9.0/njmule-engine/tests/upload_manager_test.rs)
         and [Kad publication
         tests](https://github.com/njMule/njMule/blob/v0.9.0/njmule-engine/tests/kad_publisher_test.rs)
         show implemented network participation. The October Java source used a
         200-file/60-second publishing schedule; the Rust publisher needs a fresh
         interoperability and pacing check.

#### OctoMX

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Direct competitor/watchlist** · **🟢 Upload and sharing observed in released source**
- Status: 🟡 Active, released multi-network client requiring verification
- Language/platform: C++/Qt 6 on Windows, macOS, and Linux
- Link: [robtacconelli/OctoMX](https://github.com/robtacconelli/OctoMX)
- Repo stats (GitHub, 2026-12-19):
  - `robtacconelli/OctoMX` (public): 14 stars, 0 forks, 5 open issues. `main` head
    `6a32cda9` (2026-12-19); latest release `v6.12.0` (2026-12-19); GPL-3.0-or-later
    declared by README; no head check rollup visible.
- Notes: The [v6.12.0
         source](https://github.com/robtacconelli/OctoMX/tree/v6.12.0/src/net/ed2k)
         contains native eD2K server, peer, and Kad modules. The tagged [upload
         manager](https://github.com/robtacconelli/OctoMX/blob/v6.12.0/src/net/ed2k/ed2k_upload.cpp)
         implements shared-file lookup, queuing, and verified part availability. The
         README also claims per-block multi-network retrieval. Its
         [known limitations](https://github.com/robtacconelli/OctoMX/tree/v6.12.0#known-limitations)
         include SecureIdent and credits, AICH recovery, server UDP obfuscation,
         Kad notes, and partial sharing via Kad. The December 19
         [macOS CI run](https://github.com/robtacconelli/OctoMX/actions/runs/50390999527)
         passed on Intel and Apple Silicon. Stock wire interoperability remains
         unverified. The ED3K publication fixes cover a separate protocol.

#### QtMule

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Experimental** · **Ecosystem watchlist** · **🟢 File publishing and upload queue observed in source**
- Status: 🟡 Active native eD2K development; no public release observed
- Language/platform: C++ and Qt 6.9
- Link: [canonical QtMule source on GitLab](https://gitlab.com/qtmule/QtMule) and
  [same-name GitHub placeholder](https://github.com/QtMule/QtMule)
- Metadata for the GitHub placeholder (2026-12-19):
  - `QtMule/QtMule` (public): 0 stars, 0 forks, 0 open issues. `main` head `721572dd`
    (2026-04-27); no non-prerelease GitHub release; GitHub license signal GPL-3.0; no
    head check rollup visible.
- Source checked 2026-12-19: GitLab head [1c3bbb72](https://gitlab.com/qtmule/QtMule/-/commit/1c3bbb720cec59552fba37a87983250321d09420).
  The source declares version 0.1.0 and GPL-3.0-or-later. No public Git tags
  or confirmed binary release were visible. GitLab adoption counts were unavailable.
- Notes: The GitLab tree contains a native eD2K server client, search, shared-file
         publishing, peer transfers, and an upload queue. Kad contact data and
         nodes.dat import are present, but the
         [Kad protocol constructor](https://gitlab.com/qtmule/QtMule/-/blob/1c3bbb720cec59552fba37a87983250321d09420/core/kadprotocol.cpp)
         is empty and [Kad search](https://gitlab.com/qtmule/QtMule/-/blob/1c3bbb720cec59552fba37a87983250321d09420/core/searchengine.cpp)
         is commented out. Callback and SX2 paths are also unfinished. The
         separate GitHub tree contained only its license. This project is distinct
         from ModderMule eMule Qt.

#### lphant-cli

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Direct competitor/watchlist** · **🟢 eD2K uploader present in released source**
- Status: 🟡 Active native release; stock interoperability needs verification
- Language/platform: Rust engine, CLI, and aMule-style Web UI
- Link: [ZiTAL/lphant-cli](https://github.com/ZiTAL/lphant-cli)
- Repo stats (GitHub, 2026-12-19):
  - `ZiTAL/lphant-cli` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `324b168e` (2026-12-18); latest release `v0.5.7` (2026-12-18); GitHub license
    signal GPL-2.0; head checks passed.
- Notes: This revival now ships a native Rust engine for eD2K, Kad, and BitTorrent. Earlier
         Mono/.NET hosting survives as lineage.
         [v0.5.7](https://github.com/ZiTAL/lphant-cli/releases/tag/v0.5.7) documents
         an upstream Kad search regression check. The tagged [eD2K upload
         source](https://github.com/ZiTAL/lphant-cli/blob/v0.5.7/engine/crates/ed2k/src/uploader.rs)
         provides participation evidence. The separate BitTorrent seeding results do
         not establish eD2K runtime upload behavior.

#### MyMule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Direct competitor/watchlist** · **🟢 Upload/share behavior documented**
- Status: 🟡 Active, released client requiring interoperability verification
- Language/platform: Go with embedded WebUI
- Link: [i234dev/MyMule](https://github.com/i234dev/MyMule)
- Repo stats (GitHub, 2026-12-19):
  - `i234dev/MyMule` (public): 16 stars, 2 forks, 0 open issues. `master` head
    `37e40ffa` (2026-12-13); latest release `v1.3.17` (2026-12-13); GitHub license
    signal GPL-3.0; head checks failed.
- Notes: The README describes native eD2K server and Kad support, downloads, upload/share
         behavior, credits, and optional Sonarr/Radarr automation. Runtime
         interoperability remains unverified.

#### FileCentipede

- Assessment: **🟡 Verification needed** · **🟢 Established** · **Released** · **Direct competitor/watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Released download manager; eD2K implementation coverage unverified
- Language/platform: Windows and Linux desktop download manager
- Link: [filecxx/FileCentipede](https://github.com/filecxx/FileCentipede)
- Repo stats (GitHub, 2026-12-19):
  - `filecxx/FileCentipede` (public): 10,963 stars, 685 forks, 163 open issues. `main`
    head `d329bd2f` (2026-12-09); latest release `2.9` (2026-10-23); no
    GitHub-detected license; no head check rollup visible.
- Notes: The project lists eD2K as one of its download protocols. Its README says required
         core libraries are commercially licensed and that the public repository
         cannot build the complete application. eD2K/Kad participation, including
         upload behavior, remains unknown.

#### eMuleMac

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Ecosystem watchlist** · **🟢 Documented uploads through aMule**
- Status: 🟡 Active macOS bundle; packaged runtime unverified
- Language/platform: macOS Intel and Apple Silicon, SwiftUI around amuled
- Link: [LorenzoMontorsi/eMuleMac](https://github.com/LorenzoMontorsi/eMuleMac)
- Repo stats (GitHub, 2026-12-19):
  - `LorenzoMontorsi/eMuleMac` (public): 0 stars, 0 forks, 0 open issues. `main` head
    `3dd5ce2f` (2026-12-08); latest release `v1.2.0` (2026-12-08); GitHub license
    signal GPL-2.0; no head check rollup visible.
- Notes: An eMule-inspired graphical shell bundles aMule's headless daemon for eD2K and Kad.
         The project documents search, uploads, categories, and statistics in the
         native shell. It is distinct from macMule, which wraps upstream Windows
         eMule with Wine.

#### MLDonkey (OCaml 5 fork)

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Active downstream source; runtime compatibility unverified
- Language/platform: OCaml daemon
- Link: [carlonluca/mldonkey](https://github.com/carlonluca/mldonkey)
- Repo stats (GitHub, 2026-12-19):
  - `carlonluca/mldonkey` (public): 17 stars, 3 forks, 3 open issues. `dev` head
    `43440b1e` (2026-12-04); no non-prerelease GitHub release; GitHub reports an
    unclassified license file; head checks passed.
- Notes: An active downstream port of MLDonkey to OCaml 5, tested by upstream with OCaml 5.5,
         with updates for newer Ubuntu and a separate modern control client. The
         historical ygrek MLDonkey upstream retains its own inventory entry. Current
         eD2K transfer and upload behavior of the fork are unverified.

#### avwarez eMule build/fork

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Active, substantial patch stack needing provenance review
- Language/platform: Windows C++/MFC with a CMake build and dependency patch
  orchestration
- Link: <https://github.com/avwarez/eMule-build> and
        <https://github.com/avwarez/eMule>
- Repo stats (GitHub, 2026-12-19):
  - `avwarez/eMule-build` (public): 4 stars, 0 forks, 0 open issues. `v0.72a` head
    `60a70a24` (2026-11-25); latest release `v0.72a-20261107-204742` (2026-11-07); no
    GitHub-detected license; head checks passed.
  - `avwarez/eMule` (public): 1 star, 1 fork, 0 open issues. `master` head `3747308c`
    (2026-10-11); no non-prerelease GitHub release; no GitHub-detected license; no
    head check rollup visible.
- Notes: Builds a public eMule fork and pinned dependencies through CMake and
         carries a large ordered patch series for modern C++, legacy Windows
         removal, libplum port mapping, firewall diagnostics, PowerShare,
         warnings, robustness fixes, language corrections, and temporary
         diagnostics. The submodule URL uses SSH and the build repository
         lacks a root README/license declaration, so verify reproducibility,
         source/license provenance, and runtime behavior before treating the
         release as another maintained eMule distribution.

#### ed2k-client (Python)

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Direct competitor/watchlist** · **🟢 Optional upload/share support documented**
- Status: 🟡 Active Python peer; interoperability unverified
- Language/platform: Python library and CLI
- Link: [akhmialeuski/ed2k-client](https://github.com/akhmialeuski/ed2k-client)
- Repo stats (GitHub, 2026-12-19):
  - `akhmialeuski/ed2k-client` (public): 1 star, 0 forks, 0 open issues. `main` head
    `b06ce684` (2026-11-08); no non-prerelease GitHub release; GitHub license signal
    GPL-3.0; head checks passed.
- Notes: The README describes eD2K server and Kad search, verified downloads, and optional
         sharing. The repository contains a share module and tests. It is separate
         from the older Python-eD2k integration.

#### rmule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Direct competitor/watchlist** · **🟢 Upload/share behavior documented**
- Status: 🟡 Active, early release
- Language/platform: Rust; terminal UI and headless CLI
- Link: <https://github.com/Lazark0x/rmule>
- Repo stats (GitHub, 2026-12-19):
  - `Lazark0x/rmule` (public): 0 stars, 0 forks, 0 open issues. `main` head `27e6f1d0`
    (2026-11-02); latest release `v0.3.0` (2026-11-02); GitHub license signal GPL-3.0;
    head checks failed.
- Notes: New library-first eD2K/Kad client with server login/search, Kad,
         peer transfer, shared-file registration, upload handling, persisted
         state, and a parity matrix tied to aMule source and captured bytes.
         Its current session follower sends the complete share set in one
         `OP_OFFERFILES` command rather than applying a stock or negotiated
         batch/pacing policy. Its README still records missing or intentionally
         omitted surfaces, including Kad notes and shared-directory browsing.
         Review actual publication scheduling and live behavior before
         treating it as a compatibility reference.

#### Kelpie

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Active, new engine requiring independent live verification
- Language/platform: Go engine process with a standard-library Python asyncio
  client
- Link: <https://github.com/XiaoYouChR/Kelpie>
- Repo stats (GitHub, 2026-12-19):
  - `XiaoYouChR/Kelpie` (public): 12 stars, 2 forks, 0 open issues. `main` head
    `c3c475a9` (2026-10-02); latest release `v0.2.0` (2026-10-02); GitHub license
    signal MIT; head checks passed.
- Notes: New download/upload engine descended from ideas in `goed2k` and the
         earlier `Python-eD2k` process boundary. Its source tree contains
         distinct server, Kad, peer, upload, obfuscation, AICH, secure-ident,
         NAT, disk, and fake-server components plus extensive Go/Python tests.
         The README claims LowID callbacks, SX2, UDP reask, secure
         identification, global server search, uploads, IPv6 peer exchange,
         and benchmarks against aMule and `goed2kd`. Development visible in
         the reviewed repository is concentrated on 2026-10-01/02, so those
         compatibility and performance claims remain project-authored until
         reproduced with independent traces.

#### AmuleD v2 Python

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Active development** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Active, broad claims without independent evidence
- Language/platform: Python 3.12 console client and daemon
- Link: <https://github.com/Methelina/AmuleD_v2_KAD-eD2k_Python>
- Repo stats (GitHub, 2026-12-19):
  - `Methelina/AmuleD_v2_KAD-eD2k_Python` (public): 0 stars, 0 forks, 0 open issues.
    `main` head `041b5cd7` (2026-09-29); no non-prerelease GitHub release; GitHub
    license signal Apache-2.0; no head check rollup visible.
- Notes: Independent clean-room claim with a substantial source and test tree
         covering server sessions, Kad search/publish, downloads, uploads,
         AICH, source exchange, secure identification, obfuscation, buddies,
         callbacks, NAT traversal, IP filtering, and persistent state. The
         README reports live KAD operations and a 46.7 MB multi-part download
         from eMuleAI, but the repository provides no CI result, signed
         release, or independently captured interoperability record. Treat
         its unusually broad `0.6.0` feature matrix as a verification target,
         not as protocol authority.

#### padMule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Direct competitor/watchlist** · **🟡 Full peer with optional policy-incompatible Leech Mode**

> 🟡 **Policy warning:** The documented optional Leech Mode conflicts with eMuleBB contribution policy.
- Status: 🟡 Active, experimental, agent-assisted
- Language/platform: Rust engine with native SwiftUI iPad app
- Link: <https://github.com/ajbufort/padMule>
- Repo stats (GitHub, 2026-12-19):
  - `ajbufort/padMule` (public): 3 stars, 0 forks, 0 open issues. `main` head
    `ce2d91b9` (2026-08-14); no non-prerelease GitHub release; GitHub license signal
    GPL-2.0; head checks passed.
- Notes: From-scratch iPad client with Rust protocol, file-format, Kad, engine,
         CLI, and UniFFI crates behind a native SwiftUI app. The repository
         explicitly documents coordinated Claude-agent development, treats
         eMule 0.50a as wire authority, vendors aMule 3.0.1 as a read-only
         runnable oracle, and carries differential-transfer scripts, fuzz
         targets, supply-chain checks, and claimed on-device evidence. It is a
         high-value clean-room interoperability and mobile-lifecycle reference,
         not yet an independently verified authority. Its optional Leech Mode
         and padMule-to-padMule enhancement channel conflict with eMuleBB policy;
         review those boundaries before borrowing behavior. The source license
         is described as GPL-2.0-or-later, while its own notice says some linked
         binary configurations convey under GPL-3.0-or-later.

#### HydraP2P

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Experimental** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Needs verification
- Language/platform: Unknown
- Link: Public discussion lead only
- Notes: Mentioned in 2026 I2P/eMule discussion as a beta project associated
         with Sharing-Devils and possible I2P-oriented evolution. No canonical
         source, binary, website, protocol scope, or license was confirmed in
         the 2026-09-30 search pass.

#### iMule

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Reference-only** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Historical, needs verification
- Language/platform: C++/I2P
- Link: Public mirrors
- Notes: Anonymous/I2P-oriented eMule lineage; verify canonical source before using as
         reference.

#### xMule/lMule

- Assessment: **🟡 Verification needed** · **❔ Unknown** · **Reference-only** · **Ecosystem watchlist** · **❔ Contribution mode not independently classified**
- Status: 🟡 Historical, needs verification
- Language/platform: Linux C++
- Link: SourceForge and mirrors
- Access attempted 2026-12-19: SourceForge returned HTTP 403 for the xMule
  and lMule project pages. Archive contents remain unverified.
- Notes: Pre-aMule Linux lineage; keep as research leads until canonical
         source/archive links are verified.

### Tier 4 — Stale or historical

#### eMuleBB

- Assessment: **🟣 Archive/reference** · **⚪ Niche** · **Stable** · **Workspace baseline** · **❔ Contribution mode not independently classified**
- Status: 🟣 Archived, stable Windows 0.7.x line
- Language/platform: Windows, C++/MFC
- Link: <https://github.com/emulebb/emulebb>
- Repo stats (GitHub, 2026-12-19):
  - `emulebb/emulebb` (archived): 43 stars, 2 forks, 0 open issues. `main` head
    `6950f5b9` (2026-12-11); latest release `emulebb-v0.7.3` (2026-07-05); no
    GitHub-detected license; head checks passed.
- Notes: Shipped Windows eMuleBB client with compatibility and release
         hardening. The MFC surface is frozen on the `0.7.x` maintenance line;
         active forward client work is in `emulebb-rust`.

#### Envy

- Assessment: **⚫ Stale/historical** · **🟡 Visible** · **Stale** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: ⚫ Stale, isolated 2026 build refresh
- Language/platform: Windows C++
- Link: <https://github.com/GetEnvy/Envy>
- Repo stats (GitHub, 2026-12-19):
  - `GetEnvy/Envy` (public): 54 stars, 13 forks, 11 open issues. `master` head
    `7737356f` (2026-08-07); latest release `4.0` (2020-01-22); no GitHub-detected
    license; no head check rollup visible.
- Notes: Shareaza-derived multi-network client. One build-oriented commit after
         a six-year gap is not enough evidence to classify the project as
         maintained.

#### p2p-overlord

- Assessment: **⚫ Stale/historical** · **❔ Unknown** · **Reference-only** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: ⚫ Historical, archived
- Language/platform: Rust/Node
- Link: <https://github.com/emulebb/p2p-overlord-agents> and
        <https://github.com/emulebb/p2p-overlord-be>
- Repo stats (GitHub, 2026-12-19):
  - `emulebb/p2p-overlord-agents` (archived): 0 stars, 0 forks, 0 open issues.
    `develop` head `5059a859` (2026-06-11); no non-prerelease GitHub release; no
    GitHub-detected license; head checks failed.
  - `emulebb/p2p-overlord-be` (archived): 0 stars, 0 forks, 0 open issues. `develop`
    head `38ab9ac9` (2026-06-11); no non-prerelease GitHub release; no GitHub-detected
    license; head checks passed.
- Notes: Retired separate headless/server-oriented product lineage. It is not
         part of the current eMuleBB portfolio; retain only for historical contract
         and architecture research.

#### MLDonkey

- Assessment: **⚫ Stale/historical** · **🟡 Visible** · **Stale** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: ⚫ Historical eDonkey/eMule-compatible multi-network daemon
- Language/platform: OCaml daemon
- Link: <https://github.com/ygrek/mldonkey>
- Repo stats (GitHub, 2026-12-19):
  - `ygrek/mldonkey` (public): 345 stars, 57 forks, 54 open issues. `master` head
    `0d446356` (2025-01-28); latest release `release-3-2-1` (2024-08-20); GitHub
    reports an unclassified license file; no head check rollup visible.
- Notes: Multi-network P2P daemon with eDonkey/eMule support; useful for headless
         daemon and controller ideas.

#### Hathi

- Assessment: **⚫ Stale/historical** · **⚪ Niche** · **Reference-only** · **Historical reference** · **🟢 Upload/share behavior documented**
- Status: ⚫ Historical
- Language/platform: C#/.NET
- Link: <https://github.com/lle0x/hathi>
- Repo stats (GitHub, 2026-12-19):
  - `lle0x/hathi` (public): 1 star, 0 forks, 1 open issue. `main` head `b87ce112`
    (2022-04-18); no non-prerelease GitHub release; GitHub license signal GPL-2.0; no
    head check rollup visible.
- Notes: Fork of lphant 1.0, described as an eDonkey2000 filesharing client.

#### Shareaza

- Assessment: **⚫ Stale/historical** · **🟡 Visible** · **Stale** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: ⚫ Stale
- Language/platform: Windows C++
- Link: <https://github.com/ivan386/Shareaza>
- Repo stats (GitHub, 2026-12-19):
  - `ivan386/Shareaza` (public): 128 stars, 57 forks, 9 open issues. `ipv6` head
    `0c2f2f56` (2019-08-07); no non-prerelease GitHub release; no GitHub-detected
    license; no head check rollup visible.
- Notes: Multi-network P2P client with eD2K support. Historical UX and protocol
         reference.

#### JMule

- Assessment: **⚫ Stale/historical** · **⚪ Niche** · **Reference-only** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: ⚫ Historical
- Language/platform: Java
- Link: <https://github.com/zhoushineyoung/jmule-mod>
- Repo stats (GitHub, 2026-12-19):
  - `zhoushineyoung/jmule-mod` (public): 2 stars, 3 forks, 0 open issues. `master`
    head `b6dac444` (2015-02-22); no non-prerelease GitHub release; no GitHub-detected
    license; no head check rollup visible.
- Notes: Java implementation lineage for eMule/eD2K protocol behavior.

#### Lphant

- Assessment: **⚫ Stale/historical** · **⚪ Niche** · **Reference-only** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: ⚫ Historical
- Language/platform: C#/.NET
- Link: <https://github.com/knocte/lphant>
- Repo stats (GitHub, 2026-12-19):
  - `knocte/lphant` (public): 26 stars, 6 forks, 0 open issues. `master` head
    `c16be388` (2012-05-19); no non-prerelease GitHub release; GitHub license signal
    GPL-2.0; no head check rollup visible.
- Notes: GPL-era lphant source mirror; useful for old client behavior comparisons.

#### eMule Plus

- Assessment: **🟣 Archive/reference** · **❔ Unknown** · **Reference-only** · **Historical reference** · **❔ Contribution mode not independently classified**
- Status: 🟣 Historical, archive-only
- Language/platform: Windows C++
- Link: Local archive evidence
- Notes: Independent eMule-derived client line. Keep source provenance notes in
         historical sections when used.

### Capability warning — Download-only clients

#### FluxDown

- Assessment: **🟢 Active/current** · **🟢 Established** · **Active development** · **Direct competitor/watchlist** · **🔴 Download-only; no upload contribution**

> 🔴 **Capability warning:** This implementation is explicitly download-only and does not upload or share. It is excluded from healthy-peer rankings.
- Status: 🟢 Active, popular download-only implementation
- Language/platform: Rust engine with desktop, Web, Android, and iOS clients
- Link: <https://github.com/zerx-lab/FluxDown>
- Repo stats (GitHub, 2026-12-19):
  - `zerx-lab/FluxDown` (public): 6,718 stars, 380 forks, 217 open issues. `main` head
    `abbe6a98` (2026-12-19); latest release `v0.6.14` (2026-12-11); GitHub license
    signal AGPL-3.0; head checks passed.
- Notes: Native Rust eD2K transfers use server and Kad source discovery, peer downloads,
         per-part MD4 verification, and resume. The current [upstream eD2K
         documentation](https://github.com/zerx-lab/FluxDown/blob/v0.6.14/website-v2/src/content/docs/en/protocols/ed2k.md)
         confirms the engine never uploads or shares files. The October review found
         that optional AICH link data was ignored.

#### fastdl

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Released** · **Direct competitor/watchlist** · **🔴 Download-only source path**
- Status: 🟡 Active download tool; upload behavior unverified by runtime
- Language/platform: Python CLI with Windows and Linux packages
- Link: [huvubb/fastdl](https://github.com/huvubb/fastdl)
- Repo stats (GitHub, 2026-12-19):
  - `huvubb/fastdl` (public): 1 star, 0 forks, 0 open issues. `main` head `91fe4366`
    (2026-12-19); latest release `v1.3.0` (2026-11-22); GitHub license signal MIT; no
    head check rollup visible.
- Notes: The v1.3.0 source implements native eD2K server source lookup, outbound peer
         requests, file verification, and resume. The reviewed tagged module lacks a
         listening uploader or share publisher. It also handles HTTP and FTP.

#### PanMule

- Assessment: **🟡 Verification needed** · **⚪ Niche** · **Experimental** · **Direct competitor/watchlist** · **🔴 Download-only; no upload contribution**
- Status: 🟡 Active native macOS downloader; upload and sharing absent
- Language/platform: Swift and SwiftUI on Intel and Apple Silicon macOS
- Link: [santiago-pan/pan-mule](https://github.com/santiago-pan/pan-mule)
- Repo stats (GitHub, 2026-12-19):
  - `santiago-pan/pan-mule` (public): 0 stars, 0 forks, 0 open issues. `master` head
    `cc9268c0` (2026-12-04); no non-prerelease GitHub release; GitHub license signal
    MIT; no head check rollup visible.
- Notes: The README documents eD2K server and Kad search, peer downloads, verified-part
         progress, and native link handling. It explicitly limits the app to search
         and downloads and excludes uploading and sharing. The source provides an
         Xcode build script.
