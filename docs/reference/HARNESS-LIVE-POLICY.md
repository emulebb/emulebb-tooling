# Harness And Live Policy

Read the [Workspace Policy](../WORKSPACE-POLICY.md) first. This annex is
mandatory for harness code, baseline/tracing work, local live stacks,
public-network tests, soak/profile operation, VPN/bind behavior, and retained
live evidence.

## Ownership And Baselines

- `repos\emulebb-build-tests` owns shared test harness code and execution
  helpers. Repeatable live, UI, soak, profiling, monitoring, and evidence
  workflows are persisted Python scripts/modules; do not recreate them in
  PowerShell, batch, inline Python, or session scratchpads.
- Search existing `scripts` and `emule_test_harness` capabilities before adding
  a helper. Prefer an existing module, then extending the closest script, then a
  reusable module with a thin operator wrapper.
- `workspaces\workspace\app\emulebb-main` is the MFC diagnostics and parity
  worktree. Builder's `main` diagnostics variant selects it. Changes are limited
  to instrumentation, deterministic test controls, parity evidence and
  buildability required for the harness. Preserve product and protocol behavior.
- Stock eMule source and accepted protocol goldens remain the authority for wire
  and state-machine intent. `baseline/community-0.72a` is the frozen,
  seam-enabled executable stock lane. Its maintenance is limited to inert
  probes/adapters, narrow tracing, and required buildability fixes; normal
  runtime behavior, persistence, network behavior, and default control flow
  must not change.
- `tracing-harness/community-0.72a` is retired from active parity work. Do not
  add new runners, aliases, tests, or topology dependencies for it. Preserve
  historical work in Git and migrate or remove remaining consumers before the
  worktree is archived.
- For current-source interoperability tests, resolve and build the default
  branch tip of [official aMule](https://github.com/amule-org/amule).
  Qualify Rust against both `emulebb-main` and current aMule in the applicable
  cross-client transfer and parity scenarios. Keep explicitly stock eMule
  scenarios with their recorded authority.
- Use the same verified [official server build](WORKSPACE-OPERATIONS-POLICY.md#managed-repositories)
  across a campaign's eD2K scenarios. The [firewall recheck comparison](https://github.com/emulebb/emulebb-rust/issues/730#issuecomment-8311049684)
  adds a separate IPv4 loopback run against eNode-go. Confine the second
  server to the fixture, disable outside services and check the approved
  binary before launch. Report each server's revision, settings, cooldown,
  dial-back, advertised endpoint and verified transfer separately. Record
  any unavailable case. A scripted result cannot qualify a server.
  Kad-only scenarios leave the server out. Packet, state-machine,
  and client-compatibility adaptation belongs in the harness or a scripted
  fixture. Stock protocol-parity evidence requires upstream server behavior.
- Pin the resolved aMule and server revisions for the run. Verify build
  receipts against the selected source URLs and revisions, build target, and
  staged executable SHA-256 hashes. The server receipt must identify the
  same official repository and commit for both source and upstream. Record
  the verified revisions with the results. Missing, stale, or mismatched
  evidence cannot qualify a current-source run. Only explicit historical
  replay may use older receipts and the exact inputs they describe.
- Rust metadata schema helpers are internal, bounded, backup-first
  infrastructure for known persisted test/soak profiles. They are never an
  end-user migration or recovery path.

## Protocol-Parity Evidence

The harness has one mission: determine and improve emulebb Rust parity for the
supported eD2K and Kad scope through causally evidenced, reproducible tests. It
is not a general MFC test program, a soak framework that happens to compare
clients, or a collection of independent campaigns. emulebb Rust is the product
under test; MFC is the preferred observable runtime oracle; stock source and
accepted goldens define protocol intent; current official aMule is an independent
reference; and public traffic is a discovery input.

The harness maintains one machine-readable catalog of the supported variants
and state transitions. The catalog is the coverage authority. Each entry
identifies its starting state, stimulus, expected wire/state result, authority,
required evidence, deterministic runner, optional live runner, exact build
provenance, and current evidence status. Named campaigns are selections from
that catalog; runner lists, test counts, trace volume, and soak duration do not
create implicit scope or competing coverage and verdict models.

Use these evidence layers in order:

1. codec and transcript tests for packet, tag, boundary, malformed-input, and
   compatibility variants;
2. deterministic local state-machine tests with controlled time, faults, and
   exact ordered transitions;
3. deterministic local cross-client campaigns, with Rust versus MFC as the
   primary observable comparison, with stock eMule and current aMule as
   independent references where applicable; and
4. public-network persisted-profile soaks for discovery and rare-state
   collection only.

A public finding must be reduced to a deterministic regression whenever the
state can be reproduced locally. Public-network success cannot replace missing
deterministic coverage.

Verdicts have strict meanings:

- `parity`: the required transition occurred on both selected clients and all
  required, causally attributed evidence was recorded and compared;
- `divergence`: comparable causal evidence exists on both sides and establishes
  an actual mismatch;
- `evidence-incomplete`: an action or transition may have occurred, but required
  evidence is absent, ambiguous, dropped, malformed, or cannot be attributed;
- `not-observed`: the required action or transition did not occur; and
- `intentional-difference`: an approved supported-scope difference with its
  authority and rationale recorded in the catalog.

`evidence-incomplete` and `not-observed` never count as parity, divergence, or
green coverage. A campaign reports the exact covered/required count and each
non-covered catalog entry. Zero recorded divergences without covered entries is
not progress or protocol evidence. Harness progress is measured by covered
catalog entries and complete catalog groups, not by elapsed runtime, generated
artifacts, emitted events, process success, or raw test count.

Protocol-parity implementation proceeds as one bounded catalog slice at a
time. Before product, oracle, or harness code changes, the slice identifies the
exact catalog entries, deterministic stimulus, selected clients, protocol
authority, required causal joins, expected verdict, and validation gate. Work
outside that boundary is allowed only when it directly blocks the selected
slice; record the dependency, resolve the smallest sufficient blocker, and
return to the same slice. At any time, implementation work must either prove the
selected entries, remove a direct blocker to that proof, or consolidate an
existing test under its canonical owner. General diagnostics, orchestration,
storage, or soak work does not advance protocol coverage by itself.

A slice is complete only when its deterministic run produces an immutable
receipt, an independent registrar validates the receipt against exact build
provenance and required causal evidence, the catalog records only the proven
claims, and every changed repository passes its scoped green gate. Ad hoc
manual traffic and public-soak observations may identify the next slice but
cannot own a catalog verdict.

Before adding a runner or suite, map it to catalog entries and search the
existing harness. Every existing protocol test must ultimately be classified
as canonical coverage, a shared fixture/helper, a duplicate to remove, a
non-protocol product test, or historical material isolated from active Rust
parity campaigns. Use current report and test contracts. Keep any
previous-release fixtures isolated from current product behavior.

## Selected-Route Safety

The operator explicitly selects bounded public-network qualification on
Windows x64 and Linux x64 for Rust 0.1.2 and all subsequent releases,
including reruns after relevant fixes. No repeat approval is needed within
these limits.
Use the persisted harness with existing operator-approved routes and inputs,
fresh isolated profiles, empty shared roots, loopback REST, explicit traffic
and time limits, automatic teardown and local evidence. Verify approved
downloads by exact hash, size and SHA-256. If a prerequisite is missing,
report the affected lane and continue independent work. This selection
excludes persistent profiles and changes to VPN settings.

Public-network P2P routing is always explicit. Direct mode intentionally uses
the host route and makes no anonymity claim. Selecting VPN mode creates a P0
fail-closed invariant: if the tunnel is unavailable, the product must emit zero
public P2P data-plane traffic over the direct route while local control remains
separate. Never fall back silently from VPN to direct.

- Public tests contact real eD2K/Kad servers, peers, searches, bootstrap nodes,
  or discovered peers. Local live-stack tests use only deterministic
  workspace-owned services. Contact with public infrastructure reclassifies a
  local run as public.
- VPN profiles use `BindInterface` and `VpnGuardMode=Block`. Do not put an
  interface name in `BindAddr`. Address-bound direct profiles use `BindAddr`,
  leave `BindInterface` empty, and keep VPN Guard off.
- Empty `VpnGuardAllowedPublicIpCidrs` is valid for interface-only protection;
  configured CIDRs additionally validate public exit addresses.
- Public VPN campaigns take provider connect, allow-list, check, and restore
  hooks from operator-local configuration. VPN mode must prove tunnel-down
  blocks off-tunnel data before a VPN-safe claim can be made.
- Public profiles enable main P2P UPnP when the selected route supports it and
  record mapping/reachability evidence. The persisted native-Windows hide.me
  lane treats provider state as inherited operator state and remains read-only;
  it does not configure, repair, or bypass the provider.
- A full-tunnel host lane must prove split tunneling is disabled and must not
  call helpers that add application allow-list entries, excluded ranges, or
  other provider settings. Its local control planes use loopback while P2P
  remains bound through `BindInterface` with VPN Guard Block.
- `--lan-bind-addr` is the harness LAN input. Prepare control listener endpoints
  through persisted profile configuration.
- Use `192.0.2.x` for documented LAN examples and `127.0.0.1` for canonical
  loopback examples. Use `localhost` only for explicit DNS, URL parsing, UNC,
  or compatibility cases.

A direct Rust beta public test must be explicitly selected, use a fresh isolated
profile with empty shared roots, accept only operator-approved hashes with exact
size and SHA-256, bound traffic and runtime, tear down automatically, and retain
evidence. WSL and Windows REST control stay on loopback unless a selected
scenario explicitly tests LAN control.

An explicitly selected native-Windows Rust-versus-MFC protocol-parity campaign
may use a narrower operator-approved exception to that direct-test baseline. It
may share only roots listed in ignored operator-local inputs and may admit a
download by exact eD2K hash and size when a prior SHA-256 is unavailable. Both
clients must use fresh isolated profiles and output-root incoming directories,
must never open or execute the downloaded payloads, and must compute SHA-256
after completion and require cross-client equality. That equality proves parity
between the two completed payloads; it does not establish content provenance or
trust. The campaign must remain bounded, tear down automatically, retain exact
local-only evidence, and leave the ordinary direct Rust beta requirements above
unchanged for every other workflow.

An explicitly selected persisted-profile diagnostic soak is a separate
discovery lane, not a parity-certification or release-proof campaign. It may run
until explicitly stopped and may use operator-owned MFC and Rust profile roots
outside the workspace output root under the core policy exception, provided
all of the following remain true:

- profile paths come only from ignored local input or explicit runtime
  arguments and never enter tracked files;
- hide.me is already active in full-tunnel mode, split tunneling is off, both
  P2P planes use `BindInterface`, both clients use VPN Guard Block, and the
  harness fails before launch rather than changing provider settings;
- local REST control uses loopback and stays separate from the guarded public
  P2P data plane;
- a truly empty Rust profile may be imported once from the selected MFC
  profile, while a nonempty current-schema Rust profile is validated and reused
  without automatic reset or reimport;
- every temporary MFC profile override is backup-first and recoverable after
  normal stop, launch failure, or stale-manifest recovery;
- campaign manifests, summaries, archived diagnostic segments, and selected
  retained evidence stay below `EMULEBB_WORKSPACE_OUTPUT_ROOT`, while generic
  workspace cleanup never owns the external profiles; and
- diagnostic storage, monitoring history, and retained payloads are bounded by
  explicit byte, age, and free-space limits. Missing required families, parse
  failures, sequence gaps, or dropped records make evidence inconclusive or
  failed rather than successful parity.

Discoveries from this lane require a separate bounded, reproducible campaign
before they support a parity, certification, release, or VPN-safety claim.

Never put real media titles or live search terms in tracked harness code, docs,
or tests. Retained local-only diagnostic evidence is intentionally unredacted
and may contain exact titles, terms, hashes, addresses, paths, identifiers, and
packet payloads. Never publish, upload, commit, or attach those artifacts to a
  public issue or pull request.

## Persisted Rust Soak Workflow

Do not inspect or recreate launch logic first. From
`repos\emulebb-build-tests`, use:

```powershell
python scripts\start-rust-soak-profile.py --describe
python scripts\start-rust-soak-profile.py --seconds 86400
python scripts\rust-soak-control.py profile-status --include-vpn-status
python scripts\rust-soak-control.py stop-profile-launch
```

`--describe` is authoritative for the profile, staged executable, REST binding,
VPN configuration, bootstrap counts, launch command, and stop command. Required
environment variables must already be valid; never repair them inline.

## Evidence And Path Capability

- Choose evidence by changed surface. Protocol-adjacent work needs the
  appropriate baseline, golden, tracing, live-diff, or capture proof. Hosted CI
  does not replace local release proof.
- Use the workspace evidence-retention policy before pruning generated test,
  diagnostic, profile, or campaign artifacts.
- Only the active eMuleBB product under test may be treated as Windows
  long-path capable. Community clients, tracing/baseline trees, and aMule remain
  short-path unless their own implementations gain and prove support.
- Mixed-client suites keep profiles, incoming/temp directories, and libraries
  on short paths, preferably a throwaway VHD drive-letter root. Deep or
  folder-mounted VHD scenarios are eMuleBB-only and must not launch aMule or the
  community harness against those paths.

Static enforcement includes the shared `test_live_bind_policy_static.py` gate;
workspace output and environment assignment remain covered by the
`output-root` and `emulebb-env-override` audits.
