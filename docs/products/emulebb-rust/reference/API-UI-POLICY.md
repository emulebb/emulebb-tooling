# emulebb-rust API And UI Policy

This task-routed annex applies only to `/api/v1`, REST routes, DTOs, OpenAPI,
controllers, or the embedded SPA WebUI.

- The [native OpenAPI contract](../api/REST-API-OPENAPI.yaml) is authoritative
  for Rust. [MFC REST lineage](../../../history/MFC-ARCHIVE.md#rest-contract-lineage)
  documents the separate frozen contract.
- The [Public Foundation](../design/PUBLIC-FOUNDATION.md) owns the first-party
  native contract. Resolve inconsistent names, identifiers, units and
  invariants before freezing it. Use the current interface directly.
- REST and WebUI can change together, including breaking route or DTO changes.
  Update daemon code, OpenAPI, validators, embedded SPA models, and tests in
  the same change. Verify actual daemon responses against OpenAPI and reject
  retired input through current-contract validation. Remove old routes,
  aliases, compatibility shims, and legacy mappings.
- Organize the first-party contract around durable system/settings, network,
  unified search/result, transfer, library/sharing, and index domains. Live,
  indexed, and hybrid results share one provenance-bearing canonical model.
- Future Torznab and qBittorrent routes use their native paths on the same HTTP
  listener but translate through canonical services. They do not own parallel
  transfer or index state. The qBittorrent adapter implements only the subset
  required by supported Arr workflows.
- The embedded SPA is an operations console. Do not grow a desktop-GUI mirror
  or an internal automation-rule engine; external controllers own selection,
  scheduling, and post-processing.
- The supported listener default is `0.0.0.0:20017` on every product platform
  and package. Explicit listener settings remain authoritative. Every first-party and compatibility
  route family requires authentication and bounded request handling appropriate
  to that protocol.
- Do not bump `apiVersion` or REST `contractVersion` without a deliberate
  contract-freeze or release-boundary decision.
