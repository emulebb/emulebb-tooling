# emulebb-rust Persistence Policy

This task-routed annex applies only to persisted settings, metadata, database
schemas, or profile compatibility.

- Keep TOML limited to basic process/profile/service bootstrap configuration.
  Beta3 uses snake_case keys such as `bind_addr`, `api_key` and
  `web_root_dir`, with REST `20017`, P2P TCP `20019` and UDP `20020`.
  Preserve these keys and semantics across updates by default. Future changes
  need explicit contract review. The [Public Foundation](../design/PUBLIC-FOUNDATION.md)
  defines the coordinated DB, settings, CLI and REST contract.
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
- Select the oldest supported source release and its schema before publishing
  the first stable release. The supported upgrade window starts with the
  operator's approved release. Record the floor in its release notes. Release numbers
  identify builds. The database stores a separate schema revision, so multiple
  releases can share a revision.
- Implement and qualify one step per schema revision. A profile at revision 149
  reaches revision 151 by running 149 to 150, then 150 to 151. To move the floor
  to 150, raise `MIN_SUPPORTED_SCHEMA` and remove the step and fixtures for
  source revision 149. Keep the 150 to 151 step and qualify the oldest retained
  release against the candidate. The registry test checks that the retained
  steps cover every revision from the floor to the current schema. Profiles
  older than the selected baseline require a fresh profile.
- Startup upgrades supported database and settings versions under the
  exclusive profile lease, before starting normal services. Verify a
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
  including computed defaults. Normal runtime requires the current schema.
  The eMule importer completes any required upgrade before applying the library
  archive to the current schema, under the same lease.
- A nightly may upgrade a stable profile through a supported path under the
  same backup rules. Preserve the original stable backup across later nightly
  upgrades. Returning to the stable channel requires restoring that backup
  with the matching stable binary.
- Fail visibly before writing an unsupported or newer profile. If backup or
  migration fails or is interrupted, prevent startup with mixed database and
  settings versions and explain how to recover. Keep the profile intact
  outside supported, verified forward migrations.
- [RUST-FEAT-063](https://github.com/emulebb/emulebb-rust/issues/234) owns the separate portability
  workflow for explicit source-version semantic export and fresh-target import.
- The bounded-monolith product uses one SQLite database for client, future
  autonomous-index, and future adapter-owned durable state. Domain ownership is
  an internal code boundary, not a separate compatibility or migration domain.
- The future autonomous index persists observations until explicit operator
  deletion. It has no product TTL or configured capacity limit. On low disk or
  index-write failure, pause index writes and active discovery, keep normal
  client networking/transfers available, and expose a persistent fault.
- Python migrations in `repos\emulebb-build-tests` are backup-first internal
  support for known test and soak schemas only. They are not an end-user
  migration or recovery path and do not belong in product-facing guidance.
