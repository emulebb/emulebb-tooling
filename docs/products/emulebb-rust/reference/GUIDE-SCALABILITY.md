---
description: Compare measured library scans, download history and restart recovery on Linux and Windows with your own eMuleBB Rust workload.
---

# Scalability and recovery

A Linux x64 development build handled **100,000 shared files and 100,000
retained download jobs** with one CPU, 1 GiB of memory and no swap. A download
progressed while the daemon hashed files. After restart, the daemon reloaded
the catalog in about 46 seconds and preserved the download history.

**Retained jobs include history.** The [test profile](https://github.com/emulebb/emulebb-build-tests/blob/82d10a1605a3dab8f00c4e528804b4e0af2763f7/emule_test_harness/rust_shared_library_io.py#L4115-L4118)
held 99,000 completed jobs, 900 stopped jobs and 100 queued jobs. The test
measured one additional active transfer. It establishes no limit for
simultaneous transfers.

## Large libraries on Linux x64

Each row links to the measurements for a separate 0.1.1 development build.
The limits covered the entire test process tree. Both runs used one CPU,
zero swap and the same download history.

| Memory limit and result | Shared files | Initial scan | Warm catalog reload | Test duration |
| --- | ---: | ---: | ---: | ---: |
| [1 GiB](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7828461865) | 100,000 | 371.491 s | 45.909 s | 1,162.302 s |
| [512 MiB](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7828920846) | 50,000 | 216.324 s | 9.724 s | 656.613 s |

The [synthetic libraries](https://github.com/emulebb/emulebb-build-tests/blob/82d10a1605a3dab8f00c4e528804b4e0af2763f7/emule_test_harness/rust_shared_library_fixture.py#L42-L94)
used 80% 16 KiB files, 15% 256 KiB files and 5% 1 MiB files. A collection
of larger files can take much longer to hash at the same file count.
Warm reload measures how long it took to restore an existing catalog.

Both runs verified a 64 MiB download by SHA-256, detected changes in watched
folders and recorded no out-of-memory events. All 12,154 REST requests at
1 GiB and 6,695 at 512 MiB succeeded. An earlier 512 MiB attempt ran out of
memory while creating the test files. The retry limited pending disk writes
during preparation.

The [1 GiB workflow](https://github.com/emulebb/emulebb-rust/blob/fdb66c1f95e3c5ab362b5d91dc1d7215ac501159/.github/workflows/persistence-qualification.yml)
used Rust `fdb66c1f` and test harness `82d10a16`. The 512 MiB run used Rust
`182ffaf4` and [harness `e2a5fc04`](https://github.com/emulebb/emulebb-build-tests/blob/e2a5fc048ff01ae19160aed512ece7024af5a69c/emule_test_harness/rust_shared_library_io.py#L52-L58).
These are historical measurements. They do not certify a 0.1.2 release
package or predict how many files other peers can find.

## Can other peers find the files?

The [controlled schedule](https://github.com/emulebb/emulebb-rust/issues/720#issuecomment-8233119404)
used a 100,000-file library and a budget of 128 publication packets per
second. The daemon can send each record to ten destinations. With twelve
lookup requests per operation and 32 files sharing each keyword, the model
started all source publications in five hours and all keyword publications
in 24 hours. With a different keyword for every file, 86,073 source files
and 88,678 keyword files met those deadlines.

The experiment also tried sending to eight destinations. With ten lookup
requests, all 100,000 files met both deadlines. With twelve lookup requests,
92,427 met the source deadline. The model assumes successful delivery. The
number of files other peers can find depends on the network and the
contents of the library.

In a [five-minute private cold start](https://github.com/emulebb/emulebb-rust/issues/720#issuecomment-8225709598),
an independent client retrieved three distinct files by source lookup
and five others by keyword. The two sets had no overlap. None of five
files sampled at random from the whole library appeared in either query.
This run confirmed that the index could answer lookups. It did not
measure five-hour coverage.

In a [controlled retrieval test](https://github.com/emulebb/emulebb-rust/issues/720#issuecomment-8264676806),
an independent reader checked each hash by source and keyword. With retries
and 4,096 simulated indexes, both queries succeeded for all 100,000 files
at 5, 10 and 15 hours. With 256 indexes, the counts were 72,843, 80,583 and
86,638. These checkpoints measure simulated capacity under destination
pacing. They cannot establish continuous public availability.

A [six-hour private run](https://github.com/emulebb/emulebb-rust/issues/720#issuecomment-8266910035)
used one real index. The operator ceiling was 128 packets per second.
The effective budget stayed at two. Publication stalled near the end of
the first UDP verification period. In the first five hours, the highest
sampled counts were 687 files acknowledged by source and 611 by keyword.
These groups can overlap. The samples did not capture the exact totals
at the reset. None of twelve random file checks returned an answer.
The control queries still worked.

In a [second six-hour run](https://github.com/emulebb/emulebb-rust/issues/720#issuecomment-8286889401),
six test peers answered UDP verification requests. With the same library,
one index and the same packet budget, the daemon sent 1,810 STORE
packets in the final hour. The last sample before the five-hour reset
showed 940 files acknowledged by source and 617 by keyword. An hour
into the next interval, the counts reached 169 and 380 respectively.
Publication continued through two renewals, but none of the twelve
random checks returned an answer. An index acknowledgement alone
cannot tell you which files a search will find.

If publication stalls, [check Kad reachability](GUIDE-NETWORKING.md#when-kad-goes-quiet)
before changing the publication budget.

For a fresh measurement, keep the same Kad publisher running for at least
five hours. Read the
[completed interval](../api/GUIDE-API-CONSUMERS.md#check-kad-publication-and-buddy-service)
from the info log after the next scheduler wake. A missing event leaves
the final count unknown. Compare the source and keyword counts separately
with independent searches. A five-hour summary covers only part of the
24-hour keyword refresh period.

## Smaller systems and restart recovery

Three Linux runs lasted **30 minutes** each with one CPU, 256 MiB, no swap,
1,000 shared files and 1,000 retained jobs including 20 incomplete jobs.
Each reached the memory limit. Leave room for the operating system and other
services when sizing a device.

| Platform and result | Rust revision | Successful monitored GETs | 95th percentile latency |
| --- | --- | ---: | ---: |
| [x64](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7824488628) | `5829c5a0` | 540 | 1.38 ms |
| [Native ARM64](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7829908337) | `73452846` | 367 | 1.660 ms |
| [ARMv7 in QEMU](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-8112721713) | `8047ba09` | 1,088 | 25.699 ms |

All three preserved 9,728,000 verified bytes across restart and completed
a 24 MiB download with the expected SHA-256. A separate delivery failed when
the destination ran out of inodes. After the test freed inodes, the same job
delivered the verified file. The ARMv7 guest also completed 33 full passes
through the library during transfer. Actual ARM boards can behave differently.

A [128 MiB x64 trial](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-7826468201)
on Rust `5829c5a0` ran for ten minutes with 100 files and 100 jobs, including
two incomplete jobs. It verified restart and delivery. This smaller trial
does not establish a minimum RAM requirement.

## Transfers alongside other work

A [Windows test](https://github.com/emulebb/emulebb-rust/issues/473#issuecomment-8111080452)
on Rust `8047ba09` combined a verified 64 MiB transfer, 100,000 retained
jobs and Kad updates. Both local clients together completed 2,402 reads of
the upload and queue lists without polling errors.

A [separate Windows LAN test](https://github.com/emulebb/emulebb-rust/issues/351#issuecomment-8141039814)
on Rust `4c3f3277` used one logical CPU and one worker. Two observation
periods lasted about 21 minutes each. The daemon hosted zero Kad Buddies
in the first and four in the second. Seven small downloads across the two
periods and a transition check resumed at byte 10,240 and passed SHA-256
verification. These checks cover queueing and recovery during searches.
They give no sustained bandwidth estimate.

## Check your own workload

1. Choose a package in [Downloads and platforms](GUIDE-DOWNLOADS-PLATFORMS.md)
   and follow [Getting started](GUIDE-GETTING-STARTED.md). Add a dedicated
   sample folder in **Sharing** with file sizes typical of your collection.
2. Time the first scan. While it runs, check **Library** and watch a known
   download in **Downloads**. Record peak memory, available disk space and
   whether progress continues while you browse.
3. Stop the daemon cleanly and restart with the same profile. Time the
   catalog reload separately. Check that partial progress survives and
   compare the completed file with a known checksum.
4. Increase the shared file count and active transfers separately. If
   delivery fails on Linux, check both free space and free inodes on the
   destination filesystem before retrying the job.
