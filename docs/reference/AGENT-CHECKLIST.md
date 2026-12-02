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
