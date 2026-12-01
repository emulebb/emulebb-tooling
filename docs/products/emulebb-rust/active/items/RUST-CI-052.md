---
id: RUST-CI-052
workflow: github
product: emulebb-rust
phase: Phase 0
github_issue: https://github.com/emulebb/emulebb-rust/issues/351
title: Qualify the Rust foundation under sustained mixed load
status: OPEN
priority: Major
category: ci
labels: [rust]
milestone: rust-v0.1.0-beta.3
created: 2026-11-23
source: Public Foundation Round One backlog cutover
---

# RUST-CI-052 - Qualify the Rust foundation under sustained mixed load

> Workflow status is tracked in GitHub: https://github.com/emulebb/emulebb-rust/issues/351. Project #3 owns placement.

The foundation keeps mixed transfers, watched-library changes, bounded reads, and persistence responsive on large profiles. The retained capacity runs cover fixed workloads. This issue qualifies resource growth and durable progress over time.

## Acceptance

- Record the exact source bundle, isolated profile, duration, workload and resource limits before the run.
- Use the persisted Harness to overlap verified payload progress, watched-library mutation and scans, paged REST reads, and SQLite writes.
- Compare warm and final memory, queue latency and progress samples against the declared limits. Verify durable state after graceful stop and restart and retain one report.

## Adaptive persistence evidence

Rust `ce8a41e4` passed the 512 MiB and 1 GiB GNU container campaigns with one
CPU and swap disabled. Both exercised 100,000 retained download jobs, verified
transfer progress, and upload list polling during library changes. The 512 MiB
campaign completed 1,488 list reads and the 1 GiB campaign completed 1,516. Both
recovery checks passed. Reports include daemon memory, CPU, verified throughput,
and page latency.

- `reports/linux-containers/library/94e9cf1304394726b91d796574798138/report.json`
- `reports/linux-containers/library/93fdb9bfd1444f92ab741f7751f21938/report.json`

The Windows mixed-transfer action passed with 2,322 list reads and a verified
64 MiB delivery. The receiving daemon resolved 64 MiB and eleven worker slots
at startup and used five concurrently. The tracked-worker regression exercised
eight slots with a four-slot resident-manifest cap. The focused Windows report is
`reports/workstreams/ipv4-callback-refusal/shared-library-io/rust-mixed-transfer-20261201T201508Z-4044.json`.

The full Windows library campaign finished hashing 100,000 files and timed
out on the exact shared-library count before reaching mixed load. Its report is
`reports/workstreams/ipv4-callback-refusal/shared-library-io/rust-shared-library-io-20261201T195410Z-15988.json`.
Physical low-end device evidence is pending.

Predecessors [#155](https://github.com/emulebb/emulebb-rust/issues/155), [#298](https://github.com/emulebb/emulebb-rust/issues/298). [Foundation contract](../../design/PUBLIC-FOUNDATION.md)
