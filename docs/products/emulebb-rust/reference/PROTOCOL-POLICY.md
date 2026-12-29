# emulebb-rust Protocol Policy

This task-routed annex applies only to eD2K or Kad wire behavior, packets, tags,
capabilities, network identity, protocol state machines, or interoperability.

- Preserve stock/community eMule authority for eD2K and Kad wire behavior,
  packet and tag shapes, opcodes, interoperability state machines, advertised
  capabilities, and network identity.
- Maintained eMuleBB MFC may define an explicitly recorded non-wire operational
  or I/O outcome. See [Reference clients](#reference-clients) for aMule-led
  extension work.
- Rust-native optimizations may change internal scheduling, concurrency,
  buffering, batching, or observability only when supported stock interactions
  retain their required external semantics.
- Broadband-oriented async I/O is the baseline, not a compatibility toggle.
  The current eD2K and Kad data plane is IPv4-only. Future opt-in peer TCP
  over IPv6 follows the aMule and eD2K-server negotiated source path.
  [RUST-FEAT-149](https://github.com/emulebb/emulebb-rust/issues/377)
- Source Exchange is intentionally SX2-only. Absent `OP_REQUESTSOURCES` and
  `OP_ANSWERSOURCES` live paths are not regressions.
- Preserve supported variants while [the historical inventory](https://github.com/emulebb/emulebb-rust/issues/478)
  records send, receive, reply, and ignore roles. [Legacy Kad firewall fallback](https://github.com/emulebb/emulebb-rust/issues/468)
  is a separate requester follow-up.
- Peer chat/captcha, peer preview, and the stricter stock LAN-mode Kad
  flood distinction remain approved permanent omissions. Do not reopen them as
  incidental parity work.
- The Kad flood-limiter exemption assumes LAN and loopback sources are trusted
  for this limiter, including on a LAN or NAS deployment.
- A default-on negotiated extension requires an explicit registry contract.
  `offerfiles-v1` remains in the Client gate until deterministic negotiation,
  malformed/rejected input, reconnect reset, stock fallback, current-aMule,
  stock eMule, and scale evidence passes.
- Protocol-adjacent changes require parity evidence through appropriate
  goldens, community baselines, tracing, live diffs, or packet captures.
- Peer HELLO and HELLOANSWER use the eMule 0.72a numeric version in both wire
  identity modes. The default adds an `emulebb-rust-<build-version>` mod tag.
  Stock mode omits the mod tag. Both modes send the configured nickname
  and use the same capabilities, user hash, secure identification and
  credits.

## Reference clients

Use [stock eMule v0.72a](../../../reference/WORKSPACE-OPERATIONS-POLICY.md#managed-repositories)
and accepted goldens to decide what unextended peers must see. The frozen
community build makes those exchanges observable. Preserve the reviewed
omissions and extension contracts in the Rust policy registries.

Official aMule is the primary compatibility and direction reference for
shared extensions. Follow its negotiation, route semantics, fallback and
operational lessons where they fit the Rust Client scope. Stock/community
eMule remains authoritative for stock wire behavior. Rust owns its internal
implementation and its headless product scope.

Review upstream when starting or resuming shared protocol work and when
prioritizing the Rust interoperability backlog. At each review, compare the
latest aMule release with the official default branch. If the owning Rust
item records a prior review revision, also inspect what landed since then.
Check related GitHub issues, feature proposals, and open or recently merged
pull requests. Review relevant unreleased branch and fork PR heads, including
draft work where it could affect a shared protocol. Record actionable changes
in the owning Rust item with the upstream link, exact revision when available,
release status and missing proof. Keep feature-branch observations distinct
from released interoperation. The
[workspace operations policy](../../../reference/WORKSPACE-OPERATIONS-POLICY.md)
owns the clean fast-forward cadence and build pin.
[Official releases](https://github.com/amule-org/amule/releases) ·
[Issues](https://github.com/amule-org/amule/issues) ·
[Pull requests](https://github.com/amule-org/amule/pulls)

### Server interoperability

For a change involving a server, review the matching side of the exchange in
[andrey23127/ed2k-server](https://github.com/andrey23127/ed2k-server).
Compare its latest release, default branch and the last tested revision.
Check relevant changes to login, capability flags, search, source replies,
callbacks and reconnects. Record the affected interaction and the exact
client and server revisions in the owning issue or test evidence. Distinguish
an upstream proposal, a merged change and a behavior verified in a run.
Leave the server out of Kad-only tests.

For example, when aMule changes how it sends search size limits, check what
the server advertises, which request each peer sends, and how the server
interprets it. Test stock fallback and the negotiated path separately.
Verify that a reconnect clears the prior negotiation. A passing server test
alone cannot establish stock client parity.

Keep fixtures and test controls in the [shared harness](../../../reference/HARNESS-LIVE-POLICY.md#ownership-and-baselines).
Use one verified server build throughout a campaign. Rebuild any stale
counterpart before claiming current-source compatibility.

### Additional references

Use eMuleAI as a soft reference for specific techniques or corroboration.
Check the age and relevance of its evidence and confirm protocol behavior
against the applicable stock or aMule reference. Consult eMule Qt selectively
for shared eD2K and Kad interoperability. Keep the Rust roadmap centered on
its headless daemon scope, with broader application features and private
protocol extensions outside that scope.

For pinned classic declarations, comparator roles and qualification
references, see [Stock eD2K and Kad wire coverage](PROTOCOL-WIRE-COVERAGE.md).
