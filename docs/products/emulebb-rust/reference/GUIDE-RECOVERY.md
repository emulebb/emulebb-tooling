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

## Resume after an interruption

1. Check that the usual volumes are mounted and writable. Verify free
   space in both the temporary and destination directories. On Unix,
   check free inodes as well as bytes.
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

## Upgrade to 0.1.2

Stable 0.1.1 uses schema 150. The 0.1.2 daemon opens schema 159 directly
and upgrades schemas 147–158 automatically. Stop the old version first.
Keep a copy of its binary and use the same profile with the new version.
Older unsupported schemas need a fresh profile.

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
