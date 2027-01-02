---
description: Find the eMuleBB Rust profile, resume verified downloads and protect settings and files across upgrades and restarts.
---

# Storage and recovery

**Keep the profile and the files it describes.** The profile contains
your identity, transfer records and settings. Downloaded content can live
on a different disk. Back up both before moving a long-running installation.

## Find the active profile

A direct launch defaults to the executable directory. Launchers, containers
and Android can select other locations. Check the
[platform paths](GUIDE-DOWNLOADS-PLATFORMS.md#reopen-an-existing-profile)
before starting a different binary. For unattended CLI use, give
`--profile` an absolute path on persistent, writable storage.

| What to keep | What it contains |
|---|---|
| `emulebb-rust-metadata.db` and related SQLite files | Profile identity, saved settings, download and library state, and network records |
| `emulebb-rust-settings.toml` | Management listener, API key and optional WebUI location |
| Temporary, incoming and shared directories | Partial downloads, delivered content and files offered to peers |

Run one daemon per profile. For a file-based backup, stop the daemon,
wait for it to exit and close tools using the profile. Copy the whole
profile privately and preserve external payloads. An upgrade backup of
the database cannot recover a deleted file on another disk.

## If the daemon will not start

Check the first message in the terminal or the launcher log. A missing
volume, an invalid settings file or a profile already in use can prevent
the daemon from opening its own log. Verify the profile path and storage
mounts before starting again. Leave the lock file in place. Close the
other instance if you intend to take over its profile.

Check for another process using the management port. If the WebUI opens
but peer connections stay offline, see
[fixed port conflicts](GUIDE-NETWORKING.md#webui-opens-but-the-network-stays-stopped).

A direct launch can exit with code 1 for several startup failures. Use
the diagnostic to decide what to correct. If a supervisor repeatedly
starts the daemon, pause it while correcting the cause. Restart once and
check that the expected queue and shared folders appear.

## Resume after an interruption

1. Check that the usual volumes are mounted and writable. Verify free
   space in both the temporary and destination directories. On Unix,
   check free inodes as well as bytes. Keep the temporary file until
   delivery finishes. Allow room for a full copy at the destination. If the
   filesystem cannot rename the staged file into place, delivery can need
   room for a second copy there.

   When a job would otherwise wait for space, the daemon checks for an
   already allocated temporary file on supported local NTFS and ext4
   volumes. A sparse file can have the full length and still need space
   for missing blocks. If allocation cannot be confirmed, the remaining
   bytes stay in the estimate.
2. Start with the same profile. If the queue and settings look new,
   stop and verify the launch path before adding jobs again.
3. Open **Downloads** and inspect a job's progress, sources and wait
   reason. The daemon reconciles saved progress with available data.
   Bytes still in flight or awaiting verification can require another
   transfer. A stopped job still needs an explicit start.
4. If verification finished but delivery failed, restore the destination.
   Let automatic retries run. When the job offers **Retry delivery**,
   use it to deliver the existing data. Check the final path before
   removing any files.

[Download recovery tests](GUIDE-SCALABILITY.md#smaller-systems-and-restart-recovery)
describe the tested restart and storage failures. Disk loss, corruption
and overwritten content require separate recovery from your own backups.

## When verified progress drops

If a temporary payload is missing or too short, the daemon can withdraw
the affected ranges from sharing. Restoring the old file length alone
does not verify its content. Keep the profile and the original files
together, restore the volume if it was disconnected, then check the job
again. Avoid creating an empty replacement for a missing payload.

A peer can still receive its place in the upload queue even when the
daemon cannot confirm which parts are available. An incoming UDP queue
check uses recent storage information. It does not start a disk read.

## Upgrade to 0.1.2

Stable 0.1.1 uses schema 150. The 0.1.2 daemon opens schema 164 directly
and upgrades schemas 147–163 automatically. Stop the old version first.
Keep a copy of its binary and use the same profile with the new version.
Older unsupported schemas need a fresh profile.

**An upgraded profile can still connect automatically.** The upgrade
keeps saved choices, including settings you turned off. If you used
the previous defaults, automatic connection stays on. Automatic list
downloads and public STUN stay off on Android and on elsewhere. To use
the new defaults, select **Use default** for each option in **Settings**,
save and restart.

If you upgrade from schema 161 or earlier, the automatic port preference
cache starts empty. With automatic UPnP mapping, a later start may ask
the same router for a previously verified port. The daemon still has to
obtain a new grant and check inbound traffic. Manual forwards and ports
assigned by your VPN provider stay under your control.

Saved sources survive the upgrade under the usual retention rules. The
daemon keeps alternative TCP listeners for a known peer. Only a new
authenticated transfer that contributes to a verified part can establish
a preferred listener. An old address or a reported part list cannot.

The upgrade backs up the database and existing bootstrap file before
changing the database. New settings use their defaults unless the
profile has a saved override. On desktop the bootstrap TOML stays
unchanged. The Android app updates its versioned WebUI location.

If an upgrade fails, preserve the profile, backup and error message.
Do not edit schema numbers or delete a pending upgrade record to force
startup. For manual rollback, stop the daemon and use the offline
[backup check](GUIDE-GETTING-STARTED.md#check-one-backup-before-rollback)
before following the [restore procedure](GUIDE-GETTING-STARTED.md#restore-the-selected-backup).
Use the earlier binary that matches that backup. Restoring an older
database also restores the progress recorded at that time.

## Why recovery can take time

SQLite groups related writes into transactions. Bounded batches limit
the time one operation occupies the writer. A crash can still interrupt
work between batches or between a database update and a filesystem
operation. The daemon checks durable state and the filesystem on restart.

An unchanged share can reuse its saved fingerprint. New, changed or
unreadable files can need more work. Check **Library**, **Diagnostics**
and **Logs** for scan progress, storage pressure and repeated failures.
Avoid deleting the database to speed up a scan. For implementation
details see [Architecture](../design/architecture.md).
