# Rules

- Read `EMULEBB_WORKSPACE_ROOT\repos\emulebb-tooling\docs\WORKSPACE-POLICY.md`
  first; it is authoritative for workspace-wide rules.
- For policy, documentation-system, hook, or shared-helper work, also read the
  routed `docs\reference\WORKSPACE-OPERATIONS-POLICY.md` annex.

Everything below is this repo's local deltas only:

- This repo owns central workspace policy, active backlog docs, helper scripts,
  shared hooks, and static policy audits.
- Use Doxygen-style comments for new reusable code surfaces; keep trivial glue
  comments sparse.
- When a tooling helper launches `emule.exe`, pass `-c` so the config root is
  explicit.
- For eD2K inventory discovery or maintenance, read
  `docs\reference\ed2k-inventory\AGENTS.md` before editing the dashboard or
  detail pages, and update both layers together.
