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

Follow the [Delivery Policy](DELIVERY-POLICY.md) for batch approval, merge and
Nightly. Bring material scope changes, new infrastructure and new automation
to the operator. Keep existing harnesses and use the workspace lock for heavy
validation.

Use the docs-only CI path when trusted base code classifies the complete
tested change range as docs-only. Source, workflow, dependency, package-input
and uncertain changes retain full applicable qualification. Required aggregates,
security checks and full Nightly coverage remain in force.

When main advances, the parent may rebase a published integration branch under
the Delivery Policy. Preserve a recovery ref, authorship and the exact-head
lease, then refresh applicable checks.

## Parallel Workstream Exceptions

Apply the [Delivery Policy](DELIVERY-POLICY.md#commits-and-branches) before
creating a separate workstream. In the existing owning issue or batch record,
capture the reason, accountable owner, reserved files, dependencies, independent
validation and whether it rejoins the batch or lands separately. Use the active
batch when contributors can share its delivery window. Keep overlapping
schema, settings and API changes under one owner in one workstream.
An independently delivered workstream requires its own batch approval.

## Coordination Mode

- The parent is the default delivery owner. Choose bounded implementation and
  specialist assignments based on independence, risk, and token cost.
  Keep no standing workers, observers, consultation roles
  or additional PM layer. Managed checkouts follow the existing
  [workstream lifecycle](GUIDE-PARALLEL-WORKSTREAMS.md).
- The parent defaults to **Sol / medium runtime reasoning effort**; ordinary
  implementation uses a capable coding model at medium. Escalate only for
  a bounded consequential problem and return to medium afterward. Policy prose
  does not change the runtime setting: distinguish the actual dispatched turn
  from saved defaults. Use an exposed supported control when available;
  otherwise give the exact user action needed and do not claim it was changed.
- Choose the least expensive capable model and lowest sufficient reasoning
  effort: routine work defaults to low, ordinary implementation to medium.
  Reserve stronger models and high effort for demonstrated complexity or
  consequential correctness risks. Escalate when evidence warrants it rather
  than spending repeated failed attempts on an inadequate choice.
- Before each spawn, follow-up or extra review, decide internally what concrete
  result it produces, why the authorized outcome needs it, whether it saves more
  work than it introduces, and what ends it. Skip calls without clear answers;
  do not print a justification checklist.
- Give each worker a bounded objective, relevant context, owned files,
  acceptance evidence and a finish line. Prefer concise briefs. The parent
  checks accepted changes against the shared contracts and integrates them.
- Give expensive specialists one concrete question or deliverable and an
  explicit stop condition. Do not let design/review work drift into general
  implementation, monitoring or permanent consultation. Reassess model and
  effort whenever the assignment changes; difficulty does not silently authorize
  transferring general implementation ownership away from the parent.
- Workers finish their assignments and required checks, reporting a blocker
  when necessary or one concise completion report with findings, revisions,
  evidence and unresolved risks. Finish completed workers promptly; reactivate
  only for a specific missing result, actionable finding or changed requirement.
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
- The parent owns priorities, implementation, routine decisions, validation,
  granular commits, pushes, dependency/merge order, shared Git operations,
  contracts and final acceptance. Preserve unfinished work during transitions;
  consolidate existing workers' findings once and finish their assignments
  safely before taking over the same slice.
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
2. The parent owns the managed checkout, runs scoped checks, retains granular
   commits and pushes a clean checkpoint. Reserve disjoint files before
   parallel implementation.
   At batch checkpoints, run the
   [output storage policy](WORKSPACE-OPERATIONS-POLICY.md#output-storage)
   in apply mode and include any remaining budget gap in the checkpoint.
3. The parent reviews and integrates accepted commits linearly into a managed
   integration branch, preserving authorship and contribution traceability.
   Use cherry-picks where appropriate; Rust's rebase-only policy precludes
   local merge commits in its proposed history. Reject unrelated additions.
4. Accept implementation and source inspection after focused integration checks
   and normal hooks have passed, then freeze the combined clean tip and exact
   companion revisions.
   No known unresolved failure may be hidden by calling the batch review-ready.
5. Finish the applicable pre-PR checks under the Delivery Policy through the
   existing Builder and workspace lock. Release changes require a verified
   local preflight receipt for the proposed source and exact support revisions before
   opening any Rust PR, including a draft. Docs-only edits retain their
   lighter checks. The parent owns this integrated proof.
   Present the checkpoint and wait for batch approval. Open one batch PR per
   affected repository after approval. After provider merges and green
   exact-head checks, dispatch one full unpublished candidate on the ready
   Rust PR and verify it through the Delivery Policy before merging.
   Merge only after all applicable local and hosted checks pass on the final
   selected sources. Merge providers before consumers and reconcile accepted
   pins before final consumer proof. Required hosted checks apply to the actual
   PR head and current base; batching never borrows passes or suppresses contexts.
6. While GitHub runs platform matrices and analysis, advance reserved independent
   work only when useful to the authorized outcome; otherwise wait through the
   supported monitor. Local heavy validation stays serialized;
   fast checks use their supported independent scratch. The parent applies the
   local validation schedule below.
7. The batch approval covers merging after required checks and reviews, and
   getting Rust Nightly green on the resulting main revision. Follow the
   Delivery Policy for retries, further source fixes, and publication.
   Run the output storage check in apply mode after each merge before retiring
   the workstream.
   Retire integrated branches, registrations, checkouts and finished agents.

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

Use Europe/Berlin local time, including daylight saving time.

- From 06:00 to 23:00, target five minutes of local validation per Rust
  checkpoint. Run the normal hooks and the smallest Windows check that covers
  the change. Use focused WSL checks for Linux-specific behavior when they fit
  the same budget. Use available timing and cache state to decide before
  starting. Defer cold builds, full suites, package builds and large-library
  campaigns expected to exceed the budget.
- Push clean checkpoints after their scoped checks pass. Let applicable
  GitHub workflows qualify the pushed SHA in the background while development
  continues. Preserve all required pre-PR, merge and release gates.
- Keep one pending local validation queue in the workstream handoff. Record the
  expected result, exact clean Rust and companion revisions, Builder commands,
  prerequisites and estimated duration for each runnable entry. Mark entries
  that need preparation as pending and resolve their inputs before admitting
  them. Refresh an entry when its source changes.
- An active parent starts heavy local runs from 23:00 to 06:00 using the
  existing Builder and workspace lock. Select the smallest run that answers
  the open question. Admit it only if the estimated runtime and teardown fit
  before 06:00. Keep the selected sources frozen. For an overrun, let the
  harness finish or use its supported stop procedure. Use independent fast
  checks or hosted CI while the lock is held.
- Report passed, failed and queued work with exact revisions and evidence in
  the morning handoff. Reduce overnight failures to focused daytime
  reproductions when possible and queue broader reruns for the next window.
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
and Nightly results in the final batch review. Check for concrete improvements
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

GitHub Project #3 and owning issues remain backlog/status authority. This page
owns the PM mandate, not a duplicate progress ledger. Update the mandate when the
operator changes it, and refresh actual issue, PR, source and runtime state before
resuming work; historical handoffs do not override current evidence.

When reporting policy persistence, distinguish instructions adopted in the
current session, committed on a feature branch, and available through canonical
startup policy. An unmerged policy does not make future sessions inherit it.
State the remaining integration step plainly and follow the existing review,
PR/merge and main-write authorization boundaries; persistence is not permission
to bypass them.
