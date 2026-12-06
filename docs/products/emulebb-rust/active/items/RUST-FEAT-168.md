---
id: RUST-FEAT-168
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/496
title: Complete network and administrative operations in the phone WebUI
status: OPEN
priority: Major
category: feature
labels: [rust, enhancement]
milestone: ""
created: 2026-12-06
source: Phone WebUI audit MOB-08 and WORK-0026
---

# RUST-FEAT-168 - Complete network and administrative operations in the phone WebUI

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/496.
> Project #3 owns placement.

Deliver within the phone layout under More after the
[Overview and sharing batch](RUST-FEAT-167.md). Reuse the native client,
authorization, validation and command semantics from desktop.

## Acceptance

- Deliver Network, Servers, Kad, Categories and Friends first. Then deliver
  Settings, Diagnostics and Logs. Cover the supported commands on both
  layouts, with typed errors, retry, confirmation and authorization continuity.
- Preserve a Settings draft across unrelated read failures and use native
  revision conflict handling. Keep diagnostic bundle creation, graceful
  shutdown and deliberate diagnostic crashes distinct. Exercise destructive
  controls only with a disposable profile.
- Limit polling and log reads to the active view. Check stale observations,
  partial connectivity, navigation and session cancellation. Verify deep links,
  history, rotation, long labels, soft keyboard, focus and scrolling at 320
  and 390 CSS pixels.
- Retain exact packaged Chromium and mobile WebKit coverage and physical iOS
  Safari and Android Chrome evidence for each group. Link physical device and
  APK handoff evidence under [#226](RUST-FEAT-056.md) and shared contract evidence
  under [#432](RUST-REF-027.md).
