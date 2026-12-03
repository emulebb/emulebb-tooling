---
id: RUST-CI-053
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/352
title: Qualify live upload and REST during SQLite writer contention
status: DONE
priority: Major
category: ci
labels: [rust]
milestone: rust-v0.1.0-beta.3
created: 2026-11-23
source: Public Foundation Round One backlog cutover
---

# RUST-CI-053 - Qualify live upload and REST during SQLite writer contention

The registered Windows campaign held a synthetic SQLite write transaction for
1,357 ms while a single admitted eD2K upload request remained active. The
peer received 3,072 verified bytes after a paced wait of 1,293 ms with a
2,048-byte/s cap. An authenticated `GET /api/v1/app` passed OpenAPI
validation during the same lock. Fresh upload requests consult shared
metadata during admission, so the fixture admits the request before taking
the lock and witnesses the continued transfer.

The harness submitted 65 friend writes under the lock. One returned HTTP 503
`PERSISTENCE_BUSY`. The other 64 reconciled with SQLite after release and
survived a graceful daemon shutdown and profile reopen. The full campaign
exercised 90 routes and completed with graceful teardown.

The report is `reports/rust-rest-openapi-ci/20261201T125024Z/report.json`.
Reproduce with `python -B -m emule_workspace test rust-rest-openapi
--workstream ipv4-callback-refusal` from the selected Builder checkout.
The source bundle uses Rust `e12291bb`, Build Tests `a93c695e`, Builder
`55e972b`, and Tooling `85e7d5a3`. The report records the exact Rust
revision, executable digest, and registered runtime stage.
[Closure and exact source bundle](https://github.com/emulebb/emulebb-rust/issues/352#issuecomment-7311857925)

Predecessors [#155](https://github.com/emulebb/emulebb-rust/issues/155). [Foundation contract](../../design/PUBLIC-FOUNDATION.md)
