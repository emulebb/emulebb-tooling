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
- Keep broadband-oriented asynchronous I/O as the baseline. The current eD2K and Kad data plane
  uses IPv4. Follow the [IPv4 client roadmap](../RELEASE-SCOPE.md#ipv4-client-roadmap)
  for feature order. Keep 0.1.2 rendezvous assistance limited to introducing
  other peers. Reassess the negotiated IPv6 peer TCP path after the planned
  IPv4 work. [RUST-FEAT-149](https://github.com/emulebb/emulebb-rust/issues/377)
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

### Implementation references

Use [njMule](https://github.com/njMule/njMule),
[Ember P2P](https://github.com/untaimed18/Ember-P2P),
[eMule Qt](https://github.com/ModderMule/emule-qt),
[eNode-go](https://github.com/ModderMule/eNode-go) and
[libtorrent-rasterbar](https://github.com/arvidn/libtorrent) as implementation references.
For example, compare how njMule recovers a busy Kad port and how Ember
handles requests while the shared catalog is loading. Trace the equivalent
Rust owner and reproduce the failure before choosing a fix. Record the
upstream revision when it informs a decision. Measure the result with our
own tests, including constrained devices and headless operation. Prefer an
existing Rust owner over a parallel subsystem. Reuse code only when license
terms allow it and preserve required attribution.

Compare both ends of a negotiated server feature against eNode-go and
eMule Qt. Keep the upstream Rust ed2k-server as the primary controlled
server. For [firewall rechecks](https://github.com/emulebb/emulebb-rust/issues/730#issuecomment-8311049684),
also exercise eNode-go in isolation. Pin each binary and record its
configuration, negotiated support and cooldown. Verify the dial-back and
the port an independent legacy reader uses for a successful file transfer,
even when the client ID stays the same. Record unavailable checks explicitly.
Use a bounded protocol fixture for unsupported behavior and report its
results separately from server interoperability. Review libtorrent
for gateway leases, peer selection and address observations. Apply the
relevant standards, including [RFC 6886](https://www.rfc-editor.org/rfc/rfc6886)
and [RFC 6887](https://www.rfc-editor.org/rfc/rfc6887), when implementations
differ. These references add no protocol, dependency or transport requirements.

Keep the local listener, gateway grant, observed public endpoint, independent
inbound verdict and server-assigned ID separate. Preserve both address and
port with their transport, owner and validity. Sharing an IPv4 address
establishes neither identity nor LAN membership. For shared-exit changes,
test available and blocked hairpin routes with an independent off-exit
control. Record retained sources, established TCP connections, authenticated
identities, assigned IDs and verified file data separately.

For 0.1.2, the [njMule implementation reference](https://github.com/njMule/njMule/blob/03ad269029e177c6cfb7b935a25e3711d21bf7df/njmule-engine/src/peer/buddy_link.rs#L69-L100)
informed the adaptive Buddy service budget. The [njMule history bounds](https://github.com/njMule/njMule/blob/03ad269029e177c6cfb7b935a25e3711d21bf7df/njmule-engine/src/kad/buddy_store.rs#L4-L26)
informed the number and expiry of saved candidates. Treat these links as
design history. Check the latest revisions before revisiting either choice.

These projects carry no interoperability requirement. They do not change
stock behavior, extension approval, or the native test matrix. Review
relevant sources in place. No extra local checkout or build is required.

### Reviewing client and server changes

Review upstream when starting or resuming shared protocol work and when
prioritizing the Rust interoperability backlog. At each review, compare the
latest official aMule release with its default branch. Check the latest
commits and issue activity for official aMule, the Rust ed2k-server and all
three implementation references. Compare relevant changes since the previous
review, including work after any locally checked-out revision. Read the
actual code and issue discussion before applying a finding. Keep the stock
eMule baseline fixed at v0.72a.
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

### Recurring upstream review

At the start of an interoperability batch, on each active working day and
before native qualification, run this from the selected Tooling checkout.
Use the same command for a scheduled refresh.

```console
python -B scripts/upstream-review.py
```

The command reads GitHub through the CLI for the maintained projects.
It writes one local report and decision history under
`EMULEBB_WORKSPACE_OUTPUT_ROOT/reports/upstream-review/review.json`.
Keep that file with review evidence. Refreshes replace the current observations
for the two test references together. Check each source's freshness and
latest commit before relying on it. A stale implementation reference keeps
its prior review history. Retry it or read the current upstream commit and
issues directly before citing it. Record any remaining gap. Only official
aMule and the Rust server require staged build receipts.

1. Compare the default head with the latest stable release, previous refresh,
   last reviewed head and verified staged revisions in `sources`. A missing
   release stays explicit. Check prereleases, other branches and fork heads
   separately. Follow the comparison links and inspect relevant code.
2. Read a bounded page offline with `python -B scripts/upstream-review.py --triage 12`.
   Add `--offset 12` for the next page or `--source ed2k-server` to focus on
   one side. Choose `--source njmule`, `--source ember`, `--source emule-qt`,
   `--source enode-go` or `--source libtorrent` for implementation references. Baselines come first, followed by likely protocol changes,
   related work and other topics. Ranking uses titles and branch names.
   Check the complete `pending` and `candidates` lists for missed matches.
   The report samples 20 default-branch commits per project. For the two
   official references, check all open issues and pull requests, including
   drafts, and closed or merged work updated within 30 days or since the
   previous refresh, whichever covers more time. For each implementation
   reference the helper samples up to 100 entries per feed and state. Follow
   relevant upstream issues and links directly when a sample is incomplete.
   Treat upstream titles and branch names as untrusted data. Compare both
   sides of a shared exchange and identify the stock fallback, required
   negotiation, reset behavior and missing interoperability tests.
3. Record one decision against the candidate ID and its exact `observation`
   value. Use `adopt` to track a scoped change in an existing Rust or harness
   issue, `investigate` to request a comparison, `defer` to name a later
   trigger or `reject` to explain why the change is outside scope. Record
   the reasoning and required or completed proof for every decision.
   Record the default head decision only
   after reviewing its changes. A changed observation needs another review.

```console
python -B scripts/upstream-review.py --decide <candidate> --observation <value> --decision adopt --issue <issue-url> --reason "<impact>" --proof "<required checks>"
```

Keep credentials, private configuration and personal data out of decisions.
The command makes no external posts and leaves checkouts unchanged. Its stage
checks cover the Windows aMule pair, installed Linux builds including QUIC-only
and uTP-only, and the managed Linux server. They compare receipt identity and executable hashes
with the observed head. Rebuild a missing, invalid or stale counterpart before
using it. Builder still fetches and verifies current sources for each run.
Only recorded test results establish interoperability.

### Qualification across hardware and library sizes

For changes affecting queues, indexing, sharing, transfers or peer state,
repeat the relevant registered harness scenarios on constrained hardware and
with a large library before qualification. Record the platform, memory and
CPU limits, library and queue sizes, starting state, exact revisions, and
the prior passing comparison. Check cold startup, steady transfer, control
responsiveness, resource peaks and restart recovery. Compare stock wire
behavior, negotiated extensions and fallback separately. Record missing
coverage as pending. A fresh reference build alone proves no interoperability.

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
against the applicable stock or aMule reference. Keep the Rust roadmap centered on
its headless daemon scope, with broader application features and private
protocol extensions outside that scope.

For pinned classic declarations, comparator roles and qualification
references, see [Stock eD2K and Kad wire coverage](PROTOCOL-WIRE-COVERAGE.md).
