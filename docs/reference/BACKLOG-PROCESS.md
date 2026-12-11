# Backlog Process

GitHub Issues and Project #3 are the working backlog. New Rust issues carry
their own scope and verification details. Historical catalogs reserve old IDs.

## Create Or Activate Work

1. Revalidate the request against current `main`, current product direction,
   and the owning product's scope.
2. Reject speculative, retired-product, or low-value work instead of parking it
   indefinitely.
3. Create the owning repository issue and add it to
   [eMuleBB Roadmap Project #3](https://github.com/orgs/emulebb/projects/3).
4. For products that still use Markdown items, allocate the next unused
   product ID against active and retained history. Link the local specification
   from the product's active index.
5. New MFC maintenance work uses an open `emulebb/emulebb` issue and explicit
   Project #3 placement. MFC Project #2 remains archival.

### New Rust issues

- Use `RUST-<CLASS>-<ISSUE_NUMBER> - <title>` as the final issue title. Open the
  issue to obtain its number, then use that number in the title. Use `BUG`
  for defects, `FEAT` for features, `REF` for refactors, and `CI` for CI or
  qualification work. Keep existing IDs, including `CI-054`.
- Include `Summary`, `Acceptance`, and `Validation and evidence` in the issue
  body. Add `Operator handoff` when external publishing or an operator
  decision is required. Link durable specs, test receipts, and related issues.
- Use GitHub Issue Type for Bug, Feature, or Task. Use assignees, milestones,
  dependencies, and linked PRs for their existing roles.
- Use native close reasons for duplicate and not-planned issues. Reserve
  labels for information GitHub fields do not already carry, such as a
  platform, topic, or release gate.
- Set Project #3 `Product` to `emulebb-rust` and use its `Status`, `Phase`, and
  `Priority` fields. Use the product lifecycle phase for `Phase`. Record
  distribution follow-up order and blockers in the owning issue.

## Update Active Work

- GitHub owns issue type, workflow status, product, phase, priority, milestone,
  discussion, and pull request linkage.
- Set the native GitHub Issue Type to Bug for defects, Feature for new product
  functionality, or Task for CI, investigation, and other engineering work.
- Existing Markdown items retain their durable implementation details.
  Follow the roadmap check's metadata rules while those items remain active.
- Keep progress, blockers, and PR links in the owning GitHub issue. Delete
  temporary branch plans after reconciliation.
- To move an existing open Rust item into GitHub, reconcile its scope,
  acceptance criteria, and evidence links in the owning issue. Link to an
  immutable copy of the previous specification and verify the issue and
  Project #3 fields before removing the Markdown record and index entry.
  Keep documents that other current specs or tooling still reference until
  their durable content has a new reference and its consumers are updated.
- For Rust intake, record mandatory core Client versus explicitly optional
  distribution/environment expansion under the product release scope. Keep the
  owning phase and current required CI/release checks unchanged. Use existing
  owners for already accepted outcomes; an unactivated packaging idea belongs
  in forward direction, not a new umbrella or parked active issue.

## Close Or Reclassify Work

1. Revalidate the result against current `main`.
2. Update the owning issue and Project #3 status.
3. Record final implementation, evidence, decision, or rejection rationale.
4. For an existing Rust Markdown item, remove its active index entry after
   recording the outcome in GitHub. Move the file to Rust history if it holds
   unique evidence or a durable decision. Otherwise remove the completed file
   and keep the stable ID and final disposition in its issue. Preserve
   or update links that users and engineers still rely on.
5. For a retired or consolidated product family, add the stable ID and archival
   disposition to its compact catalog and remove the standalone item file.
6. Do not keep `DEFERRED`, closed, ownerless, or superseded items under an
   active directory.

## Validation

```powershell
python scripts\docs-item-taxonomy-check.py
python scripts\docs-structure-check.py
python scripts\github-roadmap-check.py
python scripts\github-roadmap-check.py --product emulebb-rust
python -m mkdocs build --strict
```

Use `--github` with the roadmap checker when the token has project scope and
the task includes live issue/project reconciliation.
