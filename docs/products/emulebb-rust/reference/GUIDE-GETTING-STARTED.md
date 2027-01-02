---
description: Launch eMuleBB Rust, open the WebUI, and configure networking, authentication, sharing, and storage.
---

# Getting Started

eMuleBB Rust is the universal eMule daemon. Start with the latest numbered Stable package
for your platform and verify its checksum. Keep the
complete extracted layout, including `webui`, for native archives. Once the
daemon is running, use its browser console or authenticated REST API to
search eD2K and Kad, manage downloads, and share your libraries.
[Downloads and platforms](GUIDE-DOWNLOADS-PLATFORMS.md)

## First Launch

On every platform, a fresh profile starts the WebUI with eD2K and Kad
disconnected. It leaves automatic list downloads and public STUN probes
off. You can review your folders and network settings before you
[connect](#connect-and-check-reachability). An upgraded profile keeps
its previous startup behavior.

Use the [platform download and run guide](GUIDE-DOWNLOADS-PLATFORMS.md) to select
and launch the matching Windows ZIP, Linux DEB/AppImage/musl archive, macOS app,
Debian/Alpine container, signed Android 9+ APK, or native Android shell
archive. Installed CLI paths require an explicit writable profile. On Android,
grant storage access and tap **Start**. The app provides a generated API key
and an **Open WebUI** action. If trying a native shell archive in Termux, keep
the complete archive under private `$HOME` and use its `run-developer.sh`
launcher. Current runtime evidence and limits are in the platform guide.

Native packages provide the ready bootstrap described below. Use the
README shipped with your selected package for its exact qualified behavior.

Without `--profile`, the daemon uses the **directory containing its executable**
on every platform, independently of the shell working directory. A missing
bootstrap is created from the canonical packaged template. There is no home,
XDG or Local AppData fallback. An unwritable executable directory fails visibly.
Open `http://127.0.0.1:20017/` and enter
`change_me_123change_me_123change_me_123`. Choose your own key in the private
`emulebb-rust-settings.toml` bootstrap for your deployment. Existing profiles are never
overwritten by startup. Use `--profile <writable-directory>` to override the
profile. The daemon creates missing directories and configuration. Relative arguments
resolve from the shell working directory. `--profile .` equals the default only
when the shell working directory is the executable directory.

| Launch mode | Profile selection |
| --- | --- |
| Direct daemon, every platform | Directory containing the executable |
| Explicit `--profile <directory>` | Selected directory, relative to the shell working directory |
| Linux desktop launcher / AppImage | Explicit `$XDG_CONFIG_HOME/emulebb-rust` or `~/.config/emulebb-rust` |
| macOS app launcher | Explicit `~/Library/Application Support/emulebb-rust` |
| Official container | Explicit `/config/emulebb-rust` |
| Android APK | App-owned private profile controlled by the foreground service |
| Android native archive / Termux | Directory containing the executable, or explicit `--profile` |

Installed CLI binaries may live in read-only directories. Pass a writable
`--profile` instead of running them with elevated permissions. A profile
override does not repair an incompatible database.
The one-shot [profile importer](GUIDE-PROFILE-IMPORT.md) retains its explicit
manifest-validation workflow.

Follow the [portable update procedure](GUIDE-DOWNLOADS-PLATFORMS.md#update-a-portable-installation)
to replace the application files and preserve the selected profile and payloads.

**The REST listener controls access to the console and API.** Binding it
to loopback still allows peer traffic and discovery requests. Use an
isolated network and the supported harness for offline tests.

## Profile And Control-Plane Settings

The minimal bootstrap TOML owns REST binding/authentication and optional asset
location. Direct native launches use these defaults. The [container](GUIDE-DOWNLOADS-PLATFORMS.md#containers)
and [Android app](GUIDE-DOWNLOADS-PLATFORMS.md#android-application) generate
a private key when they create a new profile.

```toml
[rest]
bind_addr = "0.0.0.0:20017"
api_key = "change_me_123change_me_123change_me_123"
```

Startup rejects
blank, documented placeholder, whitespace-padded, non-printable and shorter-than-32
character keys. The ready starter key has 39 ASCII characters. Unix profile and
bootstrap permissions are private (`0700`/`0600`). Permissive existing bootstrap
files are rejected with a remediation message. Never commit this file.

Mutable client/network settings live in SQLite and are exposed by Settings and
the [API](../api/GUIDE-API-CONSUMERS.md). Do not add a second set of runtime keys
to bootstrap TOML. The default listener accepts connections on every IPv4
interface. Open `http://127.0.0.1:20017` locally or use the host's address from
another device on a trusted network. The daemon serves plain HTTP.
Replace the starter key before allowing remote access. Keep port 20017
private and use an HTTPS proxy or SSH tunnel across untrusted networks.
The daemon looks for `webui` beside the executable by default. A relative
`[rest].web_root_dir` resolves from the profile.

In **Settings → Network**, **Client identity** defaults to **eMuleBB Rust**.
The alternate identity omits the mod tag from peer handshakes. The default
nickname is `https://emulebb.org`. Restart after changing either setting.

## Connect And Check Reachability

Review **Network**, **Servers** and **Kad** in the console. Check your intended
P2P interface and incoming/category directories before starting transfers.
The default peer ports are TCP 20019 and UDP 20020. The WebUI uses TCP
20017. Automatic router mapping is enabled by default. When peer networking
starts, the daemon can request mappings for the peer ports using UPnP or
PCP/NAT-PMP. Check your firewall and container rules too. High ID is
not guaranteed behind every NAT, router or VPN.

If route detection is ambiguous, stop the daemon and save the intended interface.

```text
emulebb-rust --profile "PATH_TO_PROFILE" settings set network.p2p.bindInterface "INTERFACE_NAME"
```

Restart the daemon after saving. Resolve an ambiguous P2P bind before starting
transfers. VPN use is optional and does not itself establish native leak-safety proof.

Choose the network you want to start in the WebUI.

- In **Servers**, add a server or [import a list](#use-local-discovery-files),
  then choose **Connect**.
- In **Kad**, import `nodes.dat` if you need initial contacts, then choose
  **Start**.

See [Networking](GUIDE-NETWORKING.md) to check TCP and UDP separately,
use a forwarded VPN port or manage Kad Buddy connections.

### Connect automatically on startup

In **Settings → Network**, find **Connect automatically on startup**.
Clear **Use default**, turn it on, save and restart.

On a headless host, stop the daemon and run the following command.
Use the same profile when you start it again.

```text
emulebb-rust --profile "my profile" settings set network.autoConnect true
```

Provide servers or Kad contacts first. You can enable automatic list
downloads (`network.autoSeedDiscovery`) and
[public STUN probes](GUIDE-NETWORKING.md#public-ipv4-discovery)
(`network.publicStun`) separately. These settings live in the profile
database. Leave the bootstrap TOML unchanged.

### Use local discovery files

In **Servers**, choose a local `server.met` file. In **Kad**, choose
`nodes.dat`. Select **Import local file** for each file you want to use
(1–8192 bytes each). Check how many records the daemon accepted. Local
imports work without a network route and leave network settings unchanged.

The daemon stores accepted records in SQLite and discards the uploaded
document. Temporary Kad bootstrap hints expire at restart. A valid empty
list marks discovery as initialized and preserves existing records.
If all records were ineligible, choose a different list.

You can also enter a list URL or let the daemon fetch missing lists at
startup. To enable automatic downloads, find **Fetch initial discovery
lists automatically** in **Settings**, clear **Use default**, turn it on,
save and restart. List downloads can run even when **Connect automatically
on startup** is off. For enabled networks the daemon requests missing lists from
`upd.emule-security.org` and may also try `emuling.gitlab.io` and `www.gruk.org`
for servers. Each provider you contact sees your IP address. The daemon
retries failed automatic downloads after 30 seconds, doubling the delay
up to one hour.

[Discovery and persistence details](../api/GUIDE-API-CONSUMERS.md#start-with-local-discovery-files)
· [Persistence qualification](https://github.com/emulebb/emulebb-rust/issues/233)

## Search, Download And Share

Open the same daemon address on your computer or phone. The screenshots
show the 0.1.2 WebUI with example data. On a phone, the bottom bar gives
you **Downloads**, **Search** and **Library**. Open **More** for settings,
sharing and network tools. The appearance menu offers Dark (the default),
Light and System.

### Search and queue

Open **Search**, enter `Sample File` or another file name, leave **Automatic**
selected and choose **Start**. For at least one reported complete copy,
set **Minimum complete sources** to `1` under **Advanced search filters**
before starting. This limits Automatic to eD2K servers. Clear the minimum
to search Kad.

For a Kad search with alternatives, give both choices a word or phrase
in common. For example, `(alpha OR beta) AND "red pine"` can find
`alpha red pine.bin` and `beta red pine.bin`. The quoted words must
appear together in that order in one reported name. A search for
`rain` skips `Train.bin` because Kad looks for a whole word.

An eD2K server can find `Example Artist - Sample.flac` when you enter
`Example` under **Artist**, even if the server only has the filename.
In **Details**, open **Search observations** and expand **Reported metadata**.
**Unreported** means that reply supplied no value. The daemon never
fills in a missing artist from the filename.

- If local filters excluded every candidate, relax a filter and try again.
  If no candidates arrived, check the connection and search status first.
  An interrupted search can still have useful results.
- If you see **Check the name**, different networks reported conflicting
  titles for the same file. Hover over a result name or press Tab to focus
  it. **Reported file names** shows up to six names. Press Escape to dismiss
  the preview or open **Details** for more.
- Check size and source counts, then queue a file you have permission to
  download. For links, open **Downloads → Add eD2K links**, paste one per
  line and choose **Add links**. Review the outcome for each link.
  If your session expires during submission, note the interrupted link number
  and which links the WebUI skipped. Count nonempty lines starting at one.
  Sign in and check **Downloads** before retrying the interrupted link.
  The WebUI clears the paste when it signs you out. Paste any remaining links
  again when you are ready.

![Desktop Search shows eD2K and Kad results in a table](../../../assets/emulebb-rust/webui-desktop-search.png)

If a link includes a peer hostname, the daemon stores the hint and resolves
it when the job can acquire sources. A selected P2P interface needs a DNS
resolver reachable on that interface. Set `network.hostnameLookup.dnsServers`
if the daemon cannot discover a usable resolver there.

### Choose a download folder

**A category's destination is a shared folder.** The daemon can share
eligible files already in that folder. Choose a dedicated folder on the
daemon host and check its contents before saving.

Open **Categories** (under **More** on a phone). Enter a name and choose
**Add**. To customize the category, edit **Temporary directory**,
**Destination directory**, or **Comment** in its row and choose **Save**.
Clear a directory field to use the daemon's default for new downloads.
An existing partial download keeps its assigned temporary folder.

In **Search**, choose the category under **Download destination** before
queueing a result. If someone deletes the category while Search is open,
choose another category or **Download uncategorized** to continue. In
**Downloads**, use the category selector in a file's row to reassign it.

### Inspect a download

Use **Downloads** to check state, progress, speed, and source counts. Open a
file by name to see its details. On a phone, tap the row's **Actions** button
to open details or start, stop, and verify the transfer. Swipe a wide table
sideways to see its remaining columns. The source table includes discovery
network, connection route, peer software, and address.

- For a queued file, check **Wait reason**. You may need to reconnect,
  restore access to storage or wait for a source or a free download slot.
  **Earliest retry** shows when another attempt becomes possible.
  A peer can keep you in its upload queue after the TCP connection closes.
  A fresh queue rank over UDP can extend the wait. Finding the same peer
  again does not bring the retry forward.
- When a peer finishes one file, the daemon can request another file on
  the same connection. The next file still needs space and a download slot.
- To change the proposed file name before delivery, choose **Edit download
  name** when available, enter the new name and choose **Save name**.
  If another edit arrived, review the current name before saving again.
- If a verified file is waiting for delivery, check the destination folder
  and free space. Wait if the daemon says it will retry automatically.
  When **Retry delivery** appears, fix the problem and choose it to reuse
  the verified data. Check **Delivery** for the final path.

In **Sources**, use **Browse shared files** when available. **Reported by
peer** identifies ratings and media details from that peer in live and saved
lists. Select files, choose **Queue selected** and review each outcome in
**Peer downloads**. If the result is uncertain, use **Check downloads**
before retrying.

![Phone Downloads table with transfer status and progress](../../../assets/emulebb-rust/webui-phone-downloads.png)
![Phone download actions with details, stop, and verification in a bottom sheet](../../../assets/emulebb-rust/webui-phone-download-actions.png)
![Phone download details with transfer information and the Sources tab](../../../assets/emulebb-rust/webui-phone-download-detail.png)

Bookmark the address from a search session, download, or library detail page
to reopen the same item on the same daemon. The paths for those resources are
`/searches/<id>`, `/downloads/<id>`, and `/library/<ed2k-hash>`. The same
address works on desktop and phone and requires the normal WebUI sign-in.

### Share a folder and inspect its files

Open **Sharing** and add a folder you intend to share. Review the ignore rules
and use **Library** to check the file list and inspect a file. The Library row
menu lets you open file details or copy its eD2K link. Each shared folder is
scanned recursively. For a first test, use a dedicated sample folder and
check its contents before sharing it.

In **Library**, select up to 100 files on the page and choose **Enable
sharing for selected** or **Disable sharing for selected**. This changes
sharing for every complete copy of each selected hash. Partial transfers
remain independent. Open **Sharing results** to check each file and use
**Retry failed** if needed.

![Phone Library table with file names and technical columns](../../../assets/emulebb-rust/webui-phone-library.png)

On Windows, use a path relative to the profile, a fully qualified drive
path such as `D:\eMuleBB\Incoming`, or a network share path such as
`\\fileserver\media\Incoming` for Incoming and Temp. For a volume mounted
in a folder, use its fully qualified path, such as `D:\Mounts\Media\Incoming`.
Settings and categories check Windows syntax before saving. Invalid inputs
include `D:Incoming`, `\Incoming`, device namespaces such as `\\.\pipe`,
and path components with invalid characters.

## Command Line

Start with `emulebb-rust --profile PATH`. With no subcommand, Rust opens the
profile and starts the daemon. If you omit `--profile` on startup, the daemon
uses the directory containing the executable. `--help` lists the public
commands and `--version` reports the build identity.

Stop the daemon before using `settings get KEY`, `settings set KEY VALUE`,
`settings reset KEY`, `check-backup UUID` or `import profile EXPORT [--hashes-only]`. Pass an
explicit `--profile PATH` before the subcommand. Relative profile and archive
paths resolve from the calling shell's working directory. `settings get`
prints the saved value with defaults resolved. Successful `set` and `reset`
commands produce no standard output. `import profile` prints a JSON summary. The
[profile import guide](GUIDE-PROFILE-IMPORT.md) explains how to prepare the
archive from a supported earlier client.

Quote paths and values that contain spaces.

```text
emulebb-rust --profile "my profile" settings set network.nickname "Sample Client"
emulebb-rust --profile "my profile" import profile "eMule library.sqlite"
```

After an upgrade, start the new build once and stop it before changing saved
settings from the command line. Profile import can prepare the existing
destination as part of the offline operation.

## Shutdown, Updates And Rollback

Stop gracefully using the console/API shutdown operation or the process/service's
normal stop. Preserve the stopped profile, payloads and old binary before an
update. Check the selected build's release notes for the supported upgrade
baseline. Version 0.1.2 opens schema 164 directly and upgrades schemas
147–163 automatically. Stable 0.1.1 uses schema 150. The database upgrade
leaves the bootstrap TOML unchanged. The Android app separately updates
its WebUI path when the installed version changes.

When a build supports the existing profile schema, its first startup backs up
the database and any existing bootstrap TOML before applying a required
upgrade. The backup lives in `.emulebb-upgrade-<id>/backup` under the profile.
Saved settings carry forward. The [schema 164 upgrade](GUIDE-RECOVERY.md#upgrade-to-012)
also keeps the previous startup behavior for automatic connections,
list downloads and public STUN. Other settings without a saved override
use the new build's defaults, including values it computes for your profile.
The Android app saves bootstrap settings when you tap **Save settings**
or when **Start** needs to refresh the bundled WebUI location. If an upgrade is required, the app completes it and keeps the
previous settings in the backup before saving your changes.
If a Nightly upgrades a profile previously used for startup or import with
Stable, restore the original stable backup with the matching binary when
switching back. If the profile has only been used with Nightlies, Stable can
open it when it supports the schema.

On Android, manual recovery requires direct access to the app's private profile
directory. Android's app sandbox keeps the database, settings, and recovery
backups outside a standard file manager's reach. Android can block installation
of an older Stable APK over a newer Nightly. Preserve the backup outside the
app before uninstalling, because Android removes private app data on uninstall.

### Check one backup before rollback

Leave the current profile where it is. Stop the daemon and close other
commands and database tools. Find the backup path printed after upgrade or
look for `.emulebb-upgrade-<UUID>/backup` in the original profile. Choose
the backup you intend to restore. Pass only its UUID, as in this example.

```text
emulebb-rust --profile "my profile" check-backup 72492b2a-6516-43da-bdf0-56a963ea8200
```

The command uses the existing `.emulebb-profile.lock` and reads one native
backup under that profile. Use local, regular files and directories. The
checker refuses symbolic links or Windows reparse points inside the selected
layout. It cannot establish a snapshot if either database has SQLite sidecars.
Keep those files with their database. If a lock is missing, verify that you
selected the original stopped profile. The check never creates a lock,
starts services, migrates data or restores files.

A successful check exits with code 0. It verifies the supported schema marker,
SQLite `quick_check`, foreign keys, the profile identity and any backup
bootstrap up to 1 MiB. Absence of the bootstrap can be legitimate. A nonzero
exit means the check did not pass. Read the diagnostic before moving files.
An unsupported schema or an unknown current identity leaves recovery
unconfirmed.

The backup records neither the exact build nor the snapshot time. Copying
a database can change its modification time. Use your upgrade records to
select the matching earlier binary and assess how old the saved progress is.
This check cannot verify external payloads or guarantee that a build can
resume transfers.

### Restore the selected backup

To restore an upgrade backup when you have profile access, stop every process
using the profile. Move the current database, any SQLite `-wal`, `-shm`, or
`-journal` files, the bootstrap TOML, and any pending
`.emulebb-profile-upgrade.json` out of the profile to a separate location. Copy
`emulebb-rust-metadata.db` from the backup into the original profile directory.
Copy `emulebb-rust-settings.toml` from the same backup if it exists. A profile
created through offline settings may predate bootstrap creation. On Linux,
macOS, and BSD, restore the TOML with `install -m 600 BACKUP_TOML PROFILE_TOML`
so only the profile owner can read the API key. Start the
matching earlier build against that profile. Keep payloads and shared files in
their existing locations. Restoring the backup also restores recorded settings
and transfer progress to that point in time.

An unsupported older schema requires a fresh profile. Keep the previous
profile and binary available to access its state. The profile importer
reads the earlier configuration and applies completed-library data to a
current Rust profile after any supported destination upgrade. See
[the import guide](GUIDE-PROFILE-IMPORT.md).

If an upgrade reports an invalid saved setting, use the previous build to
correct it while the daemon is stopped, then retry. For a blank
`network.p2p.bindInterface`, set a valid interface name with the previous build.
Use `settings reset network.p2p.bindInterface` only if you want to use the
default network interface. Pass `--profile PATH` before the settings command.

## When Startup Fails

A direct Windows or Unix launch exits with status `0` after a successful
requested stop. Invalid command-line syntax normally returns `2`. A failed
startup or runtime error can return `1`. A forced Windows termination can
also return `1`. Check the first error, whether the daemon ever served
authenticated requests and whether it logged a completed shutdown before
deciding to retry.

- For invalid bootstrap settings or an unavailable profile, check standard
  error even if there is no log file. Correct the settings or restore the
  intended writable mount. A busy profile requires its current owner to
  finish. Leave the lock file in place.
- For a busy REST listener, free the selected port or change the private
  bootstrap setting below. Start one instance after correcting the problem.
- If peer networking stays offline after you try to connect, check the log
  for the configured TCP or UDP port. For a conflict on a fixed port, free the
  port and choose **Servers > Connect** when you want to reconnect. Automatic
  startup can retry a lost route or unavailable gateway. A port assigned by
  a VPN provider follows the provider's renewal and replacement rules.

## Logging And Listener Troubleshooting

Regular builds log INFO and above to the console, bounded REST buffer and daily
JSON Lines under `<profile>/logs`. The logger retains the newest eight files.
A file output failure triggers a warning and leaves console/API logging available. `RUST_LOG`
controls the tracing filter, for example `warn` or `info,emulebb_core=debug`.
The API buffer retains 2,000 entries and truncates rendered messages at 4 KiB.
Clearing that buffer does not delete retained files.

In **Diagnostics**, select **Download support report** to save a limited
JSON file for local review. It contains build details, log limits and counts,
event times, severity, components, categories and operating system error
summaries. Slow file delivery events can include dispatch and elapsed times
in milliseconds. When cleanup has to wait for capacity, the report can show
how many jobs were deferred. A missing or truncated log can leave gaps.
Review the file before sharing it. The WebUI sends nothing to support
automatically.

**Capture private bundle** is a separate, confirmed download for your own
troubleshooting. It contains the API key, local paths, content and peer
identifiers and raw logs. Keep this file private.

On Windows, REST socket error 10013 means access denied. It can involve reserved
ports, exclusive socket ownership or security software. Inspect the REST address
in the error separately from your P2P interface. Use these checks for the default port.

```powershell
netsh interface ipv4 show excludedportrange protocol=tcp
Get-NetTCPConnection -LocalPort 20017 -ErrorAction SilentlyContinue
```

Choose an available loopback port if needed. Stop the daemon and set
`bind_addr = "127.0.0.1:14711"` under `[rest]` in the private bootstrap TOML.
Restart the daemon and browse to that address. This does not change eD2K/Kad
ports. For ambiguous P2P routing,
`Get-NetAdapter | Select-Object Name, Status` identifies Windows interface names.
Save the intended name with the offline settings command above, then restart.

The browser console is served at the REST origin root, with history routes such
as `/downloads` and static `/assets`. Reverse-proxy subpath mounting is not part
of the current deployment contract. Keep the complete packaged asset directory.

## Common Problems

| Symptom | First check |
| --- | --- |
| Executable will not start | CPU/package match and the selected build's host dependencies |
| Console assets missing | Complete package layout, adjacent `webui`, configured asset root |
| API returns 401 | Exact private `X-API-Key`. Do not substitute Basic/Bearer authentication |
| REST bind fails | Occupied/reserved port and configured loopback listener, separately from P2P |
| Default route ambiguous | Explicit intended P2P interface, then persist through Settings |
| Schema rejected | Preserve the old profile. Select an entirely fresh profile for the new binary |

Regular logs are available in the console, bounded API log buffer and retained
profile log files. Diagnostic bundles are **private operator evidence** and can
contain the exact API key, paths, identifiers and logs. Do not attach them
unreviewed to a public issue. Report suspected vulnerabilities through the
[private security route](https://github.com/emulebb/emulebb-rust/security/advisories/new).

See also [API consumers](../api/GUIDE-API-CONSUMERS.md),
[contributors](GUIDE-CONTRIBUTING.md), or [release scope](../RELEASE-SCOPE.md).
