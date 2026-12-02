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
5. **Prepare an approved Rust PR.** Keep committing and pushing validated
   checkpoints on the topic branch during development. At PR intake, fetch
   `origin/main` and check the 100-commit cap with room for review fixes. Use the
   topic branch if it fits. Otherwise verify the remote full-history archive,
   then condense the batch on a fresh PR branch from current `origin/main`.
   Verify the same changes and validate the new head. Keep the archive after
   merge and avoid force-pushing the topic branch. Run preflight, open one
   approved PR, require CI on its head, and use rebase merge.
   [Rust PR head cap](DELIVERY-POLICY.md#rust-pr-head-cap)
