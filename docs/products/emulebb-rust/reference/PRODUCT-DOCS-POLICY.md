# emulebb-rust Product Documentation Policy

This task-routed annex applies only to Rust product docs, backlog records,
release scope, design docs, or retained evidence.

- Keep `docs/products/emulebb-rust/active/` limited to `INDEX.md` and existing
  `items/` records. Track new work and progress in GitHub Issues. Follow the
  [Backlog Process](../../../reference/BACKLOG-PROCESS.md) for issue titles,
  IDs, fields, and when to retire a Markdown item.
- Keep current scope in `RELEASE-SCOPE.md`, implemented structure in
  `design/architecture.md`, and genuinely forward designs in `design/`.
- Published release notes belong to GitHub Releases. Persisted live and soak
  procedures belong to `repos\emulebb-build-tests`; product docs retain only
  stable conclusions or evidence references.
- Present eMuleBB Rust as the universal eMule daemon and give the product its
  current lifecycle label. Describe package qualification by the checks
  performed, platform, and scope. Keep feature-specific warnings with the
  capability they qualify.
- Delete completed temporary plans after reconciling evidence into owning
  items. Archive only unique historical analysis that remains useful.

## Release documentation review

For each Stable release, review the public docs against the exact package
and its release evidence.

- Keep the Rust repository homepage concise. Link to the desktop and phone
  gallery in `docs/README.md`. Keep screenshots and the social preview out of
  the root README. Check both READMEs and Getting Started against the shipped
  WebUI. Verify labels and resource links on desktop and phone. Refresh the
  screenshots with synthetic data when workflows change and remove old copies.
- Compare the platform guide with the published package inventory. Check
  artifact names, CPUs, runtime evidence, and any minimum OS requirements.
- Verify the documented profile upgrade and rollback paths and update examples
  alongside any CLI or API contract changes. Preserve inbound URLs and dated
  evidence when retiring obsolete instructions.
- Keep a release-to-documentation checklist on the owning GitHub issue.
  At candidate freeze compare the previous tag, preserved development
  history, merged PRs, current workstream, issue updates and selected
  providers. Check every delivered area against the actual documentation,
  settings and release notes. Recheck any subsequent delta.
- Lead with the task a user can complete. Avoid competitor comparisons.
  Tie performance and recovery claims to the measured revision, duration,
  resource limits and workload. Distinguish retained history from active
  transfers and successful publication from independent discovery.
- Check badge responses, image provenance and rendered links. Inspect the
  deployed layouts at desktop and phone widths. Keep historical results
  separate from candidate qualification.
- Run the documentation validators and strict MkDocs build. Publish guidance
  for new behavior with the release that ships it.
- Follow the [public release checklist](../../../reference/PUBLIC-PRESENCE-CONTRACT.md#publish-a-stable-release-on-emulebborg)
  to update the published version, deploy the matching pages, and verify
  downloads on emulebb.org.
