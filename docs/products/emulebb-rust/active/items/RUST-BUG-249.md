---
id: RUST-BUG-249
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/502
title: Deliver peer file comments at stock upload startup
status: OPEN
priority: Minor
category: bug
labels: [rust, parallel-non-gating]
milestone: ""
created: 2026-12-07
source: Stock eMule and official aMule protocol reconciliation
---

> Workflow status is tracked in GitHub at https://github.com/emulebb/emulebb-rust/issues/502. Project #3 owns placement.

# RUST-BUG-249 - Deliver peer file comments at stock upload startup

Former local candidate WORK-0014. The source gap is present at Rust `d4247e1e`.

## Summary

Restore the stock upload-start opportunity to deliver a visible file's dirty rating or comment to a capable peer.

## Current State

Stock invokes SendCommentInfo from filename handling and upload startup and clears the dirty flag on an eligible emission attempt. The Rust standalone filename path emits a description and both STARTUPLOADREQ paths currently lack the stock comment step. [Stock dispatcher](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/ListenSocket.cpp#L465) · [Stock sender](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/UploadClient.cpp#L574) · [Rust listener](https://github.com/emulebb/emulebb-rust/blob/d4247e1ecb319124c3c05f3ecd11617f1bfd0a8a/crates/emulebb-ed2k/src/ed2k_tcp/listener/session.rs#L976) · [Rust upload handler](https://github.com/emulebb/emulebb-rust/blob/d4247e1ecb319124c3c05f3ecd11617f1bfd0a8a/crates/emulebb-ed2k/src/ed2k_tcp/peer_upload.rs#L316)

## Intended Shape

Share stock-style per-peer and current-file description state across standalone filename and upload-start events, including multipacket startup and both session directions.

## Acceptance Criteria

- [ ] A capable peer receives the current eligible nonempty description during upload startup when the description is dirty.
- [ ] A second equivalent request keeps the existing queue behavior and avoids repeating the description until the applicable file or comment state changes.
- [ ] Check negotiated capability, empty comments and ratings, and share visibility on both the standalone and multipacket routes.
- [ ] Verify the downloader retains the eligible description and proceeds through ordinary transfer. Include both local upload roles and a second eligible file on the same session.

## Validation

Add a source-pinned stock witness under #164. Keep peer comments distinct from the existing search metadata and rating filtering requirements. [Parity fixtures #164](https://github.com/emulebb/emulebb-rust/issues/164) · [Search metadata #29](https://github.com/emulebb/emulebb-rust/issues/29) · [Rating criteria #285](https://github.com/emulebb/emulebb-rust/issues/285)

### Phase 4 checkpoint

Rust `5a3fea50` applies one description state per peer session. A
successful file selection updates that state. Standalone filename replies
and upload startup emit an eligible changed rating or comment, with
repeat requests suppressed for the current file.

Seven focused Windows tests passed. They cover inbound and outbound
upload startup, multipacket selection of a second file, repeated
requests, and receiving a description during download. The independent
stock witness remains pending.
