---
description: Set up the eMuleBB Rust daemon for unattended eD2K and Kad downloads, long-running sharing, and large libraries. Find packages, WebUI help, and API guides.
---

# eMuleBB Rust Documentation

<div class="docs-hero" markdown="1">
<p class="docs-eyebrow">eMuleBB Rust</p>

## The universal eMule daemon

Keep eD2K and Kad downloads running and large libraries available for sharing
while you are away. Run the daemon on a supported system, from an Android
phone or NAS to a Linux server, and manage it through the WebUI or
authenticated REST API.

[Download](https://emulebb.org/downloads/){ .md-button .md-button--primary }
[First launch](products/emulebb-rust/reference/GUIDE-GETTING-STARTED.md){ .md-button }
[Compare clients](reference/ED2K-PROJECT-INVENTORY.md){ .md-button }

</div>

## Use the daemon

- [Downloads and platforms](products/emulebb-rust/reference/GUIDE-DOWNLOADS-PLATFORMS.md)
  covers native packages, the signed Android APK, and containers.
- [Quick Help](HELP.md) takes you to network setup, sharing, profile import,
  and troubleshooting.
- [REST API guide](products/emulebb-rust/api/GUIDE-API-CONSUMERS.md) covers authentication,
  requests, and events.

Choose the latest numbered Stable release for regular use. Dated Nightly
prereleases on the same page are available for testing.

## Built to run unattended

The daemon limits concurrent file work and pages large library lists while
hashing and transfers continue. Linux stress tests exercised **50,000 shared
files at 512 MiB** and **100,000 at 1 GiB**. Both ran with one CPU, no swap, and
100,000 retained download jobs. The runs verified a transfer, exercised Kad,
and restored state after restart.
[Stress-test results](https://github.com/emulebb/emulebb-rust/issues/351)

[GitHub Actions](https://github.com/emulebb/emulebb-rust/actions) builds and
tests release packages. GitHub Releases provides package checksums and
software bills of materials (SBOMs) where available.
[Dependabot](https://github.com/emulebb/emulebb-rust/blob/main/.github/dependabot.yml)
proposes dependency updates, and CI and CodeQL check changes.

## Engineering and archive

[Contribute](products/emulebb-rust/reference/GUIDE-CONTRIBUTING.md),
[follow the Rust roadmap](https://github.com/orgs/emulebb/projects/3),
or start with the [Workspace Policy](WORKSPACE-POLICY.md) and
[Agent Checklist](reference/AGENT-CHECKLIST.md). Earlier MFC releases and
manuals are in the [Archive](history/INDEX.md).
