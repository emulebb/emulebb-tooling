# Stock eD2K and Kad wire coverage

Use these pinned declarations to locate classic eMule behavior and determine
what needs a state-machine witness. The Rust locators describe the reviewed
source and historical scope. Use the [protocol policy](PROTOCOL-POLICY.md)
for current authority and [qualification work](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-CI-031.md#protocol-review-qualification)
for acceptance and evidence. A declaration establishes a wire identifier.
Sender, receiver, admission and state changes each need their own proof.

## Compared clients and roles

| Input | Reviewed revision and use |
|---|---|
| Rust main | [27d5902a](https://github.com/emulebb/emulebb-rust/tree/27d5902a29c125005b27e3b5771d05ce88454a55), before the current Phase 2 integration. |
| Rust Phase 2 | [5bf0c820](https://github.com/emulebb/emulebb-rust/tree/5bf0c820ce91f4acce85a18b29b4c15ead66baac), initial exact local and hosted committed baseline. |
| Stock eMule | [0.72a ac3d52ea](https://github.com/irwir/eMule/tree/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b), classic wire authority. |
| Frozen community and maintained MFC | Frozen stock-derived reference [c547b7cf](https://github.com/emulebb/emulebb/tree/c547b7cf2b6b59d971600111e425330ec8d2944d). Maintained [e8541504](https://github.com/emulebb/emulebb/tree/e85415047c6648a2ce40d1b1ec7689987f2612ea) for adopted operational behavior and diagnostics. No executable was launched. |
| Official aMule | [42652d4c](https://github.com/amule-org/amule/tree/42652d4c4fafd71b34356cdc8fadef94d6521608), the analysis checkout matched upstream master. The default-branch pin was rechecked for reconciliation. |

The 2026-12-07 cross-client review used source revision `157e24a` for its inventory.
The Rust feature branch was rechecked at
[d4247e1e](https://github.com/emulebb/emulebb-rust/tree/d4247e1ecb319124c3c05f3ecd11617f1bfd0a8a).
The earlier source pins remain provenance for individual findings. Catalog
and artifact evidence are maintained under
[#164](https://github.com/emulebb/emulebb-rust/issues/164).

| Client or counterpart | eD2K public surfaces | Kad public surfaces | Modern extension intake and evidence |
|---|---|---|---|
| **eMuleBB Rust** | Server TCP/UDP, peer identity and transfer, current IPv4 callbacks, SX2 and AICH. Intentional omission of live SX1. | IPv4 routing, lookup, search/publication, firewall and Buddy, persistence. Bounded stock-shaped widening registered. | Track supported IPv4 core with #31/#71/#164. Client IPv6/QUIC/uTP/ExtSX paths stay gated. Three classic lane reviews distinguish existing, branch-pending and residual cases. |
| **eMule 0.72a** | Classic wire reference, including legacy declarations with no active role. | Classic IPv4 wire and public state-machine authority. | Treat historic declaration inventory separately from active scoped traffic. [Stock opcode definitions](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h) |
| **Frozen stock-derived and maintained MFC** | Instrumented Windows counterpart. Use the frozen baseline for stock-derived runtime comparison and maintained MFC for approved operational scheduling and evidence. | Diagnostics and directional runtime evidence within their own pins. | These references keep their separate roles. [Windows parity owner](https://github.com/emulebb/emulebb-rust/issues/71) |
| **Official aMule** | Classic plus negotiated peer IPv6, modern source exchange and LowID introduction. | Classic plus shared extension reachability, Buddy path and pointer logic. | Reference for agreed transport candidates. Its documented live Buddy pairs are directional and historical. [Route contract](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-CI-057.md#negotiated-route-witnesses) |
| **njMule** | Rust server and peer implementation, obfuscation, credits, classic/extended SX2 and IPv6 peer transfer. | Routing, lookups, publication and Buddy. Opt-in stock tests can return early on absent counterpart. | Useful independent test peer. Two-stream QUIC expectation is a source mismatch with current aMule. Read its uTP loss and reorder fixtures for test design. [Kad tests](https://github.com/njMule/njMule/blob/c670ed14104de213b94014f131500e29f9332083/njmule-engine/tests/kad_interop_test.rs#L171) |
| **eMule-Rust** | Separate Rust codecs/daemon, server/peer transfer, LowID and legacy formats. | Runtime publishes/searches source, keyword and notes, and implements UDP handling, firewall and Buddy state. | Use independently authored vectors, negative cases and maintained loopback ideas. A modern QUIC/uTP path was not established. [Kad runtime](https://github.com/laurentgeynet-ux/eMule-Rust/blob/fbbea832e07539c3566df4bc02d49ead0aba77b5/crates/mule-daemon/src/services/kad.rs#L879) · [Validation plan](https://github.com/laurentgeynet-ux/eMule-Rust/blob/fbbea832e07539c3566df4bc02d49ead0aba77b5/docs/plans/kad/09_validation_interop.md) |
| **Ember-P2P** | Substantial separate Rust classic server/peer stack and library transfers. | Public Kad plus distinct Ember discovery. | Inspect public Kad pacing and classic interoperability fixes. Exclude EPX and private rendezvous, Noise and QUIC overlays from candidate intake. [Public and private boundary](https://github.com/untaimed18/Ember-P2P/blob/1a9218f8ea674f87da1330dbf034a663ec746fba/README.md#ember-network) |
| **Rucio** | Optional peer bridge downloads and serves bounded eD2K chunks and hashsets. No eD2K directory server path in its stated scope. | Keyword lookup, source lookup and source publication for eligible files. It documents source-only publication and leaves keyword publishing to others. | Use partial-upload and source-availability fixtures to compare individual classic paths. Exclude native libp2p DHT/QUIC. [Bridge design](https://github.com/ogarcia/rucio/blob/c1cc3d3ae1dfd0d3fc235057ee0f556bb5be1ef2/docs/design/07-emule-kad.md) |
| **eMuleAI** | Stock-derived client with extended source exchange, QUIC/uTP and additional variants. | Kad Buddy and modern reachability comparator. | Use only shared negotiated routes. The extra eServer Buddy dialect has no proposed intake. [Shared QUIC constants](https://github.com/eMuleAI/eMuleAI/blob/a2f05dc8db772a11ca874adf0a16baaf30560519/srchybrid/eMuleAI/QuicNatConfig.h#L12) |
| **eMuleQt** | Classic plus tagged source exchange and IPv6/QUIC. | Classic and distinct modern route hints. | Uses the shared QUIC family and deliberately accepts different proof stream layouts. Its docs say it does not speak uTP. Retain older mixed evidence at its pin. [Qt QUIC notes](https://github.com/ModderMule/emule-qt/blob/9668a50114a552f72f269c9c2ec6b4e18920f30d/docs/protocol/natt-quic.md) |
| **ed2k-server 0.9.91** | Managed server counterpart for classic TCP/UDP, callback/refusal, negotiation and optional probe/rendezvous. | Server fixture with no independent Kad client role in this review. | Pin the executable and enabled route. Compare with the older selected fixture before changing its pin. [0.9.91](https://github.com/andrey23127/ed2k-server/tree/10c5ff6a561dc09e256ad3a170258b9a9739c6b6) |

## Pinned stock declarations

The inventory covers 30 server TCP, 16 server UDP, 27 base peer TCP,
41 extended peer TCP, seven peer UDP and 40 Kad UDP declarations.

| Namespace | Opcode | Value | Stock declaration | Rust locator or disposition at review |
| --- | --- | --- | --- | --- |
| Server TCP | `OP_LOGINREQUEST` | `0x01` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L159) | `ed2k_server.rs:214` |
| Server TCP | `OP_REJECT` | `0x05` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L160) | `ed2k_server.rs:215` |
| Server TCP | `OP_GETSERVERLIST` | `0x14` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L161) | `ed2k_server.rs:216` |
| Server TCP | `OP_OFFERFILES` | `0x15` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L162) | `ed2k_server.rs:217` |
| Server TCP | `OP_SEARCHREQUEST` | `0x16` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L163) | `ed2k_server.rs:218` |
| Server TCP | `OP_DISCONNECT` | `0x18` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L164) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_GETSOURCES` | `0x19` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L165) | `ed2k_server.rs:219` |
| Server TCP | `OP_SEARCH_USER` | `0x1A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L166) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_CALLBACKREQUEST` | `0x1C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L167) | `ed2k_server.rs:220` |
| Server TCP | `OP_QUERY_CHATS` | `0x1D` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L168) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_CHAT_MESSAGE` | `0x1E` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L169) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_JOIN_ROOM` | `0x1F` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L170) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_QUERY_MORE_RESULT` | `0x21` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L171) | `ed2k_server.rs:222` |
| Server TCP | `OP_SERVERLIST` | `0x32` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L172) | `ed2k_server.rs:238` |
| Server TCP | `OP_SEARCHRESULT` | `0x33` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L173) | `ed2k_server.rs:239` |
| Server TCP | `OP_SERVERSTATUS` | `0x34` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L174) | `ed2k_server.rs:240` |
| Server TCP | `OP_CALLBACKREQUESTED` | `0x35` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L175) | `ed2k_server.rs:241` |
| Server TCP | `OP_CALLBACK_FAIL` | `0x36` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L176) | `ed2k_server.rs:242` |
| Server TCP | `OP_SERVERMESSAGE` | `0x38` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L177) | `ed2k_server.rs:243` |
| Server TCP | `OP_CHAT_ROOM_REQUEST` | `0x39` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L178) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_CHAT_BROADCAST` | `0x3A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L179) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_CHAT_USER_JOIN` | `0x3B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L180) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_CHAT_USER_LEAVE` | `0x3C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L181) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_CHAT_USER` | `0x3D` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L182) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_IDCHANGE` | `0x40` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L183) | `ed2k_server.rs:244` |
| Server TCP | `OP_SERVERIDENT` | `0x41` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L184) | `ed2k_server.rs:245` |
| Server TCP | `OP_FOUNDSOURCES` | `0x42` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L185) | `ed2k_server.rs:246` |
| Server TCP | `OP_USERS_LIST` | `0x43` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L186) | Stock header definition only · historical inventory #478 |
| Server TCP | `OP_GETSOURCES_OBFU` | `0x23` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L187) | `ed2k_server.rs:221` |
| Server TCP | `OP_FOUNDSOURCES_OBFU` | `0x44` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L188) | `ed2k_server.rs:247` |
| Server UDP | `OP_GLOBSEARCHREQ3` | `0x90` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L191) | `ed2k_server.rs:223` |
| Server UDP | `OP_GLOBSEARCHREQ2` | `0x92` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L192) | `ed2k_server.rs:224` |
| Server UDP | `OP_GLOBSERVSTATREQ` | `0x96` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L193) | `ed2k_server.rs:226` |
| Server UDP | `OP_GLOBSERVSTATRES` | `0x97` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L194) | `crates/emulebb-core/src/diag_ed2k_server_udp.rs:15` |
| Server UDP | `OP_GLOBSEARCHREQ` | `0x98` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L195) | `ed2k_server.rs:230` |
| Server UDP | `OP_GLOBSEARCHRES` | `0x99` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L196) | `ed2k_server.rs:231` |
| Server UDP | `OP_GLOBGETSOURCES` | `0x9A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L197) | `ed2k_server.rs:232` |
| Server UDP | `OP_GLOBGETSOURCES2` | `0x94` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L198) | `ed2k_server.rs:225` |
| Server UDP | `OP_GLOBFOUNDSOURCES` | `0x9B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L199) | `ed2k_server.rs:233` |
| Server UDP | `OP_GLOBCALLBACKREQ` | `0x9C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L200) | `ed2k_server.rs:234` |
| Server UDP | `OP_INVALID_LOWID` | `0x9E` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L201) | Stock header definition only · historical inventory #478 |
| Server UDP | `OP_SERVER_LIST_REQ` | `0xA0` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L202) | `ed2k_server.rs:235` |
| Server UDP | `OP_SERVER_LIST_RES` | `0xA1` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L203) | `ed2k_server.rs:236` |
| Server UDP | `OP_SERVER_DESC_REQ` | `0xA2` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L204) | `ed2k_server.rs:228` |
| Server UDP | `OP_SERVER_DESC_RES` | `0xA3` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L205) | `crates/emulebb-core/src/diag_ed2k_server_udp.rs:16` |
| Server UDP | `OP_SERVER_LIST_REQ2` | `0xA4` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L206) | `ed2k_server.rs:237` |
| Base peer TCP | `OP_HELLO` | `0x01` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L211) | `ed2k_tcp.rs:179` |
| Base peer TCP | `OP_SENDINGPART` | `0x46` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L212) | `crates/emulebb-core/src/tests/download_endgame.rs:14` |
| Base peer TCP | `OP_REQUESTPARTS` | `0x47` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L213) | `ed2k_tcp.rs:183` |
| Base peer TCP | `OP_FILEREQANSNOFIL` | `0x48` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L214) | `ed2k_tcp.rs:184` |
| Base peer TCP | `OP_END_OF_DOWNLOAD` | `0x49` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L215) | `ed2k_tcp.rs:185` |
| Base peer TCP | `OP_ASKSHAREDFILES` | `0x4A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L216) | `ed2k_tcp.rs:186` |
| Base peer TCP | `OP_ASKSHAREDFILESANSWER` | `0x4B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L217) | `ed2k_tcp.rs:187` |
| Base peer TCP | `OP_HELLOANSWER` | `0x4C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L218) | `ed2k_tcp.rs:180` |
| Base peer TCP | `OP_CHANGE_CLIENT_ID` | `0x4D` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L219) | `ed2k_tcp.rs:188` |
| Base peer TCP | `OP_MESSAGE` | `0x4E` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L220) | Peer chat omission |
| Base peer TCP | `OP_SETREQFILEID` | `0x4F` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L221) | `ed2k_tcp.rs:190` |
| Base peer TCP | `OP_FILESTATUS` | `0x50` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L222) | `ed2k_tcp.rs:191` |
| Base peer TCP | `OP_HASHSETREQUEST` | `0x51` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L223) | `ed2k_tcp.rs:192` |
| Base peer TCP | `OP_HASHSETANSWER` | `0x52` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L224) | `ed2k_tcp.rs:193` |
| Base peer TCP | `OP_STARTUPLOADREQ` | `0x54` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L225) | `ed2k_tcp.rs:194` |
| Base peer TCP | `OP_ACCEPTUPLOADREQ` | `0x55` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L226) | `ed2k_tcp.rs:195` |
| Base peer TCP | `OP_CANCELTRANSFER` | `0x56` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L227) | `ed2k_tcp.rs:196` |
| Base peer TCP | `OP_OUTOFPARTREQS` | `0x57` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L228) | `ed2k_tcp.rs:197` |
| Base peer TCP | `OP_REQUESTFILENAME` | `0x58` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L229) | `ed2k_tcp.rs:198` |
| Base peer TCP | `OP_REQFILENAMEANSWER` | `0x59` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L230) | `ed2k_tcp.rs:199` |
| Base peer TCP | `OP_CHANGE_SLOT` | `0x5B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L231) | `ed2k_tcp.rs:200` |
| Base peer TCP | `OP_QUEUERANK` | `0x5C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L232) | `ed2k_tcp.rs:201` |
| Base peer TCP | `OP_ASKSHAREDDIRS` | `0x5D` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L233) | `ed2k_tcp.rs:202` |
| Base peer TCP | `OP_ASKSHAREDFILESDIR` | `0x5E` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L234) | `ed2k_tcp.rs:203` |
| Base peer TCP | `OP_ASKSHAREDDIRSANS` | `0x5F` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L235) | `ed2k_tcp.rs:204` |
| Base peer TCP | `OP_ASKSHAREDFILESDIRANS` | `0x60` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L236) | `ed2k_tcp.rs:205` |
| Base peer TCP | `OP_ASKSHAREDDENIEDANS` | `0x61` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L237) | `ed2k_tcp.rs:206` |
| Extended peer TCP | `OP_EMULEINFO` | `0x01` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L249) | `ed2k_tcp.rs:242` |
| Extended peer TCP | `OP_EMULEINFOANSWER` | `0x02` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L250) | `ed2k_tcp.rs:243` |
| Extended peer TCP | `OP_COMPRESSEDPART` | `0x40` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L251) | `ed2k_tcp.rs:181` |
| Extended peer TCP | `OP_QUEUERANKING` | `0x60` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L252) | `ed2k_tcp.rs:207` |
| Extended peer TCP | `OP_FILEDESC` | `0x61` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L253) | `ed2k_tcp.rs:208` |
| Extended peer TCP | `OP_REQUESTSOURCES` | `0x81` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L254) | SX1 omission |
| Extended peer TCP | `OP_ANSWERSOURCES` | `0x82` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L255) | SX1 omission |
| Extended peer TCP | `OP_REQUESTSOURCES2` | `0x83` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L256) | `ed2k_tcp.rs:211` |
| Extended peer TCP | `OP_ANSWERSOURCES2` | `0x84` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L257) | `ed2k_tcp.rs:212` |
| Extended peer TCP | `OP_PUBLICKEY` | `0x85` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L258) | `ed2k_tcp.rs:244` |
| Extended peer TCP | `OP_SIGNATURE` | `0x86` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L259) | `ed2k_tcp.rs:245` |
| Extended peer TCP | `OP_SECIDENTSTATE` | `0x87` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L260) | `ed2k_tcp.rs:246` |
| Extended peer TCP | `OP_REQUESTPREVIEW` | `0x90` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L261) | Peer preview omission |
| Extended peer TCP | `OP_PREVIEWANSWER` | `0x91` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L262) | Peer preview omission |
| Extended peer TCP | `OP_MULTIPACKET` | `0x92` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L263) | `ed2k_tcp.rs:215` |
| Extended peer TCP | `OP_MULTIPACKETANSWER` | `0x93` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L264) | `ed2k_tcp.rs:216` |
| Extended peer TCP | `OP_PEERCACHE_QUERY` | `0x94` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L265) | Stock defunct PeerCache · historical inventory #478 |
| Extended peer TCP | `OP_PEERCACHE_ANSWER` | `0x95` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L266) | Stock defunct PeerCache · historical inventory #478 |
| Extended peer TCP | `OP_PEERCACHE_ACK` | `0x96` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L267) | Stock defunct PeerCache · historical inventory #478 |
| Extended peer TCP | `OP_PUBLICIP_REQ` | `0x97` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L268) | `ed2k_tcp.rs:222` |
| Extended peer TCP | `OP_PUBLICIP_ANSWER` | `0x98` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L269) | `ed2k_tcp.rs:223` |
| Extended peer TCP | `OP_CALLBACK` | `0x99` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L270) | `ed2k_tcp.rs:224` |
| Extended peer TCP | `OP_REASKCALLBACKTCP` | `0x9A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L271) | `ed2k_wire.rs:8` |
| Extended peer TCP | `OP_AICHREQUEST` | `0x9B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L272) | `ed2k_tcp.rs:225` |
| Extended peer TCP | `OP_AICHANSWER` | `0x9C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L273) | `ed2k_tcp.rs:226` |
| Extended peer TCP | `OP_AICHFILEHASHANS` | `0x9D` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L274) | `ed2k_tcp.rs:227` |
| Extended peer TCP | `OP_AICHFILEHASHREQ` | `0x9E` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L275) | `ed2k_tcp.rs:228` |
| Extended peer TCP | `OP_BUDDYPING` | `0x9F` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L276) | `ed2k_tcp.rs:229` |
| Extended peer TCP | `OP_BUDDYPONG` | `0xA0` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L277) | `ed2k_tcp.rs:230` |
| Extended peer TCP | `OP_COMPRESSEDPART_I64` | `0xA1` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L278) | `ed2k_tcp.rs:231` |
| Extended peer TCP | `OP_SENDINGPART_I64` | `0xA2` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L279) | `ed2k_tcp.rs:232` |
| Extended peer TCP | `OP_REQUESTPARTS_I64` | `0xA3` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L280) | `ed2k_tcp.rs:233` |
| Extended peer TCP | `OP_MULTIPACKET_EXT` | `0xA4` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L281) | `ed2k_tcp.rs:234` |
| Extended peer TCP | `OP_CHATCAPTCHAREQ` | `0xA5` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L282) | Peer chat omission |
| Extended peer TCP | `OP_CHATCAPTCHARES` | `0xA6` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L283) | Peer chat omission |
| Extended peer TCP | `OP_FWCHECKUDPREQ` | `0xA7` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L284) | `ed2k_tcp.rs:247` |
| Extended peer TCP | `OP_KAD_FWTCPCHECK_ACK` | `0xA8` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L285) | `ed2k_tcp.rs:237` |
| Extended peer TCP | `OP_MULTIPACKET_EXT2` | `0xA9` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L286) | `ed2k_tcp.rs:238` |
| Extended peer TCP | `OP_MULTIPACKETANSWER_EXT2` | `0xB0` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L287) | `ed2k_tcp.rs:239` |
| Extended peer TCP | `OP_HASHSETREQUEST2` | `0xB1` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L288) | `ed2k_tcp.rs:240` |
| Extended peer TCP | `OP_HASHSETANSWER2` | `0xB2` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L289) | `ed2k_tcp.rs:241` |
| Peer UDP | `OP_REASKFILEPING` | `0x90` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L291) | `ed2k_client_udp/codec.rs:23` |
| Peer UDP | `OP_REASKACK` | `0x91` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L292) | `ed2k_client_udp/codec.rs:24` |
| Peer UDP | `OP_FILENOTFOUND` | `0x92` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L293) | `ed2k_client_udp/codec.rs:25` |
| Peer UDP | `OP_QUEUEFULL` | `0x93` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L294) | `ed2k_client_udp/codec.rs:26` |
| Peer UDP | `OP_REASKCALLBACKUDP` | `0x94` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L295) | `ed2k_client_udp/codec.rs:31` |
| Peer UDP | `OP_DIRECTCALLBACKREQ` | `0x95` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L296) | `ed2k_client_udp/codec.rs:37` |
| Peer UDP | `OP_PORTTEST` | `0xFE` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L297) | `ed2k_wire.rs:10` |
| Kad UDP | `KADEMLIA_BOOTSTRAP_REQ_DEPRECATED` | `0x00` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L575) | Historical opcode in #478 · no named Rust packet constant |
| Kad UDP | `KADEMLIA2_BOOTSTRAP_REQ` | `0x01` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L576) | `opcode::BOOTSTRAP_REQ` in `constants.rs:96` |
| Kad UDP | `KADEMLIA_BOOTSTRAP_RES_DEPRECATED` | `0x08` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L578) | Historical opcode in #478 · no named Rust packet constant |
| Kad UDP | `KADEMLIA2_BOOTSTRAP_RES` | `0x09` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L579) | `opcode::BOOTSTRAP_RES` in `constants.rs:97` |
| Kad UDP | `KADEMLIA_HELLO_REQ_DEPRECATED` | `0x10` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L581) | `opcode::HELLO_REQ_DEPRECATED` in `constants.rs:99` · diagnostic alias per source |
| Kad UDP | `KADEMLIA2_HELLO_REQ` | `0x11` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L582) | `opcode::HELLO_REQ` in `constants.rs:100` |
| Kad UDP | `KADEMLIA_HELLO_RES_DEPRECATED` | `0x18` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L584) | `opcode::HELLO_RES_DEPRECATED` in `constants.rs:102` · diagnostic alias per source |
| Kad UDP | `KADEMLIA2_HELLO_RES` | `0x19` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L585) | `opcode::HELLO_RES` in `constants.rs:103` |
| Kad UDP | `KADEMLIA_REQ_DEPRECATED` | `0x20` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L587) | `opcode::REQ_DEPRECATED` in `constants.rs:105` · diagnostic alias per source |
| Kad UDP | `KADEMLIA2_REQ` | `0x21` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L588) | `opcode::REQ` in `constants.rs:106` |
| Kad UDP | `KADEMLIA2_HELLO_RES_ACK` | `0x22` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L590) | `opcode::HELLO_RES_ACK` in `constants.rs:107` |
| Kad UDP | `KADEMLIA_RES_DEPRECATED` | `0x28` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L592) | `opcode::RES_DEPRECATED` in `constants.rs:109` · diagnostic alias per source |
| Kad UDP | `KADEMLIA2_RES` | `0x29` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L593) | `opcode::RES` in `constants.rs:110` |
| Kad UDP | `KADEMLIA_SEARCH_REQ` | `0x30` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L595) | `opcode::SEARCH_REQ_LEGACY` in `constants.rs:115` |
| Kad UDP | `KADEMLIA_SEARCH_NOTES_REQ` | `0x32` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L597) | `opcode::SEARCH_NOTES_REQ_LEGACY` in `constants.rs:119` |
| Kad UDP | `KADEMLIA2_SEARCH_KEY_REQ` | `0x33` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L598) | `opcode::SEARCH_KEY_REQ` in `constants.rs:111` |
| Kad UDP | `KADEMLIA2_SEARCH_SOURCE_REQ` | `0x34` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L599) | `opcode::SEARCH_SOURCE_REQ` in `constants.rs:112` |
| Kad UDP | `KADEMLIA2_SEARCH_NOTES_REQ` | `0x35` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L600) | `opcode::SEARCH_NOTES_REQ` in `constants.rs:113` |
| Kad UDP | `KADEMLIA_SEARCH_RES` | `0x38` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L602) | `opcode::SEARCH_RES_LEGACY` in `constants.rs:121` |
| Kad UDP | `KADEMLIA_SEARCH_NOTES_RES` | `0x3A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L604) | `opcode::SEARCH_NOTES_RES_LEGACY` in `constants.rs:123` |
| Kad UDP | `KADEMLIA2_SEARCH_RES` | `0x3B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L605) | `opcode::SEARCH_RES` in `constants.rs:124` |
| Kad UDP | `KADEMLIA_PUBLISH_REQ` | `0x40` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L607) | `opcode::PUBLISH_REQ_LEGACY` in `constants.rs:129` |
| Kad UDP | `KADEMLIA_PUBLISH_NOTES_REQ_DEPRECATED` | `0x42` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L609) | Historical opcode in #478 · no named Rust packet constant |
| Kad UDP | `KADEMLIA2_PUBLISH_KEY_REQ` | `0x43` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L610) | `opcode::PUBLISH_KEY_REQ` in `constants.rs:125` |
| Kad UDP | `KADEMLIA2_PUBLISH_SOURCE_REQ` | `0x44` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L611) | `opcode::PUBLISH_SOURCE_REQ` in `constants.rs:126` |
| Kad UDP | `KADEMLIA2_PUBLISH_NOTES_REQ` | `0x45` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L612) | `opcode::PUBLISH_NOTES_REQ` in `constants.rs:127` |
| Kad UDP | `KADEMLIA_PUBLISH_RES` | `0x48` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L614) | `opcode::PUBLISH_RES_LEGACY` in `constants.rs:131` |
| Kad UDP | `KADEMLIA_PUBLISH_NOTES_RES_DEPRECATED` | `0x4A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L616) | Historical opcode in #478 · no named Rust packet constant |
| Kad UDP | `KADEMLIA2_PUBLISH_RES` | `0x4B` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L617) | `opcode::PUBLISH_RES` in `constants.rs:132` |
| Kad UDP | `KADEMLIA2_PUBLISH_RES_ACK` | `0x4C` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L618) | `opcode::PUBLISH_RES_ACK` in `constants.rs:133` |
| Kad UDP | `KADEMLIA_FIREWALLED_REQ` | `0x50` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L620) | `opcode::FIREWALLED_REQ` in `constants.rs:134` |
| Kad UDP | `KADEMLIA_FINDBUDDY_REQ` | `0x51` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L621) | `opcode::FINDBUDDY_REQ` in `constants.rs:140` |
| Kad UDP | `KADEMLIA_CALLBACK_REQ` | `0x52` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L622) | `opcode::CALLBACK_REQ` in `constants.rs:146` |
| Kad UDP | `KADEMLIA_FIREWALLED2_REQ` | `0x53` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L623) | `opcode::FIREWALLED2_REQ` in `constants.rs:135` |
| Kad UDP | `KADEMLIA_FIREWALLED_RES` | `0x58` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L625) | `opcode::FIREWALLED_RES` in `constants.rs:136` |
| Kad UDP | `KADEMLIA_FIREWALLED_ACK_RES` | `0x59` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L626) | `opcode::FIREWALLED_ACK_RES` in `constants.rs:137` |
| Kad UDP | `KADEMLIA_FINDBUDDY_RES` | `0x5A` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L627) | `opcode::FINDBUDDY_RES` in `constants.rs:148` |
| Kad UDP | `KADEMLIA2_PING` | `0x60` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L629) | `opcode::PING` in `constants.rs:149` |
| Kad UDP | `KADEMLIA2_PONG` | `0x61` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L630) | `opcode::PONG` in `constants.rs:150` |
| Kad UDP | `KADEMLIA2_FIREWALLUDP` | `0x62` | [Stock](https://github.com/irwir/eMule/blob/ac3d52eafd88e9f6d9e0c2204c6dbead18db750b/srchybrid/Opcodes.h#L632) | `opcode::FIREWALLUDP` in `constants.rs:138` |
