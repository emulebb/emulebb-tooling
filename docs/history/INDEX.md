# History Archive

This is the curated provenance index for documentation intentionally retained
on the current branch. It does not determine current product direction or
workflow state.

## eMuleBB MFC

The original Windows desktop client and its manuals are archived. The
[eMuleBB MFC archive](MFC-ARCHIVE.md) links to release
`0.7.3`, the frozen REST contract, the old manuals, and the GitHub repository.

## Retained evidence

- [Source lineage changelog](HISTORY-CHANGELOG.md) and
  [0.70b versus 0.72a comparison](HISTORY-070-VS-072.md).
- [Closed Rust issues](https://github.com/emulebb/emulebb-rust/issues?q=is%3Aissue+is%3Aclosed)
  and [audit provenance](#rust-audit-provenance).

- [Rust package tests from December 2026](RUST-PACKAGE-TESTS-2026-12.md).

## Rust audit provenance

Intake revision `574b44386f32e0d73ab561034d59042011cd4646` recorded 55
original sources and 435 findings. The archive validator matched all 48
archived originals and seven originals retained in place.

The separately retained audit archive contains
`AUDIT-SOURCE-LINEAGE-574b4438.json`, with SHA-256
`f8c5710c79a87c374f0b4a2fb5ec0172004c1df080498b9cebabf5c6847d373b`.
It maps every `SRC` ID and its `FND` IDs to the exact original digest and
location. Raw operator notes remain in their original storage.
[Earlier audit reconciliation](https://github.com/emulebb/emulebb-rust/issues/268)

| Intake reference | Verified canonical disposition |
| --- | --- |
| `SRC-0019` · `FND-0078` | [#273](https://github.com/emulebb/emulebb-rust/issues/273) closed with [merged PR #408](https://github.com/emulebb/emulebb-rust/pull/408) and the [archived RUST-BUG-171 record](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/history/items/RUST-BUG-171.md). |
| `SRC-0033` · `FND-0198` | The archived changelog finding points to the [Rust release helper](https://github.com/emulebb/emulebb-rust/blob/27d5902a29c125005b27e3b5771d05ce88454a55/tools/nightly_release.py#L496) and [published December 5 notes](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.0-beta.2.nightly.20261205.g27d5902a). |
| `SRC-0054`, `SRC-0055` · `FND-1049`, `FND-1050` | The source lineage records two private operator references retained in their original storage. |
| `SRC-0048` · Phase 2 and Phase 3 selection | [RUST-FEAT-157](https://github.com/emulebb/emulebb-rust/issues/410) owns the confirmed distribution split and evidence requirements. Individual target proofs retain their own owners. |
| `PX-02`, `PX-03`, `PX-04` | [RUST-CI-006](https://github.com/emulebb/emulebb-rust/issues/31) records incorporation, exact source identity and the first missing proof. |
| `ARCH-01` | [Architecture](../products/emulebb-rust/design/architecture.md) records the crate dependency graph and SQLite schema verified at Rust `89866fb6`. |
| `API-01` | [RUST-REF-027](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-REF-027.md#http-413-source-reproduction) records native request limits, checked OpenAPI and the remaining staged-daemon witness. |
| `BOARD-480`, `BOARD-481`, `BOARD-482`, `BOARD-483`, `BOARD-485` | [Project #3](https://github.com/orgs/emulebb/projects/3) contains the five open Rust protocol issues, each as Todo in Phase 0. |
| `DB-03` | [Public Foundation](../products/emulebb-rust/design/PUBLIC-FOUNDATION.md) distinguishes a reported zero in search evidence from supported download geometry. [RUST-REF-026](https://github.com/emulebb/emulebb-rust/issues/430) owns content and job identity. |
| `DEP-01` | [RUST-CI-032](https://github.com/emulebb/emulebb-rust/issues/258) records the standalone fuzz lock correction and evidence. |
| `PLATFORM-01` | [RUST-FEAT-157](https://github.com/emulebb/emulebb-rust/issues/410) records the published native package proofs and separates them from the planned Debian OCI cutover. |
| `SET-01` | [Settings Target](../products/emulebb-rust/design/SETTINGS-TARGET.md) and its inventory reflect the 63 public keys and override-only persistence verified against Rust `fc648818`. |
| `WORK-0013`, `WORK-0014` | [Kad source types](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-BUG-244.md#related-source-type-decision) and the [peer upload-start Bug #502](https://github.com/emulebb/emulebb-rust/issues/502) own the remaining proof and implementation work. |
| `WORK-0022` | The [unattended seeding witness](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-CI-052.md#unattended-seeding-witness) carries the action, scope and acceptance. |
| `WORK-0024` | [RUST-REF-027](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-REF-027.md#phase-2-candidate-scope) records the locally verified delayed Library save fix and the remaining delivery gate. |
| `WORK-0025`, `WORK-0026` | [Overview and sharing](https://github.com/emulebb/emulebb-rust/issues/495) and [phone administration](https://github.com/emulebb/emulebb-rust/issues/496) carry the accepted scope. [Release Scope](../products/emulebb-rust/RELEASE-SCOPE.md#desktop-and-phone-workflow-delivery) owns the delivery order. |

## Removed Detail

Dated reviews, audits, superseded execution plans, retired product trees,
duplicate ledgers, abandoned ideas, and legacy MFC item specifications were
removed from the current tree after consolidation. They remain recoverable from
Git commit `191c7c4dcf615e67fc89b3f24d44da951a4ef6ee`.

The retired `stale/v0.72a-experimental-clean` branch and its former local path
are historical reference sources only. They are not active branch targets,
managed worktrees, validation baselines, or proof of behavior on current
`main`.
