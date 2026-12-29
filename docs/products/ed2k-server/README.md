# ed2k-server

The workspace uses [andrey23127/ed2k-server](https://github.com/andrey23127/ed2k-server)
directly for deterministic local eD2K tests. Follow the
[workspace source and build rules](../../reference/WORKSPACE-OPERATIONS-POLICY.md#managed-repositories)
and [harness evidence requirements](../../reference/HARNESS-LIVE-POLICY.md#ownership-and-baselines).

## Product role

- **Rust server** provides a controlled counterpart for eD2K interoperability
  tests. Keep its source unchanged and place test controls in the harness.
- **Lugdunum:** a behavioral reference only. Observable wire behavior may
  inform clean-room tests; decompiled implementation code must not be copied.

Local live and parity campaigns use `ed2k-server` when they require a controlled
server. That selection does not make it a public production service or add it to
product release campaigns. The retired production-hardening program is
preserved in the history archive.

## Tracking

When server behavior changes, compare the upstream release and default branch
with the revision in the last verified build receipt. Review the matching
client behavior in official aMule and the stock eMule baseline. Follow the
[server interoperability policy](../emulebb-rust/reference/PROTOCOL-POLICY.md#server-interoperability)
for evidence and stock fallback.

- [Archived production-hardening context](../../history/INDEX.md)
- [Harness issues](https://github.com/emulebb/emulebb-build-tests/issues)
- [eMuleBB Roadmap](https://github.com/orgs/emulebb/projects/3)
- [Upstream server issues](https://github.com/andrey23127/ed2k-server/issues)
- [Upstream server releases](https://github.com/andrey23127/ed2k-server/releases)

Track eMuleBB test requirements in the owning repository. Report server defects
to the upstream project.
