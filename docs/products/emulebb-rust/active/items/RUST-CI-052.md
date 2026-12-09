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
- Report constrained-container, named platform, and physical low-end results
  with their own evidence. Identify the actual CPU, memory and swap budget for
  every resource comparison.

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

### Exact-head Windows rerun

At Rust `ec6618935d560419f15f73eb9b91cc970d922c6d`, the 100,000-file Windows
run reproduced the first post-scan count timeout. Both catalog rebuilds
logged completion. The request `GET /library/files?view=shared&limit=1&countTotal=true`
hit the 10-second limit. The client observed a timeout after 10.031 seconds. Scan-status requests peaked at
34.7 ms. The harness recorded no mixed-load phase and stopped the daemon
through REST with exit code zero. The retained report is
`reports/workstreams/ipv4-callback-refusal/shared-library-io/rust-shared-library-io-20261202T040633Z-13820.json`.

The retained timing covers the request as a whole. Distinguishing a wait
for the SQLite connection from initial projection refresh and counting
requires stage timing on a fresh profile.

The December 9 Windows run at Rust `c0219761` captured that breakdown on a
fresh profile. After hashing 100,000 files (10,485,760,000 bytes), the client
timed out at 10.019 seconds. The daemon completed in 16.520 seconds, with
15.209 seconds in presence projection, 1.273 seconds in name projection, and
33 milliseconds in the exact SQL count. SQLite connection wait was under
1 millisecond, and scan-status requests stayed under 38 milliseconds. The
receiver stopped cleanly before mixed load. Retain the 10-second gate and
measure the first upload-statistics sort separately when changing when
its indexes are refreshed. [Windows timing](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7559932261)

The follow-up at Rust `7627f38a` used the same fresh 100,000-file workload.
The exact count returned in 4.489 seconds, and the first upload-statistics
page returned in 0.229 seconds, both measured at the REST client. All 25
library traversals, four watcher operations, and the unchanged reload
passed. The mixed workload reproduced the separate 3-second timeout on
the download-detail read. The last sample showed 5,160,960 bytes present
and zero verified, and both daemons exited cleanly. A controlled test held a
root commit open and reproduced the timeout. A dedicated read-only WAL
connection allowed download details, parts, and transfer counts to read a
committed snapshot during the write. [Follow-up receipt](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7561994577) ·
[Contention reproduction](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7562667569)

The full Windows x64 campaign passed at Rust `cb4cc84d` with Harness
`e7fd7dd1`. It hashed all 100,000 files, traversed the library, passed all
watcher phases, and verified 64 MiB of delivery during mixed load. The
REST client measured 4.731 seconds for the first exact count and 0.198
seconds for the first upload-statistics page. All 315 pre-retirement
download-detail reads returned HTTP 200, with zero timeouts. The final
restart restored all 100,000 shares and preserved the 100,000 retained jobs
after the fixture job and its output were removed. The one-CPU Linux
container tiers and their Kad witness remain open. [Full Windows receipt](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7564882835)

The earlier Windows mixed-transfer action at `ec661893` verified
a 64 MiB delivery while polling both upload endpoints on both daemons.
It completed 2,422 reads with zero errors or 503 responses. The slowest
page took 153 ms, and both upload lists recovered. This action used an
empty-library preflight and measured only the transfer and polling workload.
The report is
`reports/workstreams/ipv4-callback-refusal/shared-library-io/rust-mixed-transfer-20261202T042425Z-13880.json`.

Predecessors [#155](https://github.com/emulebb/emulebb-rust/issues/155), [#298](https://github.com/emulebb/emulebb-rust/issues/298). [Foundation contract](../../design/PUBLIC-FOUNDATION.md)

## Unattended seeding witness

The joined witness from audit intake `WORK-0022` belongs here. It follows the
current checkpoint and precedes the combined Search and Queue delivery.
Select one exact source and package set with fresh isolated profiles.
[RUST-CI-031](RUST-CI-031.md) owns independent case admission and
[RUST-CI-006](RUST-CI-006.md) owns combined interoperability.

1. Start with a small local topology, a verified rare item, and an ordinary
   comparison cohort. Reuse the maintained Rust/MFC cross-client source
   lifecycle fixture for the eD2K publication, withdrawal and reconnect
   stages. Retain applicable stock and official aMule counterpart identities.
2. Join eligibility, send or acknowledgement where supported, discovery by
   a fresh independent peer, inbound request, upload queue admission, and
   receiver-verified completion. Record separate results for eD2K and Kad.
   Repeat independently after a reconnect and after a process restart.
   Retain the first unavailable transition and its owner when a chain stops.
3. Include a controlled withdrawal and bounded queue pressure. Show that an
   unrelated transfer progresses and ordinary REST reads remain responsive.
   Record first discovery latency, resource budgets, refusal and recovery,
   graceful exit, and the verified data retained at restart.
4. Run the Windows 100,000-file workload with the cold exact count retaining
   its 10-second benchmark. Record ordinary first and late keyset page cost
   during active verified transfers separately. Attribute a recurring exact
   count timeout to database admission, projection refresh or count where
   measured. Use the existing Harness rather than replacing its benchmark.
5. Replay one CPU and no swap on Linux with 512 MiB and 50,000 files, then
   1 GiB and 100,000 files. Record package and receiver identities before
   comparing resource modes. Keep physical low-end evidence separate.

The prior private GNU comparison failed during archive production before
either workload arm ran. The prior Linux/REST run failed Clippy before its
replay. Resume at those failing gates for the selected revision and carry
matching scoped receipts forward. [Private GNU archive](https://github.com/emulebb/emulebb-rust/actions/runs/47105707110/job/144250846179) ·
[Linux/REST preflight](https://github.com/emulebb/emulebb-rust/actions/runs/47105706858/job/144251289239)

The newer [50,000-file run](https://github.com/emulebb/emulebb-rust/actions/runs/47602515424)
at Rust `27d5902a29c125005b27e3b5771d05ce88454a55` produced the GNU amd64
archive. Its downloaded SHA-256 matches both arm reports at
`abdfe74a7fe97c5dcd094f151c4e26df8dcddc589619d405fd6d7680faa69d56`.
Both arms verified one CPU, 512 MiB, zero swap and no OOM events. Each
stopped in the empty-library negative control. The start command was
accepted, but all eight observations remained queued for sources with zero
bytes present or verified. The two daemon processes shut down cleanly in
each arm. The failure occurred before the populated library workload and
provides no fixed-versus-adaptive result.
Resume with that preflight on a source-matched archive for the selected
revision. Check whether the current eD2K admission retry changes restore
source progress before starting the full workload.

The December 9 scheduled comparison again stalled before its first verified
byte, with two occupied preparation slots and zero active payloads. The
retained logs lacked the selected job IDs. The instrumented GNU amd64 replay
at Rust `c23390ba` identified the owners under one CPU, 512 MiB, and zero
swap. Four older jobs held the two slots in pairs for about 44.6 seconds
per Kad lookup and returned no sources. Two more acquired the slots before
the deadline. Probe job 100001 received no slot, made no direct peer attempt,
and acquired zero payload bytes. Both daemons exited cleanly.
[Scheduled run](https://github.com/emulebb/emulebb-rust/actions/runs/48246680804) ·
[Instrumented replay](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7565517299)

Give jobs with remembered direct candidates prompt preparation while
preserving fairness for jobs that need discovery and retaining Kad's
lookup window. Compare Kad off and on with the same direct hint and resource
limits, then qualify the full 100,000-job cohort with verified transfer
overlap.

The December 9 GNU amd64 replay at Rust `6a48ef48` and Build Tests `43bbebfe`
passed the empty-library preflight under one CPU, 512 MiB, and zero swap. The
probe received remembered-source admission, completed the SHA-256-verified
64 MiB payload, and passed the negative overlap control. The paced fixture
recorded 127 acknowledged and persisted publications in each of the three Kad
families, including 63 per family at high occupancy. Neither daemon exited with
an error, and the kernel recorded no OOM events.

The populated run hashed all 50,000 files (5 GiB), passed the four watcher
phases and reused all 50,000 files on the no-change reload. The coupled transfer
started and received 1,105,920 bytes. The first library cursor read then failed
because the harness passed a valid collection envelope to its single-object
reader. This replay has no populated-run completion or restart receipt.
Local report `reports/linux-containers/library/f408d90b28b84adfa0a740a39262889b/container-result.json`.

### Full constrained Linux passes

Rust `6a48ef48`, Build Tests `5cf1c8ef`, Builder `ae8188fc`, and Tooling
`388b56f6` passed both GNU amd64 workload tiers. Both used archive
SHA-256 `b88455b4c4c36ac52fba564df448b945480beb496acbad7c6be34dfa443dbeb0`,
one CPU, zero swap, and 100,000 retained download jobs. Each completed an
owned 64 MiB transfer with a matching SHA-256, all four watcher phases, and
final restart recovery of the catalog, storage, and retained-download cohort.
Neither run recorded a REST error or a kernel OOM event.

| RAM | Shared files | Transfer overlap observations | Cursor traversals during hashing / total | Successful upload-list reads | Kad targets persisted per family after restart |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512 MiB | 50,000 | 2 | 3 / 60 | 1,968 | 107 |
| 1 GiB | 100,000 | 4 | 5 / 59 | 1,972 | 98 |

- `reports/linux-containers/library/e2096ac6ee7f453090b90e68c11afadf/report.json`
- `reports/linux-containers/library/75e9e428b8d94e1ab82ce56ca9c6b126/report.json`

### Shared-root reload under active serving

During verified serving, time bounded authenticated reads and ordinary
mutations through recursive root expansion, one large directory, a
superseding reload, and graceful stop. Record queue and scan progress
independently and link the [watcher recovery cases](RUST-REF-010.md) for
filesystem-specific proof. Keep the existing 100,000-file count benchmark.
The aMule control-channel change supplies a comparison case.
[aMule reload responsiveness](https://github.com/amule-org/amule/pull/2731)

Treat the draft aMule keyword-store capacity expansion as a separate
scaling hypothesis. If measured inbound capacity pressure warrants it,
compare real memory, admission and eviction at the current limit before
proposing a change. Keep outbound publication scheduling separate.
[Draft aMule capacity proposal](https://github.com/amule-org/amule/pull/1870)

### Interrupted download recovery

Under [the durable content and job contract](RUST-REF-026.md), qualify
eligible source retention through a corrupt completion recheck and idle
disconnect. Measure retry timing and verify eventual progress before
adjusting either retry scheduler. Separately fill and recover the target
filesystem during a write. Verify retained good bytes, release of
provisional work, resumption on the same job and preservation of an
operator pause. Keep final-delivery disk exhaustion as its own witness.
[Source continuity](https://github.com/amule-org/amule/pull/2551) ·
[Mid-write space recovery](https://github.com/amule-org/amule/pull/2659)

## Reconnect and restart serving proof

Use independent observers and the existing mixed-load campaign for the
SERVER-09, PEER-05, PEER-06, PEER-12 and KAD2-10 witnesses. Exercise rare
and control files under the same load. Record offer or publish, eligible
acknowledgement where applicable, independent discovery, admission and
receiver-verified bytes as separate events. Repeat after reconnect and
after process restart. Keep the existing 100,000-file Windows tier and
constrained Linux tiers. Record exact artifacts, control-plane cost and
restored queue behavior. [#351](https://github.com/emulebb/emulebb-rust/issues/351) · [#95](https://github.com/emulebb/emulebb-rust/issues/95) · [#458](https://github.com/emulebb/emulebb-rust/issues/458) · [#164](https://github.com/emulebb/emulebb-rust/issues/164) · [#31](https://github.com/emulebb/emulebb-rust/issues/31)
