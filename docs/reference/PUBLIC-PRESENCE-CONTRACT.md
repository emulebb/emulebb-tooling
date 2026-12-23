# Public Presence Contract

The versioned contract at
`manifests/public-presence.v1.json` is the machine-readable authority for the
organization website and GitHub organization profile. It keeps current product
identity and release links, client lanes, repository roles, compatibility
references, public surfaces, and the stable installer owner aligned without
making one public repository mutate another. Schema version 1 requires the
`emulebb-rust` product record while remaining the same contract version for
existing consumers.

The Rust product uses the display name **eMuleBB Rust**. The `rust-stable`
channel guides readers to the latest numbered release for regular use.
The `rust-nightly` channel describes dated prereleases for testing.
The product's `published_version` records the verified Stable version for
structured metadata. Both channels and both product release URL fields point
to the generic GitHub Releases page. MFC release discovery uses its own
generic Releases page, and the stable Windows installer retains its original
public endpoint. Exact historical tags may appear in evidence and archive
material.

## Reader routes and approved identity

The organization summary supplies the English homepage lead and GitHub
organization profile. Keep the Rust README lead aligned. The public routes
direct readers to downloads, first launch, the client inventory, the
contributor guide, and the API. The public Roadmap link goes to the Rust docs
landing page. That section links to Project #3, whose URL stays in
`organization.roadmap_url`. Place MFC releases alongside compatibility and
diagnostics links.


Schema 1 retains all existing product, release, repository and installer keys.
The legacy `development_eta` key contains the next milestone without a date;
it must not introduce a relative delivery promise. Optional `reader_routes`
records links for using eMuleBB Rust, integrating with it, and comparing
clients. The download hub uses the published Stable version to link to its
exact release. It links to the platform guide for setup requirements.
The eD2K project inventory owns the comparison evidence and links the
independently presented eMule Today ecosystem directory.

Optional `branding` identifies the operator-approved proposal-5 Rust identity
derivatives by exact public path, role, dimensions, byte count and SHA-256.
Only the three logo tiles, touch icon, existing favicon path and approved
`1280x640` social card belong to that allowlist. Preserve supplied image bytes;
do not derive new artwork during public-surface generation. The site validator
checks asset identities, local image references and accessible dimensions/alt
text. Social metadata uses the approved canonical public card URL.

Proposal 5 replaces only the small 16/24/32/48-pixel icons with the approved
three-color solid block mark. The favicon contains exact 16/32/48-pixel PNG
payloads; the Windows application icon also retains the unchanged 64/128/256
frames. Artwork at 64 pixels and above, including README, logo, social and
touch artwork, remains byte-identical to proposal 1. The enlarged pixel-mark
preview is not application artwork. The supplied source inventory is retained
at `manifests/branding/proposal-5-source.json`; its proposal-time status describes
the supplied candidate, while `branding.selection` records operator approval.
`source_sha256` identifies that retained inventory. The public application
inventory in `branding.application_manifest_url` records exact product paths
and hashes, including Android's unchanged large donkey launcher art and the
mechanical alpha-only square used for Android notifications and themed icons.
The existing Linux package pipeline consumes the canonical Rust PNG files.
macOS CLI archives have no native app-bundle icon surface.

The generated organization profile uses the approved public logo origin or an
actual immutable merged Pages commit URL. Never invent a future commit pin.
The parent coordinates authoritative contract, Pages deployment and profile
integration; a local source reference does not establish live publication.
Legacy schema-1 contracts without these extensions still validate.

## Ownership

- `emulebb-tooling` owns the contract, validator, and deterministic organization
  profile renderer.
- `emulebb.github.io` owns presentation, locale templates, root-site deployment,
  and the stable `install.ps1` entrypoint.
- `emulebb/.github` owns the generated `profile/README.md` artifact and validates
  it against the tooling contract.
- Each repository publishes itself. Cross-repository automation may check drift
  or open a change, but must not push directly into another repository.

## Repository scope

The profile lists eMuleBB Rust and its support repositories first. The
inventory includes the build and test tools, documentation, website,
organization profile and both pinned port mapping libraries. Use the
`active-stable`, `active-beta` and `active-support` entries for routine
repository and Dependabot reviews.

The compatibility section links to the archived MFC client, stock eMule
and the official aMule and eD2K server sources. Keep the external projects
in `compatibility_references`. The MFC `0.7.3` Suite
bundle and its matching aMuTorrent artifact belong in release history.

## Publish a Stable release on emulebb.org

The production website is [emulebb.org](https://emulebb.org/). GitHub Pages
serves the root site and the Tooling documentation under `/emulebb-tooling/`.
Topic-branch workflow runs validate the changes without deploying them.

1. Once the numbered Rust release is public on GitHub, verify its exact tag
   and published assets. Advance `products[emulebb-rust].published_version`
   in the Tooling contract to that version. Use published release data for
   the site's package links. Keep the previous Stable version on the site
   until the new tag and its links resolve.
2. Integrate the matching Tooling documentation and contract. Confirm the
   GitHub Pages documentation deployment succeeded. In the root site's
   checkout, run `python tools/refresh_stable_assets.py VERSION`, using the
   numbered version without a tag prefix. This records the assets for the
   public Stable release in `content/stable-assets.json`. Pin the root-site
   and organization-profile validation workflows to the integrated Tooling
   commit, regenerate their outputs, then integrate those changes. Confirm
   the **Deploy organization website** job succeeded on `main`.
3. Open [Downloads](https://emulebb.org/downloads/) on the public domain.
   Confirm its version matches the published Stable tag, a representative
   package link resolves directly to the correct asset, and the setup link
   opens the matching guide. Check the
   [inventory](https://emulebb.org/emulebb-tooling/reference/ED2K-PROJECT-INVENTORY/),
   [feed](https://emulebb.org/emulebb-tooling/reference/ed2k-inventory/feed-v1.json),
   and [legacy MFC address](https://emulebb.org/emulebb-tooling/products/emulebb-mfc/)
   in production after changes to those routes. Record the deployed revisions
   and any failed checks in the release issue.

## Validation

Validate the contract from `emulebb-tooling`:

```powershell
python helpers\public-presence.py validate
```

Render or check the organization profile from a workspace containing the
optional `public-presence` profile:

```powershell
python helpers\public-presence.py render-org-profile --output ..\emulebb-org-profile\profile\README.md
python helpers\public-presence.py check-org-profile --input ..\emulebb-org-profile\profile\README.md
```

The root site consumes the same manifest during its own build. Its CI checks
tooling documentation links, renderer output, static-site rules, and the stable
installer checksum before publishing a GitHub Pages artifact.
