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

### Network group workflow acceptance

| Workflow | Required witness |
| --- | --- |
| Network | Surface native reachability, routes, NAT and guard/filter health. Distinguish known, stale and unavailable observations. Reach the corresponding phone operation without unrelated reads. |
| Servers | Browse, edit, remove and import saved servers. Connect and disconnect. Distinguish validation and connection outcomes from the saved server configuration. |
| Kad | Page node details and exercise supported lifecycle, bootstrap, import and firewall-check actions. Cover starting, disconnected and failed-bootstrap states with bounded refresh. |
| Categories | Create, edit and remove categories, including supported path, priority and policy controls. Show field and referenced-category conflicts in place. Verify updated choices in the queue. |
| Friends | Browse, add and remove friends. Cover duplicate and missing identities, confirmation, failed requests, and refresh with focus preserved. |

### Control group workflow acceptance

| Workflow | Required witness |
| --- | --- |
| Settings | Edit, validate, apply and reload typed settings. Exercise supported NAT, VPN and filter actions. Preserve drafts on read failure, distinguish effective and restart-pending values, and recover revision conflicts. |
| Diagnostics | Inspect health, including unknown writer health. Verify separate outcomes for bundle capture, graceful stop and deliberate crash on a disposable profile. Resolve the phone confirmation rule with the existing direct-control contract under [#226](RUST-FEAT-056.md) before changing it. |
| Logs | Read available logs and clear the authorized operations log with its existing confirmation. Handle stale or unavailable reads and verify the clear through a scoped refresh. |
