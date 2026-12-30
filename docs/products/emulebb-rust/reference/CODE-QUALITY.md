# Rust Code Quality Policy

This task-routed annex applies only to Rust source structure, test placement,
refactoring, maintainability, or lint suppressions.

## Improving Touched Code

When changing Rust, look for a local improvement that makes ownership,
cancellation, error propagation or resource use easier to reason about.
Use idiomatic features supported by the pinned toolchain. Replace duplicate
logic and obsolete internal paths where the change is proportionate. Prove
behavior with focused tests and measure performance claims on representative
hardware. Keep unrelated cleanup out of the change.

## Responsibility-Based Structure

- Source length is advisory, never a validation limit.
- Organize modules around cohesive responsibilities and stable boundaries. Add
  a module for an independently nameable responsibility, lifecycle, protocol
  component, persistence concern, API mapping layer, or reusable subsystem.
  Keep crate roots and high-level orchestrators focused on wiring, ownership,
  and public re-exports.
- Do not split cohesive control flow merely to reduce length, and do not append
  unrelated behavior merely because no size limit exists.
- When changing mixed-responsibility code, extract the responsibility being
  changed when a better design is proportionate. Use the new design directly
  and remove superseded internal paths rather than adding legacy adapters.
  Preserve supported behavior and the
  [forward profile upgrades](PERSISTENCE-POLICY.md) across the change.

## Test Placement

- Small white-box tests for private helpers may stay in a local `#[cfg(test)]`
  module when proximity materially improves understanding.
- Substantial unit suites belong in a sibling `tests.rs` or a
  responsibility-focused `tests/` tree.
- Public, cross-module, lifecycle, and protocol behavior belongs in integration
  tests when the public surface provides equivalent coverage.
- Reusable fixtures and helpers belong in test-only support modules. Production
  code must not depend on them.
- Placement follows responsibility and scope, not line count. Move tests
  without losing assertions or coverage and commit the move separately from
  behavioral changes.

## Maintainability Advisories

- Large production files, test files, and inline test modules produce
  non-failing review prompts, not exceptions or refactoring mandates.
- Reports show changed Rust files first, then repository context. Output caps
  keep CI reviewable and do not create size or file-count limits.
- For a changed-file advisory, review whether the change adds an independently
  nameable responsibility. Cohesive large files need no allowlist or written
  size exception.

## Lint Suppressions

Fix warnings when practical. For deliberate protocol or orchestration cases,
use the narrowest `#[expect(..., reason = "...")]` on the affected item.
Permanent broad `#[allow(clippy::...)]`, dead-code, or unused-code suppressions
are not accepted.

## Memory Safety And System Calls

- Use safe Rust by default. Prefer a safe wrapper from a reputable, actively
  maintained crate such as Rustix when it preserves the required system-call
  semantics, target coverage, and failure behavior. Reuse an existing suitable
  dependency when available.
- A narrowly scoped `unsafe` system call is appropriate when it supplies a
  required guarantee or a significant, demonstrated benefit. Atomic
  no-replace file operations are an example when a filesystem workflow
  requires that guarantee.
- Confine raw calls and their argument validation to a small platform
  boundary. Expose a safe interface where the implementation can enforce all
  of its preconditions. Use a `SAFETY` comment at each call to explain the
  relevant ABI, buffer, ownership, lifetime, or concurrency invariants.
- Gate native calls on the platforms that provide them. Test the required
  semantics and failure paths, including unsupported systems or filesystems.
  Preserve the operation's atomicity and durability requirements in any
  fallback. Keep the existing unsafe-operation and safety-documentation
  lints in force.

## Policy Maintenance

Machine-readable policy records describe current enforceable state only. Keep
feature history, test inventories, previous values, and cap-change narratives
in Git history or tracked item records, not `policy/rust-client.toml`.
