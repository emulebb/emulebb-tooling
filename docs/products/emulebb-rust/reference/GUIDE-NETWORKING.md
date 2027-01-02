---
description: Set up secure WebUI access, peer listeners and VPN routing for eMuleBB Rust. Diagnose LowID, Kad reachability and stalled discovery.
---

# Networking and security

If downloads work but few peers can reach you, check the **peer ports**.
If the browser cannot connect, check the **management listener**. They
use different sockets. Never forward the management port to improve LowID.

| Purpose | Default for a direct native launch | Where to check |
|---|---|---|
| Browser and authenticated REST API | TCP 20017 | Private profile, `[rest]` in `emulebb-rust-settings.toml` |
| eD2K peer connections | TCP 20019 | Settings → Network and the actual listener in Network status |
| Kad traffic and peer datagrams | UDP 20020 | Settings → Network and the Kad UDP firewall verdict |

## Protect the management listener

A direct native launch can listen on **all IPv4 interfaces** and use a
published example key. Restrict access with the host firewall **before**
first launch. For local use, stop the daemon, change `[rest]` `bind_addr`
to `127.0.0.1:20017`, and replace `api_key` with a private random value.
Keep the surrounding settings and restart. Generate a key locally, for
example with `openssl rand -hex 32`.

The WebUI and API use HTTP. Keep them on a trusted network. For remote
access, use an authenticated HTTPS proxy or an SSH tunnel to loopback.
With a local-only server listener, this command makes the console available
on the computer running SSH at `http://127.0.0.1:20018/`.

```sh
ssh -N -L 127.0.0.1:20018:127.0.0.1:20017 user@your-server
```

Containers and the Android app have their own first-run key handling.
Follow the [platform guide](GUIDE-DOWNLOADS-PLATFORMS.md) for the installed
package. Never share the key, the private database or a diagnostic bundle
publicly. Review even a limited support report before sharing it.

## Check peer reachability

1. Open **Network** and inspect the interface, local IPv4 address and
   actual TCP and UDP sockets. Select the intended interface and leave
   the IP unset to follow address changes on that interface.
2. Choose one owner for each mapping. For manual forwarding, set
   **Peer port source** to **Configured listeners**. Turn off
   `network.nat.enabled` and `network.nat.requireInitialMapping`, save
   and restart. Point the rules at the local peer ports and allow both
   protocols in the firewall. TCP and UDP can share a number with
   separate rules.
3. Check the server's HighID or LowID and the Kad TCP and UDP verdicts
   independently. A bound socket or a router lease alone cannot prove
   that an outside peer can connect. Allow time for fresh checks after
   changing routes. If your router translates the TCP port, check the
   public port too. When a HighID file offer carries a literal port,
   the daemon uses the most recent port verified for that session.
4. If a router has no public IPv4 address, an upstream NAT may still
   prevent incoming connections. Ask the network operator whether
   inbound forwarding is available. Do not expose the WebUI as a test.

Kad traffic and peer UDP replies use the same local IPv4 address and
port. After an interface change, check both listeners again. A shared
public address is common behind a VPN or carrier NAT. Two peers on
that address can have distinct TCP ports or callback identities.
Reaching one of them through your own public address may require
router support for NAT loopback.

An IPv4 filter can exclude selected addresses. It is disabled by default.
The daemon searches indexed ranges for each address. A filter cannot
authenticate a peer. Protocol obfuscation does not hide your public IP
from peers or encrypt the WebUI.

### Check which IP filter is active

In **Settings**, check **Active file**, **Loaded SHA-256**, **Ranges** and
**Level**. These describe the running daemon. After you enable the filter
or change its path or level, save the settings and restart the daemon.
The path must be readable from the daemon's host or container.

To update a list at the same path, replace the UTF-8 file, choose
**Reload IP filter** and compare **Loaded SHA-256** with the new file's
SHA-256. If the read fails, the previous index stays active. If another
reload is in progress, let it finish and check the status again.

Write a new list to a separate file before replacing the active file.
This avoids loading a partial list. The daemon reads one line at a
time and hashes the original bytes. It keeps the old range index while
building the replacement. Peak memory still depends on both indexes and
the length of the longest line.

Check **Ranges** even after a successful read. Lines the parser cannot
recognize are skipped. A readable file can contain zero usable ranges.
The count includes valid ranges at every level. Only ranges below the
configured level block addresses.

### WebUI opens but the network stays stopped

A fresh profile waits for you to [start peer networking](GUIDE-GETTING-STARTED.md#connect-and-check-reachability).
Signing in to the WebUI leaves eD2K and Kad disconnected.

With automatic connection enabled, the WebUI can start even if another
program already owns the configured Kad UDP port. Check **Network** and
the first startup warning. For a fixed port, close the conflicting program
or select a free port and update any forwarding rules. Releasing the port
alone leaves the network stopped.

With a server in your list, choose **Servers** → **Connect** or send an
authenticated `POST /api/v1/servers/operations/connect`. Check the UDP
endpoint in **Network** and confirm that Kad is running. This keeps the
configured port. A changing VPN route or a port assigned by a forwarding
provider follows a separate recovery path.

### Public IPv4 discovery

After you connect, the daemon can ask public STUN servers for your public
IPv4 address over UDP. Each provider you contact sees your source IP address and UDP
port. The pool includes Google, Cloudflare, Nextcloud and Twilio. Requests
contain no file names.

Fresh profiles leave optional probes off on every platform. To enable them
in **Settings**, find **Use public STUN servers**, clear **Use default**,
turn it on, save and restart. Automatic list downloads are independent.
With optional STUN off, the daemon still learns addresses from servers and peers.
Obfuscated UDP reasks may have to wait until the public IPv4 address is known.

If your public IPv4 address changes while you are in a peer's queue,
the peer may no longer recognize an early UDP request. When both
addresses are known and differ, the daemon skips that direct request
and keeps the scheduled TCP retry. The skipped request does not count
as a peer failure.

VPN Guard in **Block** mode with an exit-address allowlist still requires
both STUN and HTTPS checks.

### Download another file from the same peer

If a peer has two files you want, the daemon can ask for the next file
on the same TCP connection when the first transfer finishes cleanly.
This can save a new connection and greeting. It also works when you
add the second file during the first transfer. The daemon can wait
briefly for that file to finish preparing.

Only one download uses that connection at a time. The second file
still needs a usable source, available storage and its own upload
grant from the peer. If the route changes, preparation takes too long
or the peer declines the switch, leave the job in the queue. The
daemon can try again through normal scheduling.

### Check a waiting upload

In **Uploads**, select a waiting peer and open **Peer Slot Inspector**.
The queue rank is its current position. **Score Breakdown** shows how
factors such as wait time, credit and file priority affect scheduling.
A score of zero alone cannot tell you why a peer is waiting.

A peer can keep its elapsed wait across a TCP reconnect. Before the wait
expires, it must request the same file, present the same user hash and
prove it owns the same SecureIdent key. After a daemon restart, only the
saved wait time can carry over. Time while the daemon was down adds
nothing. The peer still needs an upload slot.

A peer can ask you for a file while you download from it. In either
connection direction, a SecureIdent key that conflicts with the saved
key for that user hash reduces the waiting score to zero. A failed
signature alone does not establish a key conflict. Check
[queue details](../api/GUIDE-API-CONSUMERS.md#read-a-waiting-uploads-score)
and **Active bans** separately.

The daemon sends compressed blocks only when the peer has negotiated
version 1 compression and the block gets smaller. It skips formats
such as ZIP. Transfer credit counts the eD2K frames sent, so credited
bytes can differ from the size of the uncompressed file data.

### Limit contact with one peer

Choose **Ban peer** for a specific user hash or **Ban IPv4** for the
address. An address ban can affect multiple users sharing an Internet
connection. Each ban lasts up to four hours in memory. Open **Uploads**
and check **Active bans** even if the original transfer has disappeared.
Revoking one entry leaves other matching bans active.

## Run through a VPN

Bind peer networking to the tunnel interface. Use the VPN firewall to
restrict traffic if the tunnel disappears. **VPN Guard** is off by
default. Set `security.vpnGuard.mode` to `block` for enforcement and use
**Probe VPN Guard** to inspect the verdict. If you use an exit-address
allowlist, review it after the provider changes its address pool. Check
the route before retrying a blocked connection.

| Your provider supplies | What to configure |
|---|---|
| Fixed forwarded ports | Follow the [manual forwarding steps](#check-peer-reachability). Allow the assigned TCP and UDP ports through the tunnel firewall. |
| A PCP or NAT-PMP gateway | Let the daemon request a lease through the tunnel. The public port can differ from the local listener. |
| A changing number to use locally | Select **Gluetun** or **External lease file** as **Peer port source**. Both listeners follow a fresh assignment. |

For **daemon-managed forwarding**, first confirm the service offers a
PCP or NAT-PMP gateway through the tunnel. A custom OpenVPN profile
alone does not enable forwarding. Keep Gluetun forwarding off. Set
**Peer port source** to **Configured listeners**, select the tunnel
interface (`tun0` in Gluetun) and leave the IP unset. Keep VPN Guard in
**Block** mode and `network.nat.enabled` on. For `network.nat.backendOrder`,
clear **Use default** and enter only `pcp-natpmp` on one line. Allow the
local TCP and UDP ports through the VPN firewall. Save and restart.
Check both mappings in **NAT status** before testing from outside the VPN.

For an externally assigned local port, select the tunnel interface, leave
the IP unset, use VPN Guard **Block**, disable automatic mapping and its
initial requirement, and clear the external IP override. Save together
and restart. The daemon keeps the configured port values. Peers wait
for a usable assignment and interface. Check the current assignment and
bound sockets after rotation. Restrict management to loopback or a separate
private interface.

Follow the [Docker and VPN setup](https://github.com/emulebb/emulebb-rust/blob/main/packaging/docker/SETUP.md)
for lease files, firewall rules and permissions. Avoid UPnP on a pinned
interface because gateway HTTP requests cannot be confined to it.
Management binding alone does not prevent outbound P2P or discovery traffic.

If you provide `forwarding/lease.json`, write a complete file in the
same directory and replace the previous one atomically. A Windows reader
can briefly prevent replacement. Retry the same file for a short time,
keeping its original expiry. Do not truncate the live file or extend a
lease without confirmation from the provider. Inspect the assignment
status after replacement.

On Android, a change of default network signals the running daemon to
check the new route. Check the tunnel, listener and reachability status
again after switching between Wi-Fi and mobile data.

## Check port forwarding after sleep

After a laptop or NAS wakes up, confirm the active interface and VPN
route before testing inbound traffic. If you use automatic port mapping,
the daemon checks timed grants against both elapsed time and the system
clock. A lease can expire while the host sleeps. The gateway may assign
a different public port on renewal.

Check the [current gateway mappings](../api/GUIDE-API-CONSUMERS.md#inspect-a-gateway-lease)
for TCP and UDP separately. A gateway can refuse TCP while UDP continues
to renew. In that case, check the gateway's TCP forwarding policy and
firewall rules. Keep the working UDP mapping in place. The daemon
spaces out retries for the refused transport.

A gateway restart can invalidate both PCP or NAT-PMP mappings even
when the host keeps its IP address. The daemon checks the gateway's
clock and recreates missing leases at a controlled pace. Compare the
gateway's reported public address with independent observations. A
private address or a disagreement can indicate another NAT upstream.

With automatic UPnP mapping, the daemon can try a different external
port when the requested one is occupied. It checks the mapping before
using it. Shared TCP and UDP numbers, guarded routes and fixed assignments
retain their requested ports. On a direct route, a fresh mapping can
request a port verified in the last 24 hours if the router identity,
addresses and listener still match. If another device took that port,
the daemon leaves the other device's mapping alone.

PCP and NAT-PMP renew the active assignment while the route remains
valid. After a restart they request a fresh mapping. A gateway IP or
epoch alone cannot identify the same router on a different network.
The daemon suggests the local listener port for a new mapping. Check
the assigned public port for each protocol in **NAT status**. A timeout
alone cannot tell you whether the gateway supports forwarding.
Never run a second mapper for a provider-managed assignment.

## Understand LowID and Buddy recovery

If LowID coincides with a full listener, check the connection limit and
the listener log before changing your router. During a server check the
listener can leave a connection waiting for up to one second for a slot.
A busy listener can still get LowID. Existing transfers keep their slots.

A compatible server can recheck TCP reachability and grant HighID
without a disconnect. An unchanged HighID alone cannot confirm a new
port. Check **Advertised port** and **Kad TCP** in **Network status**.
The daemon spaces firewall rechecks on one session at least 150 seconds
apart. Silence alone does not trigger a retry. With a legacy server,
automatic login recovery requires an idle session and reconnects enabled.

On a compatible open peer connection the daemon can announce a verified
promotion on the same server if the listener stayed the same and the
peer sees the matching IPv4 address. The update carries no new port.
Other peers learn the current route during an ordinary handshake.

A peer behind a firewall can use an eligible **Buddy** to request a
callback. A saved candidate is a hint. After restart the daemon checks
the current route, endpoint and peer identity before relying on a new
connection. The default retains up to 16 candidates for 14 days and tries
up to five per search. Disabling **Remember Kad Buddies across restarts**
clears saved hints without disconnecting the current Buddy.

A reachable daemon can help other peers. **Maximum Kad Buddy slots**
sets a ceiling from 0 to 8. Upload capacity and connection headroom can
reduce actual service. Setting it to zero ends existing Buddy service.
You can still use a Buddy yourself.

The daemon can ask a LowID source for your queue position through its
Buddy while preparing the file. The source replies directly. A rank
near the front can wake the download. Only the uploading peer can
grant a slot. The next queue check stays scheduled while the same
download becomes active. In **Kad recovery**, **Reask queue full** and
**Reask queue closed** count local registration failures. The source
remains eligible for another attempt on rediscovery. Even a successful
[queue admission](../api/GUIDE-API-CONSUMERS.md#check-lowid-recovery)
cannot confirm a peer reply.

**IPv4 rendezvous assistance** passes signalling between compatible peers
so they can try a direct connection. **Rendezvous forwarded** counts
introductions written to a Buddy connection. It cannot confirm a direct
connection or a transfer. The intermediary does not relay file contents.
Both endpoints need compatible behavior. A stale hint, a
port change or restrictive NAT can still prevent the direct connection.
Your own peer sessions still use IPv4 TCP. The
[IPv4 client roadmap](../RELEASE-SCOPE.md#ipv4-client-roadmap) covers
future transport choices.

## When Kad goes quiet

Widespread silence across several networks can indicate a local outage.
The daemon temporarily pauses destructive grading of affected contacts
and continues limited probes. An idle socket, a single dead peer or a
locally rejected send is insufficient evidence. A fresh matched response
can resume grading. A pause lasts at most 20 minutes. Held contacts gain
no extra trust.

If publication stops, check Kad connectivity and the firewall verdicts first.
A TCP-firewalled client needs an outgoing Buddy or a current verification
that its UDP endpoint is open. In the authenticated
`GET /api/v1/diagnostics` response, check `kadPublish.gateBlockReason`.
If it reads `firewalledWithoutBuddyOrUdp`, check the Buddy connection and
UDP reachability. Raising the packet limit cannot reopen this route.

**Kad publishing packets per second** sets a maximum of 2–128. The
daemon can use less under CPU, connection or network pressure. It
prioritizes overdue work, reserves turns for new files and leaves room
for interactive traffic. Many files with distinct keywords can take
longer than a library with repeated terms.

In `kadPublish.coverage`, compare `operatorMaxPacketsPerSecond` with
`effectiveMaxPacketsPerSecond` and `publishPacketsPerSecond`. These show
the configured limit, the current ceiling and the rate budget. If the
ceiling is already lower than the configured limit, check `limitingFactor`
before increasing the setting. The
[publication counters](../api/GUIDE-API-CONSUMERS.md#check-kad-publication-and-buddy-service)
and five-hour log summaries help distinguish first attempts from refreshes.

A verified change to your Buddy’s UDP port can bring a source refresh
forward. If local traffic limits block every lookup request or every
store request, the daemon waits one minute before trying again. It
keeps that wait in memory. Restarting does not turn a refused attempt
into a recorded publication. If some lookups hit this
limit and all remaining lookups time out, no source record could be
sent. The daemon reports the failure and gives that file one extra
source lookup after a minute. A second mixed failure waits for the
normal interval. A timeout alone or a lost reply to a store also
keeps the normal interval.

Your daemon also answers keyword searches from other clients. When its
local keyword cache is full, it refuses new records until space opens.
A publisher can still refresh an eligible record for the same keyword,
file hash and size. The reply can report load 100 for a batch in which
only some records fit. The publishing rate controls your outgoing work
and does not increase this storage budget.

A local index entry, an attempted publication, a peer acknowledgement
and a successful lookup from another client are four different results.
Check a known hash and a distinctive name independently. See
[measured workloads](GUIDE-SCALABILITY.md) for the limits of the
large-library evidence.
