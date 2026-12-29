# Agent Checklist

This is an optional execution and handoff checklist. Policy authority remains
the [Workspace Policy](../WORKSPACE-POLICY.md) and the annexes it routes.

1. **Start.** Confirm the selected project, checkout and inherited inputs using
   [startup](../WORKSPACE-POLICY.md#authority-and-startup) and
   [task routing](../WORKSPACE-POLICY.md#task-routing).
   For protocol work, identify the [applicable references](../WORKSPACE-POLICY.md#protocol-references).
   State which stock behavior must hold, which aMule change is relevant
   and whether the Rust eD2K server participates.
2. **Work.** Identify the owning entrypoint, the smallest relevant check and
   the destination for each output. Use a unique directory under
   `EMULEBB_WORKSPACE_OUTPUT_ROOT/tmp` for scratch. For storage changes follow
   [registered storage](WORKSPACE-OPERATIONS-POLICY.md#registered-storage).
3. **Check.** Run scoped tests, `git diff --check` and `git diff --cached --check`.
   Review intended changes against the [artifact rules](../WORKSPACE-POLICY.md#privacy-and-artifact-hygiene).
   Record skipped validation with a concrete reason.
   For interoperability results, identify the tested revisions, negotiated
   behavior and stock fallback. Separate upstream findings from tested results.
4. **Finish.** Remove owned scratch and check ignored and untracked files.
   The parent runs `python -B -m emule_workspace audit-artifacts` from the
   selected Builder and verifies Git status separately. Report findings and
   retained evidence under [source hygiene](WORKSPACE-OPERATIONS-POLICY.md#source-hygiene).
   For a registered batch verify [workstream status](GUIDE-PARALLEL-WORKSTREAMS.md#work-and-validate).
   Use the [Delivery Policy](DELIVERY-POLICY.md) for the checkpoint or approved
   delivery, and the [Documentation Policy](../DOCS-POLICY.md#handoff-notes)
   for the handoff.
5. **Prepare PRs when the operator calls for them.** Verify the remote
   full-history archive for each repo. Start a fresh PR branch from current
   `origin/main`, squash the batch into one commit, and verify the expected
   merge result. Apply the 100-commit cap and required checks to the PR
   branch. Keep the archive after merge and use rebase merge for Rust.
   [Squashed PR workflow](DELIVERY-POLICY.md#prepare-squashed-pull-requests)
