---
id: RUST-CI-046
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/305
title: Complete coordinated public presence and release download guidance
status: OPEN
priority: Major
category: ci
labels: []
milestone: post-beta-follow-ups
created: 2026-11-10
source: Operator-approved public-presence refresh
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/305. GitHub Project #3 owns placement; this document owns the durable specification.

# RUST-CI-046 - Complete coordinated public presence and release download guidance

## Outcome

Give users and developers clear routes to the universal eMule daemon across the
website, organization profile, Rust README, and canonical product guides.
Lead with eD2K/Kad, browser control, authenticated REST, and long-running sharing.
Keep the MFC reference secondary. Use dated nightly builds as the public beta
download path and link to the platform guide for package qualification.

## Acceptance and ownership

- Tooling owns the [public presence contract](../../../../reference/PUBLIC-PRESENCE-CONTRACT.md)
  and Rust owns its repository README and release asset descriptions.
  Pages and the organization profile consume the shared contract.
- Keep Use and Develop routes clear, preserve evergreen translations and the
  existing MFC installer endpoint, and use approved proposal-5 branding.
- Derive download tables from actual candidate assets and keep each platform
  claim tied to its qualification evidence. Use the
  [platform guide](../../reference/GUIDE-DOWNLOADS-PLATFORMS.md) for Android APK,
  native shell archives, and their distinct evidence.
- Validate contract, rendering, links, locales, and documentation before
  integration. Publish through the existing workflows after approval, then
  verify the website, organization profile, and Rust repository page before
  closing [#305](https://github.com/emulebb/emulebb-rust/issues/305).

## Retained evidence

[The 2026-11-10 nightly run](https://github.com/emulebb/emulebb-rust/actions/runs/42761216405/attempts/2)
published 81 assets from `78f74541ad9985ccc5cfe6987e1c2e3b41134249`. This
historical baseline covered native packages, musl, OCI and Android shell asset
publication. APK and later package evidence belongs to the respective nightly
and platform guide.

The remaining social-preview update needs a maintainer repository settings
action. Source PRs have landed and the public preview still resolves to the
previous image. Resume when a maintainer is ready to apply and verify the
approved asset. [Setting evidence](https://github.com/emulebb/emulebb-rust/issues/305#issuecomment-6797146069)
