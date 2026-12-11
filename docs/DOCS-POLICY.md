# Documentation Policy

This repo keeps maintained Markdown under `docs/`. Document authority is
determined by path and lifecycle, not by age or filename alone.

## Current Authority

- `docs/active/` owns current organization-wide direction, compatibility,
  quality, test, and release-operation guidance.
- `docs/products/<product>/` owns current product scope, design, policy, and
  backlog records.
- `docs/reference/`, `docs/rest/`, and `docs/dependencies/` own durable current
  specialist references and contracts.
- `docs/history/` is the archive for release and source provenance. The
  [MFC archive](products/emulebb-mfc/README.md) links to frozen contracts and
  old manuals. MFC diagnostics and parity remain governed by the workspace
  policy and its routed annex.

The canonical organization-wide lifecycle and focus document is
`docs/active/PRODUCT-DIRECTION.md`. Other current documents link to it instead
of restating portfolio or roadmap direction.

For externally actionable work, the
[eMuleBB Roadmap](https://github.com/orgs/emulebb/projects/3) (Project #3) owns
`Status`, `Product`, `Phase`, and `Priority`. The owning issue records
discussion, ownership, and pull request linkage. New Rust issues also own
scope, acceptance criteria, and evidence links. Existing Markdown items
retain their durable specifications and evidence while active. See the
[Backlog Process](reference/BACKLOG-PROCESS.md) for the Rust issue format.
[MFC Project #2](https://github.com/orgs/emulebb/projects/2) and the
[MFC issue set](https://github.com/emulebb/emulebb/issues) serve as archive
provenance unless bounded maintenance is approved.

### Handoff Notes

Limit `docs/RESUME.md` updates to session close or explicit requests. Keep its
handoff title and the audit's required `not policy` notice directly below it.
Record session context there. Move durable decisions and evidence into their
owning documents or issues. Remove disposable root state and progress notes
once the durable conclusions are recorded.

## Active Work Rules

- New Rust backlog items live in GitHub Issues and Project #3. Existing
  Markdown items stay in the owning product's `active/items/` directory and
  active index until resolved or reconciled into the owning GitHub issue.
- Every active product item has an open owning issue and current Project #3
  placement unless policy explicitly marks it local-only infrastructure.
- Active directories may contain only `OPEN`, `IN_PROGRESS`, or `BLOCKED`
  work. Completed, rejected, parked, ownerless, and indefinitely deferred work
  must not remain active.
- Future direction without an implementation commitment belongs in concise
  product design. It does not require a backlog item or standalone idea file.
- Rust active docs are limited to `active/INDEX.md` and `active/items/`.
  Current scope stays in `RELEASE-SCOPE.md`; implemented structure stays in
  `design/architecture.md`; genuinely forward design stays in `design/`.

## Archive And Retention

- Preserve stable IDs, final dispositions, essential release evidence, binding
  compatibility/security decisions, and unique source-lineage records.
- Delete superseded instructions, duplicate explanations, and obsolete
  plans or examples from maintained Markdown. Git preserves earlier versions.
  Keep current rules with their owner and retain only evidence needed for
  active decisions or reproducibility.
- Retain detailed closed records for the active Rust product under
  `docs/products/emulebb-rust/history/items/`; publish their index, not every
  individual record.
- Legacy MFC and retired integration IDs live in
  `docs/history/LEGACY-ITEM-CATALOG.md`. Their full specifications remain
  recoverable from the archival Git commit recorded there.
- Do not create new session-resume archives, duplicate backlog ledgers,
  standalone audit dumps, or historical guide snapshots.
- Historical source paths and branch names are provenance only and never
  override current `main`, product policy, or active issue state.

## Writing Rules

- Keep one authority for each decision and link to it elsewhere.
- Current non-item filenames use uppercase words separated by hyphens.
- Stable item filenames match their item IDs exactly; IDs are never reused.
- Do not create new top-level Markdown files unless they are policy or
  navigation entry points.
- Keep tables browser-readable; move long evidence into prose or bullets.
- Product documentation and release notes for eMuleBB Rust are English-only.
  Organization-site translations are limited to the homepage and FAQ and are
  not product translations.

## Item IDs And Statuses

Core legacy IDs use `PREFIX-###`; Rust IDs use `RUST-<CLASS>-<NNN>`. The
migrated Rust-owned `CI-054` record keeps its stable legacy ID as a documented
exception. Supported classes are bug, feature, refactor, and CI/evidence work.

Canonical active statuses are `OPEN`, `IN_PROGRESS`, and `BLOCKED`. Canonical
closed statuses are `DONE`, `PASSED`, and `WONT_DO`. `DEFERRED` remains valid
only as an archival recorded status; it is not an active-work state.

## Validation And Publishing

Keep the published homepage and user navigation focused on eMuleBB Rust.
Use the Archive entry for legacy releases and manuals. Keep archived guides
in Git history and preserve compatibility URLs used by maintained pages or
tools. Keep legacy guide pointers out of site search.

Run these checks after documentation changes:

```powershell
python scripts\docs-publish-check.py
python scripts\docs-item-taxonomy-check.py
python scripts\docs-structure-check.py
python scripts\github-roadmap-check.py
python scripts\github-roadmap-check.py --product emulebb-rust
python -m mkdocs build --strict
```

Generated HTML belongs below the configured output root or another ignored
local build directory and must not be committed. GitHub Pages publishing is
owned by `.github/workflows/docs-site.yml`.
