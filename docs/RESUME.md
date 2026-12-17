# eMuleBB Resume Handoff

This handoff records session context (not policy). Follow the [Workspace Policy](WORKSPACE-POLICY.md).

## Public foundation round one

[Rust PR #349](https://github.com/emulebb/emulebb-rust/pull/349) merged at [7c0e5fbe](https://github.com/emulebb/emulebb-rust/commit/7c0e5fbee9adb9fcbcdbb21918e1be42268a6bff). The registered full local
validation and hosted PR checks passed on the consolidated head.
The [foundation contract](products/emulebb-rust/design/PUBLIC-FOUNDATION.md)
owns fresh-profile behavior. The [proof index](https://github.com/emulebb/emulebb-rust/issues?q=is%3Aissue+is%3Aclosed)
links the five retired work records to exact evidence.

Companion PRs and source pins

- [Builder #68](https://github.com/emulebb/emulebb-build/pull/68) `00ef9423`.
- [Harness #114](https://github.com/emulebb/emulebb-build-tests/pull/114) `4a1834c4`.
- [Tooling #194](https://github.com/emulebb/emulebb-tooling/pull/194) `ac860975`.

## Follow-up

- [RUST-CI-052](https://github.com/emulebb/emulebb-rust/issues/351) Qualify the Rust foundation under sustained mixed load.
- [RUST-CI-053](products/emulebb-rust/active/items/RUST-CI-053.md) Qualify live upload and REST during SQLite writer contention.
- [RUST-CI-054](https://github.com/emulebb/emulebb-rust/issues/353) Qualify final-block takeover latency and aMule interoperation.
- [RUST-CI-055](https://github.com/emulebb/emulebb-rust/issues/354) Qualify Kad checkpoint cadence and import-only lifecycle.
- [RUST-REF-025](https://github.com/emulebb/emulebb-rust/issues/350) Replace Chrono with time.

Package publication remains on hold. Prior fixed-load and physical-capacity
receipts apply to the revisions recorded in their proof entries.

## Pending overnight validation for `ipv4-callback-refusal`

Follow the [local validation schedule](reference/PM-COORDINATION-POLICY.md#local-validation-schedule).
The last tested baseline is Rust `ec6618935d560419f15f73eb9b91cc970d922c6d`,
Builder `605b20690c5d6d33ca19d4bb93c298bd19ccbf98`, Harness
`f2aa581f204a38dfca7c12ef31dfc7c3344cd892`, and Tooling
`b82633425d04b52ee179c5faaf870a4aa8522b6d`. These are evidence references.
Record the full, clean revisions actually selected before each new run.

1. **Windows catalog timing. Pending instrumentation.** Measure admission
   queue wait, SQLite connection acquisition, projection refresh, and exact
   count separately for the first post-scan shared-library page. Use focused
   Windows checks for the instrumentation during the day. Stage the instrumented
   revision, then run the existing campaign overnight. Budget 30 minutes for
   the campaign plus staging and teardown. Keep the existing 10-second request
   deadline. Capture stage timings even if the client times out.
   [Prior evidence](https://github.com/emulebb/emulebb-rust/issues/351)

   ```powershell
   python -B -m emule_workspace build clients --client emulebb-rust --workstream ipv4-callback-refusal --config Release --platform x64
   python -B -m emule_workspace test rust-shared-library-io run --timeout-seconds 1800 --workstream ipv4-callback-refusal --config Release --platform x64
   ```

2. **Fixed versus adaptive container comparison. Pending harness inputs.**
   The current Builder container command couples file count and RAM and lacks
   a fixed-limit selector. Prepare a harness-only way to hold the fixture
   constant and select the fixed 8 MiB/four-work-unit baseline or adaptive
   limits. Run both arms at each of 512 MiB and 1 GiB with one CPU and swap
   disabled. Record the exact GNU archive digest, selected revisions, resolved
   commands and estimated durations before admitting the runs. Compare verified
   progress, queue latency and 503s, memory, CPU throttling, and durable state
   after restart. Preserve the existing campaign defaults.

[Previous handoff](https://github.com/emulebb/emulebb-tooling/blob/07c034bbe59462244015a00204b68df4213ad75f/docs/RESUME.md)
