---
id: RUST-CI-006
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/31
title: Refresh current-head stock parity evidence and reconcile docs
status: OPEN
priority: Major
category: ci
labels: [rust, ed2k, kad, parity, evidence, documentation]
milestone: rust-v0.1.0-beta.3
created: 2026-10-03
source: Stock compatibility review and retained parity evidence audit
---

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/31. This local document is retained as the durable engineering spec and evidence record.

# RUST-CI-006 - Refresh current-head stock parity evidence and reconcile docs

## Distribution Intake Acceptance

- [ ] Reconcile README, downloads, release scope and machine-readable platform
      claims with exact-source evidence. Distinguish compile, native smoke,
      public-network, appliance and minimum-OS proof; archive format is no proof.
- [ ] Use current official aMule for explicitly scoped comparative evidence and
      preserve the frozen stock eMule authority and stock wire rules.
      Do not claim overall security/performance superiority without measurement.
- [ ] Keep mandatory core parity closure distinct from the optional expansion
      boundary in [Release Scope](../../RELEASE-SCOPE.md#client-gate).

## Summary

Include the current Beta 3 stock repairs and bidirectional peer browsing from
[Release Scope](../../RELEASE-SCOPE.md#beta-increment-gate). Record the MFC,
stock eMule, and official aMule revisions, direction, packet, and operator
result for each applicable interoperability witness.

After the compatibility findings in this review are dispositioned, run one
authoritative campaign against MFC, stock eMule, and current official aMule
from a clean immutable Rust head and reconcile the documentation. The
existing broad parity campaign is tied to an older Rust revision, while later
targeted witnesses do not collectively replace a same-head full campaign.

This is a hard Client-gate item. Release-scope difference tables remain a
declared set, not a proven complete set, until this campaign passes.

## Current State

- Archived `RUST-CI-002` records the authoritative parity campaign against Rust
  revision `3a162136` and later targeted reconciliation evidence.
- The current Rust branch has advanced materially beyond that revision.
- Large-library, live, and targeted peer witnesses exist for later changes, but
  no single retained campaign reruns the complete stock/MFC/current-aMule matrix
  at the current immutable head.

### Retained native witnesses

Run `20261129T082011Z-emulebb-main-release-15732` passed native file metadata
and SX2 on Rust `bf4c24e9` with Build Tests `e2d920b4`. Both suites passed
downloads from the stock-derived eMule baseline `c547b7cf` and stable aMule
`02db0d7f`. The full combined campaign remains a separate acceptance requirement.

Two related witnesses passed on Rust `6cb3c52a` with Build Tests `46887297`.

| Suite | Result | Retained run |
| --- | --- | --- |
| Legacy offers | 200 and 150 records per connection across reconnect | `20261129T060913Z-emulebb-main-release-7680` |
| Buddy callback | Native Rust/MFC callback passed | `20261129T061410Z-emulebb-main-release-17180` |

## Why This Matters

Parity claims are only auditable when code revision, fixtures, clients, policy
omissions, results, and documentation agree. Stale green evidence can conceal a
regression; stale red prose can equally misrepresent completed behavior.

## Representative Sites

- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-tooling\docs\products\emulebb-rust\history\items\RUST-CI-002.md`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-tooling\docs\products\emulebb-rust\history\items\RUST-FEAT-033.md`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-tooling\docs\products\emulebb-rust\RELEASE-SCOPE.md`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-rust\policy\rust-client-omissions.toml`
- `EMULEBB_WORKSPACE_ROOT\repos\emulebb-build-tests`

## Intended Shape

- Select a clean immutable Rust commit only after the blocking compatibility
  items are fixed, explicitly accepted, or scoped with a policy disposition.
- Use the policy quickstart and persisted Python launchers in
  `emulebb-build-tests`; record Windows-to-WSL path/target translation when a
  WSL lane is used.
- Run the full deterministic server, peer-transfer, Kad, REST, VPN, and required
  live/soak matrix against the same revision and recorded reference-client
  builds.
- Publish one manifest mapping every claim to a result artifact, disposition,
  omission, or explicitly non-blocking observation.
- Reconcile active, release-scope, and archived summary prose so no superseded
  claim remains presented as current.

## Scope Constraints

- Do not mix results from unrecorded Rust commits into one claimed campaign.
- Excluded protocol capabilities remain exclusions; this item does not silently
  expand or shrink the frozen omissions registry.
- Public-network checks stay bounded, gentle, and secondary to deterministic
  fixtures.
- Store reports only below `EMULEBB_WORKSPACE_OUTPUT_ROOT`; commit summaries and
  stable references, not bulky/private run artifacts.

## Acceptance Criteria

- [ ] One clean immutable Rust revision is recorded with stock eMule and current
      aMule build identities, configuration, fixture versions, and environment.
- [ ] The full required ED2K server, peer transfer, Kad, REST, VPN, and soak/live
      matrix is rerun or has a documented, approved non-applicability reason.
- [ ] Every RUST-BUG-102..105 and RUST-CI-005 disposition is exercised by a
      deterministic or interop witness appropriate to its risk.
- [ ] The omissions registry and frozen parity matrix match the evidence with no
      hidden proprietary/default divergence.
- [x] Obsolete soak guidance is removed and current release documentation no
      longer contradicts the retained upload-admission evidence.
- [ ] The evidence manifest is reproducible through maintained Python entry
      points and passes cleanup/secret/privacy checks.

## Validation

- Execute the maintained `emulebb-build-tests` parity/soak entry points described
  by the workspace policy; do not substitute ad-hoc launch logic.
- Run repository tests and documentation/link/taxonomy/roadmap checks at the
  recorded commits.
- Manually audit the final manifest against every current parity-matrix row,
  omission, open compatibility item, and summary claim.

## Notes

This is a final evidence/reconciliation gate, not a substitute for fixing the
individual findings. Existing packed-stream bounds, malformed hashset handling,
compressed-part caps, and AICH trust coverage should remain explicit regression
checks in the refreshed campaign.

## Beta 3 Evidence Placement

Retain this item's required Windows/Linux candidate outcome. Other-platform
qualification proceeds in parallel. A static audit, elapsed process time,
or an old passing revision does not establish current-candidate readiness.

## Audit Reconciliation (2026-11-09)

The complete audit collection was reconciled against current source and
owning issues. The following are retained findings, corrected assumptions,
or required evidence for this owner; inspection does not replace runtime proof.

- `emulebb-rust-prompt_audit_findings_protocol_01.md` section 4.1 / 3 recorded the earlier browse refusal. [RUST-FEAT-148](RUST-FEAT-148.md) now owns bidirectional browsing and the no-view bit for Off. Current-head evidence must cover catalog replies and visibility changes.
- `emulebb-rust-prompt_audit_findings_protocol_01.md` section 4.2 (design): The sole connect-options producer supports and optionally requests crypto; no supported require-crypto setting exists. Do not implement a hypothetical feature to eliminate a dead future path.
- `emulebb-rust-prompt_audit_findings_protocol_01.md` section 9.1 / 10.3 (existing): Static audit is not candidate runtime proof. Reuse existing candidate certification and current-head evidence owners; other platforms are parallel and non-gating for the user's Beta 3 scope.
- `emulebb-rust-prompt_audit_findings_kad-routing-maint.md` section 4.2 (existing): The built-in fallback still exists. The existing SQLite routing/bootstrap item explicitly preserves built-in seeds and owns bootstrap provenance; scope reconciliation should record this headless operational choice.
- `emulebb-rust-prompt_audit_findings_rest-api.md` section evidence-gaps (existing): Route/auth/body/order and OpenAPI comparisons belong to existing certification/current-head evidence; audit inspection is not a pass.
- `emulebb-rust-prompt_audit_findings_diagnostics-privacy.md` section evidence-gap (existing): Owning harness/current-head evidence must distinguish raw local captures from scrubbed shared artifacts; coordinate with testing-harness report.
- `emulebb-rust-prompt_audit_findings_testing-harness.md` section kad-catalog-domains (existing): The catalog still lacks independently named bootstrap/three-way-HELLO/maintenance domains. Extend the existing parity-consolidation owner rather than open a second harness program.
- `emulebb-rust-prompt_audit_findings_testing-harness.md` section crypt-capability-regression (existing): requires_crypt_layer is still hardcoded to zero. Resolve the behavior claim with the protocol audit and stock authority before changing the bit; add the exact capability regression in the canonical parity slice.
- `emulebb-rust-prompt_audit_findings_product_direction.md` section delivery-focus (existing): Existing Client/Indexer/Arr sequencing already owns product focus. Beta increments may ship while the broader Client gate stays open; the user now selects Windows/Linux readiness, with other platform work parallel.
- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section A7-udp-verification (existing): Some firewall responder verification already has a 180-second TTL. Determine which aMule UDP verification state is meant before asserting a missing equivalent; prove the exact corresponding expiry transition.
- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section A8-direct-callback-publish (existing): The report requests verification of a specific capability combination, not a demonstrated defect. Add it to the existing source-publish parity slice against stock authority.
- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section A19-obfuscation (existing): RC4 speed changes require measurement under the existing hot-path owner. Obfuscated-server timeout/fallback is a protocol transition to verify through the parity catalog, not an automatic downgrade feature.
- `emulebb-rust-prompt_audit_findings_product_direction_amule_future_parity.md` section security-parser-freeze (existing): The applicable Kad freeze and decoder/downloader allocation assertions need concrete regressions under existing bounds/parity owners. The report incorrectly cites RUST-CI-032 as Kad flood work; current #258 owns dependency-aware early checks.

### Scoped Follow-up Acceptance

- [ ] Reconcile enabled peer browsing and Off with the omission registry and release scope under current-head evidence.
- [ ] Verify successful flat and directory replies, capability advertisement, and stock-shaped access denials.
- [ ] Document conservative supported posture during registry reconciliation.
- [ ] Revisit hello/login require bits only with an approved require-crypto setting.
- [ ] Retain exact revisions and artifacts for required Windows/Linux candidate workflows.
- [ ] Do not equate public-soak duration with deterministic parity.
- [ ] Document fallback ordering and seed review/refresh responsibility.
- [ ] Do not fabricate verified identities or retain import met bytes as durable state.
- [ ] Retain exact source revisions and bounded REST/OpenAPI witnesses before certification.
- [ ] Shared evidence omits operator-private values; raw captures never become public issue attachments by default.
- [ ] Add bounded catalog IDs and canonical deterministic owners for the three domains.
- [ ] Register the required causal evidence layers and immutable receipts.
- [ ] Unproven transitions remain explicitly incomplete.
- [ ] Verify supported/requested/required combinations against the accepted contract.
- [ ] A deterministic hello fixture pins the outcome.
- [ ] Candidate review uses the explicitly selected Beta 3 scope and immutable evidence.
- [ ] Later-phase implementation remains behind its gate.
- [ ] Do not treat all optional/design intake as mandatory Beta 3 implementation.
- [ ] Map the upstream state to the Rust owner.
- [ ] Test stale and mismatched verification without accepting unrelated packets.
- [ ] A controlled fixture proves whether and how the source is published.
- [ ] Record the exact source type and buddy/callback tags.
- [ ] Benchmark before adopting crypto-loop changes.
- [ ] Prove accepted retry/fallback semantics and avoid weakening required obfuscation.
- [ ] Map each reachable freeze/allocation path to its earliest bound.
- [ ] Test counted vectors, compressed data and block/part limits with finite resources.
- [ ] Do not use Rust memory safety or a closed body-limit issue as proof against OOM.

## Retained Public Issue Context

The following pre-intake context is retained for provenance. The release
placement and scope stated in this item govern current execution.

Priority: Major
Milestone: post-beta-compatibility

After the compatibility findings are dispositioned, rerun the full deterministic/server/peer/Kad/REST/VPN/soak matrix at one clean immutable Rust head against recorded stock eMule and current aMule builds. Reconcile the omissions registry, parity matrix, active docs, and stale upload-admission claim to the resulting manifest.


## Additional stock proof at the selected candidate

Include the approved bootstrap TCP advertisement, target-keyed restrictive search, live-grade routing referrals, winning server login metadata, and same-address SX2 requester exclusion. Run the relevant deterministic cases first through RUST-CI-031. Select the exact current stock, official aMule, and managed eD2K-server revisions for the consolidated proof.

## Extended stock and official aMule campaign

Qualify the current executable against stock eMule and current official
aMule. Retain reference build flags and digests, both peer roles where
applicable, and the observed packet and transfer outcomes. Include the
production Kad firewall-check key path, SecureIdent and credit accounting,
UDP reask after clear TCP, and stock legacy server offers. Register each
focused proof under [RUST-CI-031](RUST-CI-031.md).

Reconcile the [modern firewall receiver](RUST-BUG-208.md), the
[historical role inventory](https://github.com/emulebb/emulebb-rust/issues/478),
and the new audit items beginning with [Kad source addresses](RUST-BUG-244.md)
before choosing the immutable Rust head. Include native browse from
[RUST-FEAT-148](RUST-FEAT-148.md). Use stock for its modern EXT2 and HASHSET2
paths, and official aMule for classic fallback and its negotiated extensions.
Record placement for the post-Beta 3 items without making them Beta 3 gates.

## Phase 2 source selection for PX-02 through PX-04

Rust `7da3b9d280d43a17fd3cd924269f590696a56b5d` contains main commit
`615b6ecf0408f2166395d5149af05da4d5ec32ce`, whose complete Git tree matches
retained topic `a8c28b335bb3bfcf53a5a2595410fe5653a17db2`. Build Tests
`02e871c3f84d1e840b7f4e5aa430931fc3151299` contains
`1c7518b771d8447d29ce190b2c552ee0dd36857d`, whose tree matches retained topic
`0d6c629ae36c98b507f2567f101d447fa8dc55db`.
The retained changes are incorporated. Select exact current artifacts for
execution and preserve older receipts at their demonstrated source scope.

| Case and owner | First missing evidence |
| --- | --- |
| PX-02 · [AICH #250](RUST-BUG-166.md) | Match one solicited recovery proof to the same request and caller, verified repair and final part verification. Reuse the request-session and file-switch fixtures. Keep the applicable stock and official aMule witnesses distinct. |
| PX-03 · [SX2 #372](RUST-BUG-189.md) | Join independent wire decoding to the negotiated route, correlated callback and original-file verified transfer. Retain refusal and ordinary rejected-answer controls. |
| PX-04 · [Peer browse #376](RUST-FEAT-148.md) | Repeat the connected four-role stock and current official aMule campaign. Verify visibility, withdrawal, Unicode, bounded pagination and concurrent verified serving. Preserve the separate 100,000-row Rust capacity result. |

Use PX-01 to bind the native executables, topology and reference provenance
before capture. [RUST-CI-031](RUST-CI-031.md) owns deterministic case admission.
[CI-054](CI-054.md) owns native Windows campaign receipts. This item owns the
combined same-revision conclusion and retains the certification hold.

### Retained protocol audit source reconciliation

Rust `fc648818b7524fe9c960a719be82ba1ae60c82ed` contains main squash
`615b6ecf0408f2166395d5149af05da4d5ec32ce`. Its tree matches the retained
topic `a8c28b335bb3bfcf53a5a2595410fe5653a17db2` at
`9f06bc09f6b8adafaf6846ad4dfe719ac06c7909`. The nine commits below are
ancestors of that topic. This establishes source incorporation on the
selected branch. Qualify the remaining behavior against exact artifacts.

| Owning issue | Retained commit | Remaining witness |
| --- | --- | --- |
| [#466](https://github.com/emulebb/emulebb-rust/issues/466) | `3fe793f8` | Durable peer identity excludes placeholder hashes. |
| [#467](https://github.com/emulebb/emulebb-rust/issues/467) | `a263a8f3` | Correlated peer reask after a UDP source-port change. |
| [#469](https://github.com/emulebb/emulebb-rust/issues/469) | `719dcda1` | Download source provenance excludes placeholder hashes. |
| [#470](https://github.com/emulebb/emulebb-rust/issues/470) | `68413dcc` | Paced source walks preserve separate unknown-size and sized runs. |
| [#471](https://github.com/emulebb/emulebb-rust/issues/471) | `0f8484e9` | Server UDP poll cadence and response address binding. |
| [#473](https://github.com/emulebb/emulebb-rust/issues/473) | `0b78c29f` | Reuse the instrumentation in the coupled GNU [#351 workload](RUST-CI-052.md). |
| [#474](https://github.com/emulebb/emulebb-rust/issues/474) | `1b680d29` | Replay publisher observation restore across restart with bounded journal deltas. |
| [#476](RUST-BUG-242.md) | `dd4c091b` | Independent inbound search-opcode and sender-IP budgets, with port changes. |
| [#477](RUST-BUG-243.md) | `bb5fffa7` | Grade-specific contact lifetimes on successful refresh with stale-referral control. |

Windows Rust source tests passed on the clean `fc648818` head on 2026-12-06:
`cargo test --locked -p emulebb-kad-net --lib` passed all 102 tests and
`cargo test --locked -p emulebb-kad-routing --lib` passed all 66. The
mock UDP ingress fixture checks all three opcode budgets, a sender port
change, a second IP, and one aggregate `search_req` diagnostic. The routing
suite checks grade 2, 1 and 0 lifetimes of 60, 90 and 120 minutes, exact
expiry, and the accepted HELLO path for a previously probed contact.
The test executable SHA-256 values were
`35d618418abdc89e2c4a94a88f7faa12e8e48f46baddba9d044a93a69f1d727e`
and `0a7d86b7eb5771a3d924e12189da28d3a0625a1ea9490a9a4ef13963a563a670`,
respectively. Exact packaged daemon evidence and applicable harness catalog
admission remain open through [#164](RUST-CI-031.md).

### PX-01 reference readiness

The selected official aMule checkout is `f95b28756d01c0b592c4bc15759da1642eb7eb20`.
The managed server at `bce041e3f6fb15b6d692939391460987fc9bd047` contains the
verified current upstream `10c5ff6a561dc09e256ad3a170258b9a9739c6b6`. The
frozen stock and maintained MFC sources remain `c547b7cf` and `e8541504`.
The staged aMule and server receipts still identify earlier source revisions.
Refresh both with the maintained Builder before using them for native proof.

The executable digests and receipt identities are recorded in the workspace
output `reports/audit-consolidation/px01-reference-readback.json`. Bind the
stock and MFC digests to matching build evidence before accepting those
artifacts. The Builder readiness plan also requires staging the regular and
diagnostics Rust executables. This is source and artifact inventory evidence.

Builder `00eebfe` checks the local fork and upstream references and validates
the managed server receipt against the binary digest. The previous staged
server fails that check. The ordered queue can stage the managed server
before either native lane and requires the diagnostics flavor for both
SX2 and peer browse. REST replay still uses the regular artifact.

### Official aMule backlog review

The December 6 intake compared the published 3.2.0 release
(`0db738ed`) with official master `f95b28756`. It screened the 573
post-release commits, 26 open issues, 90 issues closed since release,
the official branch list and three open PR heads. The development branch
and the released binary remain separate interop witnesses.
[Released baseline](https://github.com/amule-org/amule/releases/tag/3.2.0) ·
[Development comparison](https://github.com/amule-org/amule/compare/3.2.0...f95b28756)

Use the same-build-path `amuled` and `amulecmd` from the selected
revision. Start a fresh isolated profile and prove authenticated status
and graceful shutdown before interpreting wire results. Record whether the
fixture provisioned credentials via native stdin or exercised explicit
legacy migration. [Current EC authentication](https://github.com/amule-org/amule/pull/2035) ·
[Stdin provisioning](https://github.com/amule-org/amule/pull/2531) ·
[One-shot command behavior](https://github.com/amule-org/amule/pull/2547)

Follow-up work lives with [rendezvous](RUST-CI-057.md), [UDP endpoint evidence](RUST-BUG-219.md),
[opt-in IPv6](RUST-FEAT-149.md), [deterministic fixtures](RUST-CI-031.md),
[watcher recovery](RUST-REF-010.md), [mixed-load serving](RUST-CI-052.md),
[upload measurements](RUST-REF-007.md), [phone Overview](RUST-FEAT-167.md) and
[Downloads route evidence](RUST-FEAT-169.md). Track the fork integration head
`ab483654` as development context for [aMule's NAT and IPv6 tracking issue](https://github.com/amule-org/amule/issues/1177).
The [draft capacity branch](https://github.com/amule-org/amule/pull/1870)
at `13cb57eb` supplies a measurement hypothesis under the mixed-load owner.

For open proposals, keep [HTTP(S) source mirrors](https://github.com/emulebb/emulebb-rust/issues/472)
at their existing opt-in scope. The upstream Magnet web-seed request is
broader. Treat the upstream metrics discussion as a reference for bounded
telemetry in the existing control plane. The desktop details draft belongs
to aMule's wx interface.
[Web seeds](https://github.com/amule-org/amule/issues/2557) ·
[Metrics discussion](https://github.com/amule-org/amule/issues/1662) ·
[Desktop draft](https://github.com/amule-org/amule/pull/2346)

#### December 8 source refresh

The official checkout fast-forwarded from `4fe0cfb8` to
[`aebaa92d`](https://github.com/amule-org/amule/tree/aebaa92d49eaeae85f4b435c352fd535ab2df633).
The managed server still contains upstream `10c5ff6a`. Native executable
receipts remain bound to the revisions that produced them.

- aMule now sorts download pages by completed bytes, effective priority,
  category and total sources. Rust currently pages by descending job ID.
  Use the upstream result as a design input for bounded queue ordering under
  [the REST contract owner](RUST-REF-027.md). Compare cursor behavior when
  priority and transfer counters move during paging.
  [aMule download sort](https://github.com/amule-org/amule/pull/2767)
- aMule exposes existing received and requested Kad Buddy and direct
  NAT-T counters in its statistics tree. Use the served and requested
  distinctions when comparing [the reference rendezvous fixture](RUST-CI-057.md).
  [aMule diagnostics](https://github.com/amule-org/amule/pull/2765)
- Its open dual-stack UDP change widens wildcard binds while preserving
  explicit addresses. Native IPv6 datagram handling is a later change.
  Keep this reference with [opt-in IPv6 discovery](RUST-FEAT-149.md).
  [aMule UDP socket PR](https://github.com/amule-org/amule/pull/2768)
- aMule merged its publisher-expiry change, which drops entries whose
  publisher list has become empty and covers reload. Rust's keyword cache currently expires
  individual publisher observations and can still restore a keyword row with
  no observations. Compare last-publisher expiry and SQLite reopen under
  [the Indexer owner](RUST-FEAT-002.md) before recording a parity outcome.
  [aMule keyword reload PR](https://github.com/amule-org/amule/pull/2771)
- aMule now rejects IPv6 literals in its IPv4 address field and explains
  when setting that field disables IPv6. Include both explicit-address
  and interface selection when comparing binding in
  [opt-in IPv6 discovery](RUST-FEAT-149.md).
  [aMule binding change](https://github.com/amule-org/amule/pull/2776)
- aMule now locks every writer to its desktop ED2KLinks handoff file.
  Use the concurrent link delivery case as a reference when reviewing
  [the Downloads route](RUST-FEAT-169.md).
  [aMule link handoff change](https://github.com/amule-org/amule/pull/2779)

## Exact-artifact protocol sign-off

Follow the source and deterministic intake in [RUST-CI-031](RUST-CI-031.md#protocol-review-qualification).
For the classic lane, prioritize usable Kad source admission and reordered
server UDP metadata. Then verify AICH with receiver-checked repaired bytes,
callback ownership with useful transfer, and bidirectional native browse
with explicit sharing visibility. Keep source comparisons, standalone
deterministic fixtures, native transfer and sustained work separate in
receipts. Use #71 for native Windows and #31 for the combined evidence.
[#250](https://github.com/emulebb/emulebb-rust/issues/250) · [#372](https://github.com/emulebb/emulebb-rust/issues/372) · [#376](https://github.com/emulebb/emulebb-rust/issues/376) · [#71](https://github.com/emulebb/emulebb-rust/issues/71) · [#31](https://github.com/emulebb/emulebb-rust/issues/31)
