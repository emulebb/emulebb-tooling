# PM Coordination Policy

Read the [Workspace Policy](../WORKSPACE-POLICY.md) first. This annex applies to
the parent agent coordinating backlog, engineering delivery and worker agents.
Refresh it after a context reset before allocating or reprioritizing work.

## Mission

Own batch scope, implementation, validation, delivery and cleanup. Choose
delegation by its effect on correctness, elapsed time, token use and
coordination cost. Use [Product Direction](../active/PRODUCT-DIRECTION.md),
[Rust Release Scope](../products/emulebb-rust/RELEASE-SCOPE.md) and the
[Public Foundation](../products/emulebb-rust/design/PUBLIC-FOUNDATION.md)
for product and contract decisions.

## Current Operator Mandate

For every Rust release, exercise engineering judgment on implementation,
sequencing and policy improvements within the approved goal. Review the
integrated changes and related Client workflows, preserve the
[previous Stable inventory](../products/emulebb-rust/RELEASE-SCOPE.md#platform-contract)
and apply the [standing public test selection](HARNESS-LIVE-POLICY.md#selected-route-safety).

The operator authorized publication of Rust 0.1.2 on 2026-12-29. Carry the
batch through gated PRs, merges, unpublished Stable rehearsals on the candidate
and merged source, the numbered tag and publication on verified main. Verify
the public bytes and installation guidance. The
[sealed main hold](DELIVERY-POLICY.md#pull-requests-and-completion) allows
the approved tag to promote the exact rehearsed bytes. Inspect the sealed
candidate before tagging. Future batches follow the usual delivery approvals.

Own code quality, CI, documentation, performance and platform support together.
Use the [daemon priorities](../active/PRODUCT-DIRECTION.md#current-focus)
when selecting features, adopting upstream ideas and settling tradeoffs.
Refresh the [maintained references](../products/emulebb-rust/reference/PROTOCOL-POLICY.md#recurring-upstream-review)
when choosing protocol work. Review the latest commits and related issues
before committing to a design. Record material gaps in the owning issue.
Before expanding a running release, reconcile the current PR, milestone,
issue discussions, release tracker and registered workstreams. Preserve
the existing owners. Separate baseline results from candidate proof and
repeat affected qualification after integration.
When an integration failure recurs, reproduce it at the earliest reliable
boundary and add a regression check there. Measure the cost on constrained
systems and preserve the evidence required for each platform.

Bring material scope changes, new infrastructure and new automation to the
operator. Use existing harnesses and the
[local validation schedule](#local-validation-schedule).

Use the docs-only CI path when trusted base code classifies the complete
tested change range as docs-only. Source, workflow, dependency, package-input
and uncertain changes retain full applicable qualification. Required aggregates,
security checks and the [Stable rehearsal](DELIVERY-POLICY.md#pull-requests-and-completion)
remain in force.

## Parallel Workstream Exceptions

Apply the [Delivery Policy](DELIVERY-POLICY.md#commits-and-branches) before
creating a separate workstream. In the existing owning issue or batch record,
capture the reason, accountable owner, reserved files, dependencies, independent
validation and whether it rejoins the batch or lands separately. Use the active
batch when contributors can share its delivery window. Keep overlapping
schema, settings and API changes under one owner in one workstream.
An independently delivered workstream requires its own batch approval.

## Coordination Mode

- The parent owns delivery. Delegate disjoint work to subagents in parallel
  when it shortens delivery or resolves a specific risk. Pass a focused
  question, pinned source and only the context needed. Ask for a concise
  result, patch or evidence reference. Account for token and integration
  cost when choosing how many workers to use.
  Keep no standing workers, observers, consultation roles
  or additional PM layer. Managed checkouts follow the existing
  [workstream lifecycle](GUIDE-PARALLEL-WORKSTREAMS.md).
- The parent defaults to **Sol / medium runtime reasoning effort**. Assign
  routine work at low effort and ordinary implementation at medium. Escalate
  a bounded task for demonstrated complexity or consequential correctness risk,
  then return to the default. Report the actual runtime setting and any
  separate saved default. Use a supported control when available. Otherwise,
  give the operator the exact action required to change the setting.
- Before each spawn, follow-up or extra review, decide internally what concrete
  result it produces, why the authorized outcome needs it, whether it saves more
  work than it introduces, and what ends it. Skip calls without clear answers;
  do not print a justification checklist.
- Give each worker a bounded objective, checkout, starting commit, disjoint
  files, focused check and finish line. Keep shared interfaces and Git writes
  with one named owner. If another worker needs the same file, agree on the
  interface first and serialize the edits. Workers may read the same evidence.
  One executor owns each hosted dispatch, monitor and retry.
- Give expensive specialists one concrete question or deliverable and an
  explicit stop condition. Do not let design/review work drift into general
  implementation, monitoring or permanent consultation. Reassess model and
  effort whenever the assignment changes; difficulty does not silently authorize
  transferring general implementation ownership away from the parent.
- At handoff, report changed files, base and resulting commit or uncommitted
  state, the command and result, and what remains unproved. The parent checks
  the current head and complete diff against the reservation, then tests the
  combined change at the shared boundary. Finish completed workers promptly.
  Reactivate only for a missing result, actionable finding or changed requirement.
  Collect related findings and consolidate repairs into one assignment rather
  than sending them piecemeal. Retain a worker only when its context directly
  helps the next bounded step. For a substantial change of assignment, start
  fresh if old context is mostly baggage; provide a concise handoff of
  decisions, paths, revisions and remaining work.
- Workers send messages only for a blocker, a decision requiring parent/operator
  input, a contract change affecting another owner, or completion. Accumulate
  ordinary progress and nonblocking findings into the completion report. The
  parent does not acknowledge informational messages. Review this rule when
  assigning work; do not create a separate policy-maintenance cycle for it.
- Prefer completion notifications or the longest supported wait compatible with
  required responsiveness, plus persisted monitors where required. Eliminate
  one-minute wait loops: do not wake merely to wait again, restate status or
  inspect unchanged activity. A timeout alone never justifies messaging a
  worker. When blocked, advance useful independent work or wait.
- Reuse established contracts and valid evidence. The parent checks results
  against acceptance criteria instead of repeating the worker's investigation.
  Independent review has a bounded scope and addresses a concrete risk.
- Search narrowly, batch independent reads and bound excerpts and tool output.
  Avoid broad sweeps, raw log dumps, repeated unchanged policy reads and
  forwarded transcripts. Retain concise decisions and evidence in existing
  authorities so resumed work does not repeat discovery.
- Run required validation at the appropriate scope; repeat only after relevant
  input changes, failures or unresolved material concerns. Repair until
  acceptance criteria are met, without unrelated improvements or activity-only
  review cycles. Workers do not duplicate final integration checks.
- After two unsuccessful repair/validation attempts at the same problem, stop
  repeating the approach. Summarize what failed and choose a materially
  different method, narrower investigation or suitable model. Escalate when
  progress needs an operator decision, missing information, additional authority
  or unacceptable tradeoffs. Never weaken acceptance criteria to hide failure.
- At natural milestones only, use existing counters when available to examine
  repeated model turns, coordination/wait loops, oversized context and expensive
  agents doing routine work. Distinguish cached input, uncached input, output and
  reasoning; raw token totals are not actual cost. Create no observer agent,
  recurring monitoring loop or reporting system to enforce efficiency.
- Preserve unfinished work during transitions. Consolidate existing workers'
  findings once and finish their assignments safely before taking over the
  same slice.
- Ask promptly when requirements or acceptance criteria materially conflict,
  choices change behavior, scope, compatibility or priorities, or progress needs
  spending, access, destructive action or authority not already granted. Also
  ask when consequential options lack a clear winner or one focused question
  would beat further autonomous investigation on cost or usefulness. Decide
  routine implementation and already settled/authorized matters directly.
- Make escalation concise: blocker, essential evidence, recommended option,
  meaningful alternative and exact decision needed. Bundle related questions
  and prefer a short choice. Continue independent authorized work while waiting;
  if everything depends on the answer, wait without speculative work. Silence
  is not approval.
- Keep source revisions clean and frozen during selected validation. Coordinate
  companion refreshes explicitly; a canonical main update does not update an
  existing worker companion. Preserve inherited operator environment state.
- Use the [local validation schedule](#local-validation-schedule) for Rust
  development. Use GitHub for background platform qualification and hosted
  provenance.
- Stop when the authorized outcome is complete. Report required evidence and
  material limitations; do not invent another audit or follow-up to occupy
  agents. Continue a backlog only under an actual ongoing mandate. Keep all
  worker and monitoring tasks under the existing parent and no second ledger.

## Batches And Integration

1. Select the work for the batch. Different kinds of work may share it.
   Record base revisions, file reservations, interface contracts,
   dependency order and validation plan before editing. Changes to shared
   schemas, lockfiles, storage ownership or shutdown contracts need one owner
   or an agreed contract; separate branches alone do not prevent conflicts.
2. Reserve disjoint files before parallel implementation. At the delivery
   checkpoints, report any remaining storage-budget gap under the
   [output storage policy](WORKSPACE-OPERATIONS-POLICY.md#output-storage).
3. The parent reviews and integrates accepted commits linearly into a managed
   integration branch, preserving authorship and contribution traceability.
   Use cherry-picks where appropriate and reject unrelated additions. Follow
   the [repository merge rules](DELIVERY-POLICY.md#pull-requests-and-completion).
4. Accept implementation and source inspection after focused integration checks
   and normal hooks have passed, then freeze the combined clean tip and exact
   companion revisions.
   No known unresolved failure may be hidden by calling the batch review-ready.
5. The parent owns integrated proof. Follow the
   [delivery gates](DELIVERY-POLICY.md#pull-requests-and-completion) for
   pre-PR evidence, approval, provider order, exact-head proof, and merging.
   Record each proposed repository, its approved head and Builder receipt
   together. Use Builder's `create-release-pr` for companions as well as
   the Rust PR. A direct PR API call skips the live branch and receipt check.
6. While GitHub runs platform matrices and analysis, advance reserved independent
   work only when useful to the authorized outcome; otherwise wait through the
   supported monitor. Local heavy validation stays serialized;
   fast checks use their supported independent scratch. The parent applies the
   local validation schedule below.
7. At closure, use the [delivery verification below](#delivery-verification).
   Finish worker assignments and retire integrated workstreams through the
   [managed lifecycle](GUIDE-PARALLEL-WORKSTREAMS.md).

For pre-PR proof of a proposed Builder, qualify the exact locally built native
images and the packages they actually produce. Production requires an attested
image whose producer SHA matches the selected Builder pin. After provider
merge, publish the prepared image from actual Build main, update the Rust
Builder pin and immutable image digest together, and refresh the affected gate.
Matching recipe bytes or Git trees do not replace producer identity. Use the
existing fixed Android guest proof with an explicitly selected full Rust SHA
to qualify a later consumer without another Builder commit or image cycle.

Distinguish scoped local proof, hosted qualification, merged source and verified
public artifacts in every delivery claim.

## Local Validation Schedule

An explicit operator goal authorizes continuous work within its scope. For
that goal, run needed local validation at any hour as soon as the prerequisites,
resources and required locks are available. Continue useful independent work
while jobs run and monitor required jobs through their result. Apply any time
restriction the operator sets for that goal. Preserve exact source selection,
disk leases, resource admission and separate approvals for gated actions.

The clock windows below apply to ordinary Rust development outside an explicit
operator goal. Use Europe/Berlin local time, including daylight saving time.

- From 06:00 to 23:00, target five minutes of local validation per Rust
  checkpoint. Run the normal hooks and the smallest Windows check that covers
  the change. Use focused WSL checks for Linux-specific behavior when they fit
  the same budget. Use available timing and cache state to decide before
  starting. Defer cold builds, full suites, package builds and large-library
  campaigns expected to exceed the budget.
- Before the first push across related Rust checkouts, use Builder's
  `python -B -m emule_workspace workstream readiness <id> --json`. Compare
  the selected source revisions with the handoff and inspect each dirty flag.
  A valid registration alone cannot establish a clean checkpoint. Finish
  scoped commits together, then push in dependency order. Keep only those
  sources frozen through the hooks. Resume edits while GitHub qualifies the
  pushed revisions. Preserve the required pre-PR, merge and release gates.
- Keep one pending local validation queue in the workstream handoff. Record the
  expected result, exact clean Rust and companion revisions, Builder commands,
  prerequisites and estimated duration for each runnable entry. Mark entries
  that need preparation as pending and resolve their inputs before admitting
  them. Refresh an entry when its source changes.
- Use the existing Builder and workspace lock for heavy local validation.
  Select the smallest run that answers the open question and keep its sources
  frozen. Outside an explicit goal, start heavy runs from 23:00 to 06:00 when
  execution and teardown fit before 06:00. Let an admitted run finish or use
  the supported harness stop procedure. Use independent fast checks or hosted
  CI while the lock is held.
- Report passed, failed and queued work with exact revisions and evidence in
  the handoff. For ordinary development, reduce overnight failures to focused
  daytime reproductions when possible and queue broader reruns for the next
  window.
  An inactive session leaves the queue pending until an agent resumes it.

## Backlog Selection

- First reconcile current source and retained evidence with the owning issue;
  close or archive delivered specifications through the normal lifecycle.
- Rank confirmed security, data-loss, privacy and wire-correctness defects
  first. Then prioritize long-running reliability, bounded resource use and
  100,000-file scalability, configuration/API/schema coherence, and delivery
  improvements with measurable feedback savings. New confirmed critical defects
  can interrupt the planned wave.
- Use existing owning items rather than umbrella duplicates. Select a small
  verifiable slice with an observable before/after result; avoid simultaneous
  broad refactors. Core Client outcomes lead optional distribution expansion.
- Each proposed wave has only the necessary outcomes, explicit implementation versus
  review scope, branch/file ownership, acceptance proof and merge order. Keep
  only capacity-backed assignments active; distinguish ready, dependent and
  held work. Update Project #3 when execution is accepted rather than treating
  a proposal as an already-running assignment.

## Upstream-inspired engineering and storage I/O optimization

For this release and subsequent development, start substantial design and
optimization decisions with a relevant maintained implementation. Inspect
the current source, historical fixes, issues and documented limitations.
Compare the assumptions with our headless daemon, including constrained
targets. Record the revision, evidence and decision in the owning issue.
Check provenance, license compatibility and attribution before reusing code.
Choose the simplest change that demonstrates a benefit. Prefer the standard
library, existing dependencies and small platform adapters. Preserve explicit
ownership, independent schedules, backpressure and graceful fallback. Justify
additional threads, settings, dependencies and abstractions with evidence.

Choose references by the problem being solved.

- Study Transmission for resource management, verification and filesystem
  operations. Check libtorrent and qBittorrent for scheduling, buffers,
  hashing, socket efficiency and traversal, and aria2 for portable transfers.
- Check Syncthing and rclone for integrity, replacement and recovery. Review
  GNU coreutils for sparse files, independent clones and copy fallback.
- Follow the [protocol authorities](../products/emulebb-rust/reference/PROTOCOL-POLICY.md).
  Stock eMule 0.72a and official aMule retain their roles. Use eMule Qt,
  njMule, Ember and eMuleAI for implementation ideas. Check upstream MiniUPnP,
  libpcpnatpmp, libnatpmp and applicable RFCs for gateway behavior.
- Consult other mature projects when relevant. Use pinned references and
  existing managed workflows. Keep reference trees and experiments out of
  the product and avoid duplicate issues or progress documents.

### Storage and delivery

Use [#254](https://github.com/emulebb/emulebb-rust/issues/254) for delivery
costs and preserve [#125](https://github.com/emulebb/emulebb-rust/issues/125)
isolation. Review [sparse reservations](https://github.com/emulebb/emulebb-rust/issues/91),
[upload costs](https://github.com/emulebb/emulebb-rust/issues/95) and
[storage domains](https://github.com/emulebb/emulebb-rust/issues/97) together when the same change affects them.

- Distinguish independent copy-on-write clones from kernel-assisted copies.
  Check Linux `FICLONE`, macOS APFS cloning, aligned Windows block cloning and
  available BSD and Android facilities at runtime. Evaluate `copy_file_range`,
  `sendfile` and native equivalents against the standard library. Handle short
  copies, unsupported operations and cross-volume limits. Retain a bounded
  reusable buffered path. Never create writable hard links to the piece store.
- Preserve final MD4 and AICH verification, mutation checks, independent
  ownership, durable no-clobber publication and crash recovery. Combine
  passes only when these guarantees hold. Account for deferred allocation,
  holes, quotas, ENOSPC and reservation reconciliation.
- Evaluate positioned I/O, sequential hints, selective read-ahead, cache
  pressure, adjacent requests, bounded batches and buffer reuse. Use borrowed
  slices, Rust `Cow` or shared buffers when measured costs justify it. Schedule by storage domain
  with bounded concurrency. Check simultaneous downloading, uploading,
  hashing and delivery. Direct socket transfer must preserve framing,
  encryption and integrity on every enabled platform.

### Evidence for optimization

Measure the current head and changed candidate under equivalent conditions.
Report logical and physical I/O, CPU, allocations, peak RSS, throughput,
delivery and queue latency and synchronization cost as applicable. Cover
warm and cold caches, large files, HDD and SSD, same and cross-volume paths,
unsupported filesystems, constrained memory, concurrent work, interruption
and recovery. Use registered qualification on Linux, Windows and Android.
Preserve macOS, BSD, 32-bit, big-endian and other supported targets. Identify
untested combinations and distinguish estimates from measurements. Ship
correctness fixes and proven low-risk improvements first. Leave broader
or unqualified experiments tracked in their existing issues.

## Inspection And Refactoring Rounds

Inspect nontrivial changes for correctness, contracts, failure recovery,
interactions, maintainability and resource use. These concerns may be covered in
one inspection; no fixed number of rounds or independent reviewer is required
merely because capacity is available. Use bounded independent review for a
concrete risk or an explicit required gate. The parent accepts the actual
integrated revision against its criteria and validation evidence.

Turn material findings into bounded repairs and recheck the affected result.
Do not manufacture findings, refactors, abstractions or unrelated cleanup to
count activity. Preserve product-specific required gates and current naming
contracts, without retired-input handling or tests.

Preserve frozen inputs during an active gate. Queue nonblocking improvements;
for a blocking finding, coordinate cancellation and cleanup before editing.
After a repair, run the relevant focused checks and refresh applicable final
proof on the revised source set. Repeating an unchanged heavy matrix solely to
count inspection rounds adds no evidence. Record substantive findings, their
disposition and exact revisions in the owning issue/specification, not another
progress ledger.

## Status And Closure

### Delivery lessons

After each PR's review and checks, and again after each merge, ask what would
make the next batch easier to execute or verify. Include the combined-main
and applicable Stable rehearsal results in the final batch review. Check for concrete improvements
in these areas:

- Subagent assignments, model effort, file ownership, handoffs, and duplicate
  investigation or validation. Review whether separate workstreams saved time.
- Repeated manual work worth automating. Reuse or extend the owning helper
  first. Use Python for new reusable helpers.
- Helpers, fixtures, or artifacts that belong with a different repository
  owner. Check consumers, dependency pins, and evidence links before proposing
  a move. Follow the [Workspace Operations Policy](WORKSPACE-OPERATIONS-POLICY.md)
  for generated outputs.
- GitHub Actions, Git, and worktree handling. Review reruns, avoidable waits,
  source selection, integration order, and whether the evidence was sufficient
  to diagnose failures.

For shared Harness Python helpers, declare direct consumer tests in the Harness
`pyproject.toml` when filename matching would miss them. Verify selection on
the actual registered workstream. Builder runs those files in the fast check,
and hosted CI retains the broader suite. Checkpoint and push provider changes
before editing consumers when the shared hook requires a clean source set.
When the API contract changes, check the hosted Harness workflow's Rust and
OpenAPI pins as a pair and verify the exact pinned revisions with its existing
contract check.

Apply small improvements within the approved scope and refresh affected checks.
Record larger follow-ups in the owning issue or specification with the observed
problem and expected benefit. Update the owning policy or helper when a lesson
changes the standing workflow. Skip a separate report when there is no durable
lesson.

### Delivery verification

At milestones report what now works and its evidence, what blocks acceptance,
any operator decision required, and the next bounded slice if continued work is
authorized. Include an evidence-based ETA when useful, exact revisions and local versus hosted evidence when
needed to assess the claim, without repeating unchanged summaries. Distinguish
superseded runs, monitoring timeouts and product failures. Use the persisted
monitor and exact run selection described in the Delivery Policy.

Before declaring consolidation complete, the parent verifies:

- All in-scope changes are integrated and qualified; every PR has a final
  disposition and every support dependency uses an accepted source revision.
- Canonical checkouts are clean on current remote main. Integrated or reviewed
  superseded topic refs, managed checkouts, registrations and owned runtime
  stages are retired; recovery history is deliberately retained.
- Required combined-main and publication evidence is accounted for. Remaining
  non-gating or external-setting follow-ups are explicit owning-issue items,
  never hidden behind a completion claim.
- Owned test peers, browsers, compilers and monitors have ended, workspace locks
  are released, and worker agents have finished. Preserve operator processes,
  profiles and unrelated work.

Follow the [Documentation Policy](../DOCS-POLICY.md#current-authority) for
backlog and handoff authority. Update the PM mandate when the operator changes
it. Verify actual issue, PR, source, and runtime state before resuming work.

When reporting policy persistence, distinguish instructions adopted in the
current session, committed on a feature branch, and available through canonical
startup policy. An unmerged policy does not make future sessions inherit it.
State the remaining integration step plainly and follow the existing review,
PR/merge and main-write authorization boundaries; persistence is not permission
to bypass them.
