---
search:
  exclude: true
---

# emulebb-mfc Agent Policy

Read the [Workspace Policy](../../../WORKSPACE-POLICY.md) first. This annex
governs MFC diagnostics, parity and supporting builds.

## Lifecycle And Source

- Use `workspaces\workspace\app\emulebb-main` as the MFC diagnostics and
  parity worktree. `repos\emulebb` is the branch-store anchor.
- Limit changes to instrumentation, deterministic test controls, parity
  evidence and buildability needed for the harness. Preserve product and
  protocol behavior. MFC product evolution and release work are outside this
  lane.
- Use `emulebb-community-baseline` as the frozen, instrumented stock eMule
  0.72a reference. Preserve the recorded stock base and its runtime behavior.
- The first post-community commit remains the global source-encoding
  normalization commit. Put changes at the earliest layer where they are true.

## Compatibility And Build

- Preserve stock/community eMule eD2K/Kad semantics and default behavior.
  Protocol-adjacent changes need explicit parity evidence.
- Build, validation, tests, and packaging use `repos\emulebb-build` and
  `python -m emule_workspace`. Do not invoke MSBuild directly from the app or
  tests tree.
- Every app code change rebuilds `Debug|x64`, `Release|x64`, and diagnostics
  `Release|x64` before commit. The active C++ baseline is C++17 with MSVC
  `v143`. `v145` is probe-only, not a release baseline.

```powershell
python -m emule_workspace build app --variant main --config Debug --platform x64 --build-output-mode ErrorsOnly
python -m emule_workspace build app --variant main --config Release --platform x64 --build-output-mode ErrorsOnly
python -m emule_workspace build app --variant main --config Release --platform x64 --build-output-mode ErrorsOnly --diagnostics
```

- The active matrix has no Win32. Build support is x64 and ARM64; shared test
  execution remains x64-only. Toolset probes flow through orchestration rather
  than hardcoded project changes.
- Debug uses `RuntimeLibrary=MultiThreadedDebug`,
  `Optimization=Disabled`, `IncrementalLink=true` for executables, and
  `DebugInformationFormat=ProgramDatabase`. Release uses
  `RuntimeLibrary=MultiThreaded`, speed optimization,
  `FunctionLevelLinking=true`, `IntrinsicFunctions=true` where applicable,
  `IncrementalLink=false`, and
  `LinkTimeCodeGeneration=UseLinkTimeCodeGeneration`. Active compiled targets
  use `BufferSecurityCheck=true` and `MultiProcessorCompilation=true` where
  structurally applicable.

## Runtime Artifact Names

- Logs remain `emulebb.log`, `emulebb-verbose.log`,
  `emulebb-crt-debug.log`, `emulebb-startup-errors.log`,
  `emulebb-diagnostics-packet.log`,
  `emulebb-diagnostics-upload-slot.log`,
  `emulebb-diagnostics-download-slot.log`,
  `emulebb-diagnostics-bad-peer.log`, `emulebb-diagnostics-kad.log`,
  `emulebb-diagnostics-startup.trace.json`, `emulebb-performance.csv`,
  `emulebb-performance.mrtg`, `emulebb-performance-data.mrtg`, and
  `emulebb-performance-overhead.mrtg`.
- Current common diagnostic events use retained v2 run segments named
  `emulebb-mfc-diag-<processId>-<runId>-<segmentId:06>.jsonl` plus the atomic
  `emulebb-mfc-diag-health.json` writer-health sidecar. The fixed
  `emulebb-diagnostics-diag.log` name is retired for current runs.
- Rotated logs insert `-YYYYMMDD-HHMMSS` before the extension. Dumps use
  `emulebb-dump-YYYYMMDD-HHMMSS-pid<PID>-mini|full.dmp` and
  `emulebb-crash-YYYYMMDD-HHMMSS-pid<PID>.dmp`.
- Test suites publish timestamped run directories plus `<suite>\latest` and
  `<suite>-result.json`, `<suite>-result.partial.json`, and
  `<suite>-summary.json` leaves.

## Live Path Scope

For mixed-client harness rules, read the
[Harness And Live Policy](../../../reference/HARNESS-LIVE-POLICY.md).
Community/baseline/aMule clients remain short-path. Deep-path and folder-mounted
VHD scenarios are eMuleBB-only.
