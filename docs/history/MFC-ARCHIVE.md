---
search:
  exclude: true
description: Archived eMuleBB MFC Windows releases, frozen documentation, and compatibility references.
---

# eMuleBB MFC Archive

eMuleBB MFC is the archived Windows desktop client. Its last published line is
`0.7.3`. Current development and downloads are under
[eMuleBB Rust](../products/emulebb-rust/README.md).

- [Source](https://github.com/emulebb/emulebb),
  [GitHub Releases](https://github.com/emulebb/emulebb/releases),
  [0.7.3 release notes](releases/0.7.3/RELEASE-0.7.3-NOTES.md),
  [changelog](releases/0.7.3/RELEASE-0.7.3-STABLE-CHANGELOG.md),
  and [release proof](releases/0.7.3/RELEASE-0.7.3-PROOF-SUMMARY.md).
- [Frozen OpenAPI](../products/emulebb-mfc/api/REST-API-OPENAPI.yaml) and its
  [legacy download URL](../rest/REST-API-OPENAPI.yaml).
- [Windows manual](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-EMULEBB.md),
  [setup](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-SETUP.md),
  [historical stack integration](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-STACK-INTEGRATIONS.md),
  [downloads and search](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-DOWNLOADS-SEARCH.md),
  [network](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-NETWORK.md),
  [sharing](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-SHARING.md),
  [controllers](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-CONTROLLERS-REST.md),
  [troubleshooting](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/reference/GUIDE-TROUBLESHOOTING.md),
  and [legacy REST contract guide](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/rest/REST-API-CONTRACT.md).
- [Legacy issue catalog](LEGACY-ITEM-CATALOG.md) and
  [MFC GitHub issues](https://github.com/emulebb/emulebb/issues).

The [MFC agent policy](../products/emulebb-mfc/reference/AGENT-POLICY.md) covers the use of this client
for diagnostics and Rust compatibility testing.

Historical compatibility references include the
[frozen surfaces](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/active/FROZEN-SURFACES.md) and the
[0.7.3 controller matrix](https://github.com/emulebb/emulebb-tooling/blob/225a01b339f7a4c781365ba92a4243064b66e33f/docs/active/CONTROLLER-SURFACE-MATRIX.md).

## REST Contract Lineage

<a id="decision"></a>
<a id="emulebb-mfc-contract"></a>
<a id="rust-contract"></a>
<a id="controller-direction"></a>
<a id="conformance"></a>
<a id="migration-notes"></a>

The [original contract separation decision](https://github.com/emulebb/emulebb-tooling/blob/670ac5b420d184914681e6847fd526311db2c9bd/docs/active/API-V1-COMPATIBILITY.md)
records why MFC 0.7.3 and Rust have separate REST contracts. The old download
URL still serves the frozen MFC contract for existing MFC tools. For current
Rust development, see the [native API and UI policy](../products/emulebb-rust/reference/API-UI-POLICY.md).
