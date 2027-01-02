# emulebb-rust Persistence Policy

This task-routed annex applies only to persisted settings, metadata, database
schemas, or profile compatibility.

- Keep bootstrap TOML unchanged across releases. Preserve the existing keys
  and meanings. Put new operator controls in typed application settings. See [Settings, paths and CLI](../design/PUBLIC-FOUNDATION.md#settings-paths-and-cli)
  for the bootstrap and runtime configuration boundary.
- SQLite owns typed mutable settings and durable product state. Runtime-only sockets,
  timers, queues, and pending work remain in memory. Downloaded payloads, logs,
  and retained diagnostics remain files, not alternative settings authorities.
  The typed declarations in `emulebb-settings` define the setting keys, value
  types, defaults, and validity rules. OpenAPI 3.1 settings schemas are
  generated from those declarations. The Rust validator also checks
  relationships between settings when it validates a complete candidate.
- `server.met` and `nodes.dat` are read-only compatibility import inputs.
  The Rust client must never write them. [RUST-CI-055](https://github.com/emulebb/emulebb-rust/issues/354)
  tracks end-to-end qualification of the import and checkpoint lifecycle.
  Stock MFC and upstream fixtures have their own contracts.
- Review schema changes against the [Public Foundation](../design/PUBLIC-FOUNDATION.md).
  Align names, identifiers and invariants across SQLite, typed settings and
  public projections. Verify fresh creation, writes and restart with retained
  settings and library data when persistence changes.
- Stable 0.1.0 and 0.1.1 use schema 150 and support upgrades from schemas 147–149.
  Keep the floor at 147 until an explicit release decision changes it.
  Qualify the approved floor against each release
  candidate and record it in the release notes. The database stores a schema
  revision independently of the release version, so multiple releases can
  share a revision.
- Implement and test a forward migration for each one-revision schema change,
  including any saved settings conversion. A profile at revision 149 reaches
  revision 151 by running 149 to 150, then 150 to 151. Retiring an older
  revision requires updating `MIN_SUPPORTED_SCHEMA`, its migrations, and its
  fixtures together. The registry test checks the whole retained range.
  Profiles older than the floor require a fresh profile.
- Evolve SQLite and typed settings as needed. Every release must automatically
  upgrade supported profiles, including the previous Stable release, under
  the exclusive profile lease before starting normal services. Verify a
  recoverable backup of the SQLite database and any existing bootstrap TOML
  before changing either. A database created through offline settings can
  predate bootstrap creation. Preserve that absence in the backup and use
  the normal startup template for the upgraded profile. Carry existing
  bootstrap TOML forward byte for byte.
- The SQLite schema revision also versions the format of the saved settings
  overrides. The settings edit revision is a concurrency token. Preserve
  durable profile state and remap explicit overrides, including explicit nulls,
  in the same transaction as the relevant database migration. Keep unset values
  unset so the current build can resolve them using its current defaults,
  including computed defaults. The [schema 164 migration](../design/SETTINGS-TARGET.md#default-resolution)
  saves previously enabled network defaults to preserve startup behavior.
  Normal runtime requires the current schema.
  The eMule importer completes any required upgrade before applying the library
  archive to the current schema, under the same lease.
- Preserve the original backup across later Nightly upgrades. Recovery uses
  [manual restoration](GUIDE-GETTING-STARTED.md#shutdown-updates-and-rollback)
  with the matching earlier binary. Release qualification verifies forward
  continuity and migration safety.
- Fail visibly before writing an unsupported or newer profile. If backup or
  migration fails or is interrupted, prevent startup with mixed database and
  settings versions and explain how to recover. Keep the profile intact
  outside supported, verified forward migrations.
- [RUST-FEAT-063](https://github.com/emulebb/emulebb-rust/issues/234) owns the separate portability
  workflow for explicit source-version semantic export and fresh-target import.
- The [architecture](../design/architecture.md) owns internal domain boundaries.
  Durable state uses one SQLite schema and migration history.
- Python migrations in `repos\emulebb-build-tests` are backup-first internal
  support for known test and soak schemas only. They are not an end-user
  migration or recovery path and do not belong in product-facing guidance.
