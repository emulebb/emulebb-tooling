# emulebb-rust Protocol Policy

This task-routed annex applies only to eD2K or Kad wire behavior, packets, tags,
capabilities, network identity, protocol state machines, or interoperability.

- Preserve stock/community eMule authority for eD2K and Kad wire behavior,
  packet and tag shapes, opcodes, interoperability state machines, advertised
  capabilities, and network identity.
- Maintained eMuleBB MFC may define an explicitly recorded non-wire operational
  or I/O outcome. Current aMule may provide interoperability evidence or an
  optimization candidate, but neither silently overrides stock wire behavior.
- Rust-native optimizations may change internal scheduling, concurrency,
  buffering, batching, or observability only when supported stock interactions
  retain their required external semantics.
- Broadband-oriented async I/O is the baseline, not a compatibility toggle.
  The Beta 3 protocol cores stay IPv4-only. After Beta 3,
  [RUST-FEAT-149](../active/items/RUST-FEAT-149.md) owns opt-in peer TCP over
  IPv6 using the aMule and eD2K-server negotiated source path.
- Source Exchange is intentionally SX2-only. Absent `OP_REQUESTSOURCES` and
  `OP_ANSWERSOURCES` live paths are not regressions.
- Preserve supported variants while [the historical inventory](https://github.com/emulebb/emulebb-rust/issues/478)
  records send, receive, reply, and ignore roles. [Legacy Kad firewall fallback](https://github.com/emulebb/emulebb-rust/issues/468)
  is a separate requester follow-up.
- Peer chat/captcha, peer preview, and the stricter stock LAN-mode Kad
  flood distinction remain approved permanent omissions. Do not reopen them as
  incidental parity work.
- The Kad flood-limiter exemption assumes LAN and loopback sources are trusted
  for this limiter, including on a LAN or NAS deployment.
- A default-on negotiated extension requires an explicit registry contract.
  `offerfiles-v1` remains in the Client gate until deterministic negotiation,
  malformed/rejected input, reconnect reset, stock fallback, current-aMule,
  stock eMule, and scale evidence passes.
- Protocol-adjacent changes require parity evidence through appropriate
  goldens, community baselines, tracing, live diffs, or packet captures.
- Peer HELLO and HELLOANSWER use the eMule 0.72a numeric version in both wire
  identity modes. The default adds an `emulebb-rust-<build-version>` mod tag.
  Stock mode omits the mod tag. Both modes send the configured nickname
  and use the same capabilities, user hash, secure identification and
  credits.
