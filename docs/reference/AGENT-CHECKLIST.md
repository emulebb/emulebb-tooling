# Agent Checklist

This is an optional execution and handoff checklist. Policy authority remains
the [Workspace Policy](../WORKSPACE-POLICY.md) and the annexes it routes.

1. **Start.** Confirm the selected project, checkout and inherited inputs using
   [startup](../WORKSPACE-POLICY.md#authority-and-startup) and
   [task routing](../WORKSPACE-POLICY.md#task-routing).
2. **Work.** Identify the owning entrypoint and the smallest relevant check.
   Record skipped validation with a concrete reason.
3. **Check.** Run the scoped checks and `git diff --check`. Review the diff
   against the [artifact rules](../WORKSPACE-POLICY.md#privacy-and-artifact-hygiene).
4. **Finish.** Verify status in touched repos. Use the
   [Delivery Policy](DELIVERY-POLICY.md) for the checkpoint or approved
   delivery, and the [Documentation Policy](../DOCS-POLICY.md#handoff-notes)
   for the handoff.
5. **Prepare PRs when the operator calls for them.** Verify the remote
   full-history archive for each repo. Start a fresh PR branch from current
   `origin/main`, squash the batch into one commit, and verify the expected
   merge result. Apply the 100-commit cap and required checks to the PR
   branch. Keep the archive after merge and use rebase merge for Rust.
   [Squashed PR workflow](DELIVERY-POLICY.md#prepare-squashed-pull-requests)
