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
XDG or Local AppData fallback; an unwritable executable directory fails visibly.
Open `http://127.0.0.1:20017/` and enter
`change_me_123change_me_123change_me_123`. Choose your own key in the private
`emulebb-rust-settings.toml` bootstrap for your deployment. Existing profiles are never
overwritten by startup. Use `--profile <writable-directory>` to override the
profile; missing directories/configuration are created. Relative arguments
resolve from the shell working directory. `--profile .` equals the default only
when the shell working directory is the executable directory.

| Launch mode | Profile selection |
| --- | --- |
| Direct daemon, every platform | Directory containing the executable |
| Explicit `--profile <directory>` | Selected directory; relative to shell working directory |
| Linux desktop launcher / AppImage | Explicit `$XDG_CONFIG_HOME/emulebb-rust` or `~/.config/emulebb-rust` |
| macOS app launcher | Explicit `~/Library/Application Support/emulebb-rust` |
| Official container | Explicit `/config/emulebb-rust` |
| Android APK | App-owned private profile; controlled by the foreground service |
| Android native archive / Termux | Directory containing the executable, or explicit `--profile` |

Installed CLI binaries may live in read-only directories; pass a writable
`--profile` instead of running them with elevated permissions. A profile
override does not repair an incompatible database.
The one-shot [stock/MFC importer](GUIDE-PROFILE-IMPORT.md) retains its explicit
manifest-validation workflow.

Follow the [portable update procedure](GUIDE-DOWNLOADS-PLATFORMS.md#update-a-portable-installation)
to replace the application files and preserve the selected profile and payloads.

**REST binding does not select offline P2P.** Startup may fetch trusted discovery
inputs and start configured networking. Use a deliberately isolated configuration
and the supported harness when testing offline; a first launch is not that harness.

## Profile And Control-Plane Settings

The minimal bootstrap TOML owns REST binding/authentication and optional asset
location. The canonical ready configuration is:

```toml
[rest]
bind_addr = "0.0.0.0:20017"
api_key = "change_me_123change_me_123change_me_123"
```

Startup rejects
blank, documented placeholder, whitespace-padded, non-printable and shorter-than-32
character keys. The ready starter key has 39 ASCII characters. Unix profile and
bootstrap permissions are private (`0700`/`0600`); permissive existing bootstrap
files are rejected with a remediation message. Never commit this file.

Mutable client/network settings live in SQLite and are exposed by Settings and
the [API](../api/GUIDE-API-CONSUMERS.md). Do not add a second set of runtime keys
to bootstrap TOML. The default listener accepts connections on every IPv4
interface. Open `http://127.0.0.1:20017` locally or use the host's address from
another device. The daemon serves authenticated plain HTTP. `webui` normally sits beside the executable;
optional `[rest].web_root_dir` resolves relative to the profile when not absolute.

In **Settings → Network**, **Client identity** defaults to **eMuleBB Rust**.
Select **Stock eMule 0.72a** to omit the mod tag from peer handshakes.
Both modes default to `https://emulebb.org` as the nickname. Changes
to either setting take effect after restart.

## Connect And Check Reachability

Review **Network**, **Servers** and **Kad** in the console. Check your intended
P2P interface and incoming/category directories before starting transfers.
First-run listener defaults are eD2K TCP 20019, Kad UDP 20020 and REST TCP 20017.
Router/firewall/container mappings must match your chosen settings; High ID is
not guaranteed behind every NAT, router or VPN.

If route detection is ambiguous, stop the daemon and save the intended interface:

```text
emulebb-rust --profile "PATH_TO_PROFILE" settings set network.p2p.bindInterface "INTERFACE_NAME"
```

Restart the daemon after saving. Resolve an ambiguous P2P bind before starting
transfers. VPN use is optional and does not itself establish native leak-safety proof.

Fresh discovery initialization is tracked in SQLite independently of list
contents. Failed initialization leaves the console available and retries at the
next launch. An explicitly initialized empty list stays empty; Kad does not
silently use hidden fallback seeds, while explicit operator bootstrap endpoints
remain available. Validated `server.met`/`nodes.dat` input records are imported
into SQLite; those source files are not written as profile state. Runtime
persistence qualification remains tracked by
[RUST-FEAT-062](https://github.com/emulebb/emulebb-rust/issues/233).

## Search, Download And Share

In 0.1.1 and later, open the same daemon address on your computer or phone.
On a phone, the bottom navigation gives you **Downloads**, **Search**, and
**Library**. Open **More** for settings, sharing, and network tools.
Dark is the default appearance in 0.1.1. Choose Light or System from the
appearance menu to change it. The screenshots show example data.

### Search and queue

Open **Search**, choose eD2K or Kad, and enter a file name such as **Sample
File**. Check the size and source counts, then queue a result you are entitled
to download. Availability depends on other peers and on your network
connection. If you already have a file link, open **Downloads** and choose
**Add eD2K links**.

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
archive from stock eMule or eMuleBB MFC.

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
baseline.

When a build supports the existing profile schema, its first startup backs up
the database and any existing bootstrap TOML before applying a required
upgrade. The backup lives in `.emulebb-upgrade-<id>/backup` under the profile.
Saved settings carry forward. Settings without a saved override use the new
build's defaults, including values it computes for your profile.
The Android app saves bootstrap settings when you tap **Save settings** or
**Start**. If an upgrade is required, the app completes it and keeps the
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
profile and binary available to access its state. The stock/MFC importer
reads the old eMule configuration and applies completed-library data to a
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
- If the WebUI opens but peer networking stays offline, check the log for
  the configured TCP or UDP port. For a conflict on a fixed port, free the
  port and choose **Servers > Connect** when you want to reconnect. Automatic
  startup can retry a lost route or unavailable gateway. A port assigned by
  a VPN provider follows the provider's renewal and replacement rules.

## Logging And Listener Troubleshooting

Regular builds log INFO and above to the console, bounded REST buffer and daily
JSON Lines under `<profile>/logs`. The logger retains the newest eight files;
file-output failure warns and leaves console/API logging available. `RUST_LOG`
controls the tracing filter, for example `warn` or `info,emulebb_core=debug`.
The API buffer retains 2,000 entries and truncates rendered messages at 4 KiB;
clearing that buffer does not delete retained files.

In **Diagnostics**, select **Download support report** to save a limited
JSON file for local review. It contains build details, recent event times,
severity, categories, error summaries and counts of skipped records. A
missing or truncated log can leave gaps. Review the file before sharing it.
The WebUI sends nothing to support automatically.

**Capture private bundle** is a separate, confirmed download for your own
troubleshooting. It contains the API key, local paths, content and peer
identifiers and raw logs. Keep this file private.

On Windows, REST socket error 10013 means access denied. It can involve reserved
ports, exclusive socket ownership or security software. Inspect the REST address
in the error separately from your P2P interface. For the default port:

```powershell
netsh interface ipv4 show excludedportrange protocol=tcp
Get-NetTCPConnection -LocalPort 20017 -ErrorAction SilentlyContinue
```

Choose an available loopback port if needed. Stop the daemon and set
`bind_addr = "127.0.0.1:14711"` under `[rest]` in the private bootstrap TOML.
Restart the daemon and browse to that address. This does not change eD2K/Kad
ports. For ambiguous P2P routing,
`Get-NetAdapter | Select-Object Name, Status` identifies Windows interface names;
save the intended name with the offline settings command above, then restart.

The browser console is served at the REST origin root, with history routes such
as `/downloads` and static `/assets`. Reverse-proxy subpath mounting is not part
of the current deployment contract. Keep the complete packaged asset directory.

## Common Problems

| Symptom | First check |
| --- | --- |
| Executable will not start | CPU/package match and the selected build's host dependencies |
| Console assets missing | Complete package layout, adjacent `webui`, configured asset root |
| API returns 401 | Exact private `X-API-Key`; do not substitute Basic/Bearer authentication |
| REST bind fails | Occupied/reserved port and configured loopback listener, separately from P2P |
| Default route ambiguous | Explicit intended P2P interface, then persist through Settings |
| Schema rejected | Preserve the old profile; select an entirely fresh profile for the new binary |

Regular logs are available in the console, bounded API log buffer and retained
profile log files. Diagnostic bundles are **private operator evidence** and can
contain the exact API key, paths, identifiers and logs. Do not attach them
unreviewed to a public issue. Report suspected vulnerabilities through the
[private security route](https://github.com/emulebb/emulebb-rust/security/advisories/new).

Next: [API consumers](../api/GUIDE-API-CONSUMERS.md),
[contributors](GUIDE-CONTRIBUTING.md), or [release scope](../RELEASE-SCOPE.md).
