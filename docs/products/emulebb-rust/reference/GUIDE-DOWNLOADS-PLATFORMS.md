---
description: Choose and install an eMuleBB Rust package for your operating system and CPU.
---

# Downloads And Platforms

Choose a runnable package for the operating system and CPU that will keep
eMuleBB Rust running. You can control downloads and seeding in a browser on
another device. Prebuilt packages need no Rust toolchain. Choose the newest
numbered Stable release for regular use. Dated Nightly prereleases are for
testing. [Download eMuleBB Rust](https://emulebb.org/downloads/)

See [first launch](GUIDE-GETTING-STARTED.md) before starting the daemon, and the
[release scope](../RELEASE-SCOPE.md) for the current compatibility rules.

### Pick a deployment

| I have… | Start with… | Check before launching |
| --- | --- | --- |
| A PC or Mac | [Windows](#windows), [macOS](#macos-intel-and-apple-silicon) or [Linux](#linux) | Writable profile, private console and folder permissions |
| A NAS | [Containers](#containers) or a [native NAS package](#native-nas-packages) | CPU, volume paths and package-specific test coverage |
| An always-on server | [Linux](#linux), [BSD](#bsd-native-packages) or [containers](#containers) | Storage mounts, restart policy and service account |
| A phone or TV | [Android](#android-apk-or-native-shell) | System ABI, foreground service and storage access |
| A small board or router | [Linux](#linux) or [OpenWrt](#openwrt) | Memory, free space and the exact platform build |

For a small host, review the [measured workloads](GUIDE-SCALABILITY.md).
Before exposing a listener, check [networking and security](GUIDE-NETWORKING.md).
Keep peer ports separate from browser access. Package availability and
test coverage vary by release. Use the selected release's checksums and
installation reports for that build.

## Choose A Native Package

The filenames below are suffixes following `emulebb-rust-v<VERSION>`. `x64`,
`x86_64` and `amd64` refer to the same CPU family. `ARM64` and `aarch64` both refer to
64-bit Arm. Match the package to the system running the daemon,
which can differ from the computer displaying its browser console. The
selected release lists the packages available for each CPU.

On the [latest Stable release](https://github.com/emulebb/emulebb-rust/releases/latest),
open **Complete package index** to find packages outside the main table.
Use the index for that same version to find its checksums and candidate manifest.

| System | CPU | Runnable package |
| --- | --- | --- |
| Windows | x64 / ARM64 | `-windows-x64.zip`, `-windows-arm64.zip`, or `-scoop.json` |
| Windows 10 (32-bit) | x86 | `-windows-x86.zip` when listed in the release notes |
| Debian and Ubuntu | x64 / ARM64 | `-linux-amd64.deb` / `-linux-arm64.deb` |
| Linux, portable GNU | x64 / ARM64 | `-linux-x86_64.AppImage` / `-linux-aarch64.AppImage` |
| Linux, static musl | x64 / ARM64 | `-linux-amd64-musl.tar.zst` / `-linux-arm64-musl.tar.zst` |
| Fedora | x86_64 / ARM64 | `-linux-x86_64.rpm` / `-linux-aarch64.rpm` |
| Arch Linux and Arch Linux ARM | x86_64 / ARM64 | `-linux-x86_64-arch.pkg.tar.zst` / `-linux-aarch64-arch.pkg.tar.zst` when listed for your CPU |
| IBM Z Linux | s390x | `-linux-s390x-gnu.tar.zst` when listed in the release notes |
| LoongArch Linux | LoongArch64 (`loong64`) | `-linux-loong64-gnu.tar.zst` when listed in the release notes |
| Other GNU/Linux ports | ARMv7 hard-float / i686 / RISC-V64 / PPC64LE | [GNU archives](#portable-gnu-archives-for-ibm-z-and-loongarch64) only when listed in the selected release |
| Alpine Linux | x86_64 / ARM64 | `-linux-x86_64-alpine.apk` / `-linux-aarch64-alpine.apk` and the matching signing key |
| OpenWrt | x86_64 / ARM64 | `-linux-x86_64-openwrt.apk` / `-linux-aarch64-openwrt.apk` for the named firmware target |
| FreeBSD 15.1 | x64 / ARM64 | `-freebsd-x64.pkg` / `-freebsd-arm64.pkg` |
| OpenBSD 8.0 | x64 / ARM64 | `-openbsd-x64.tgz` / `-openbsd-arm64.tgz` |
| NetBSD 11.1 | x64 / ARM64 | `-netbsd-x64.tgz` / `-netbsd-arm64.tgz` |
| DragonFly BSD 6.4.2 | x64 | `-dragonfly-x64.pkg` |
| macOS | Intel / Apple Silicon | `-macos-x64.dmg` for Intel, `-macos-arm64.dmg` for Apple Silicon or `-macos-universal2.dmg` for both when listed |
| Android devices | ARMv7 / ARM64 / x86_64 | [Choose one APK](#choose-an-android-apk) for Android 9 or later |
| Android native shell | ARM64 / x86_64 | `-android-arm64-v8a.tar.zst` / `-android-x86_64.tar.zst` |
| Linux containers (OCI) | Linux amd64 / arm64 | Debian 13 or Alpine image from GHCR |
| Docker Compose and generic NAS | Linux amd64 / arm64 | `-compose.zip` for direct Debian, `-nas-compose.zip` for NAS or [`-gluetun-compose.zip` for VPN recipes](#choose-a-compose-recipe) when listed |
| Synology DSM | x86-64 / ARM64 | `-synology-dsm-amd64.spk` / `-synology-dsm-arm64.spk` |
| QNAP QTS | x86-64 / ARM64 | `-qnap-qts-amd64.qpkg` / `-qnap-qts-arm64.qpkg` |

[Verify the package checksum](#what-each-supporting-file-does) before installation.
For a direct native launch, restrict TCP port 20017 with the host firewall
before starting the daemon. The default listener accepts connections on
every IPv4 interface. Open `http://127.0.0.1:20017/` on the daemon host.
The [first-launch guide](GUIDE-GETTING-STARTED.md#profile-and-control-plane-settings)
explains the native starter key and how to replace it in the private
`emulebb-rust-settings.toml`. Replace it before allowing remote access.

[Containers](#containers) and the [Android app](#android-application)
generate a private key on first setup. Keep the key from your existing
profile when you update.

## Android qualification

[Stable 0.1.1](https://github.com/emulebb/emulebb-rust/releases/tag/rust-v0.1.1) ships a signed universal APK for Android 9
(API 28) or later. The [signed package](https://github.com/emulebb/emulebb-rust/actions/runs/51157752944/job/158323052552)
passed emulator tests from [API 28](https://github.com/emulebb/emulebb-rust/actions/runs/51157752944/job/158323057632)
through [API 37](https://github.com/emulebb/emulebb-rust/actions/runs/51157752944/job/158323060892), including an
[in-place upgrade](https://github.com/emulebb/emulebb-rust/actions/runs/51157752944/job/158323059680) from 0.1.0 on API 34. Physical devices, Android TV and
Fire OS have separate test results.

## Reopen An Existing Profile

Before changing the launcher, user account or installation directory, check
that the intended profile is mounted and writable. Look for your existing
`emulebb-rust-settings.toml` and database. A new writable directory can start
a fresh identity. If your usual settings or downloads are missing, stop
the daemon and check the path before continuing.

A direct launch defaults to the directory containing the executable. An
explicit `--profile` overrides that default and the Linux and macOS launcher
defaults. Relative paths start in the caller's working directory, so use an
absolute path when a shortcut or scheduled task might change directories.
If the selected profile cannot be opened, check its permissions and whether
another daemon already owns it. For a container, verify the persistent
profile volume before replacing the container.

When replacing 0.1.1 with 0.1.2, stop the earlier daemon before the new
one opens its profile. See [storage and recovery](GUIDE-RECOVERY.md) for
automatic upgrades, backup checks and matching-binary rollback.

## Verify Unattended Operation

A new profile starts disconnected, even when a service manager launches
the daemon at boot. To resume transfers without opening the WebUI,
[enable automatic connection](GUIDE-GETTING-STARTED.md#connect-automatically-on-startup)
and supply a server list or Kad contacts.

1. Start eMuleBB with its intended profile and writable storage. Allow room for
   the temporary payload, the delivered copy, and the free-space reserve. The
   default `0` means automatic and reserves 1% of each destination filesystem's
   total capacity, from 64 MiB to 1 GiB. An 8 GiB filesystem reserves about 82 MiB.
   Positive settings reserve a fixed number of bytes. On a shared volume, the
   check counts both copies and applies the largest applicable reserve once.
   Check the space available to the daemon's account.
2. Turn off the display as you normally would and wait past the previous idle
   sleep timeout. Open the WebUI from another device on the LAN, authenticate,
   and verify that a download with reachable sources still makes progress.
3. Run the same check overnight. For a deployment configured to start
   automatically, also reboot the host and verify that the expected profile
   and storage are available and that a partial transfer resumes.

Open **Diagnostics > Storage** in the WebUI to see the path, role, total
capacity and available space for each location. The daemon measures the
filesystem behind each path, using the space available to its own account.
Paths on the same filesystem can show the same numbers. Count that capacity
once. An unavailable measurement leaves the path listed so you can check the
mount and permissions. If a mount stalls, the other measured locations
remain visible. A download's assigned temp path remains listed
through storage retirement, including for stopped downloads after a
category changes. A pending delivery's original destination remains
listed as Incoming until recovery settles, even if the category now
points to another directory.

If a drive or mount disappears during a direct copy, restore the original
destination at its configured path so the daemon can verify it before
retrying the delivery.

## Windows

Check **Settings → System → About → System type** on the PC that will run
eMuleBB. Choose `-windows-x64.zip` for 64-bit Windows on Intel or AMD, or
`-windows-arm64.zip` for Windows ARM64. On Windows 10, if System type reports
a 32-bit operating system, choose the Rust `-windows-x86.zip` listed in Stable. A 32-bit Windows installation needs the x86 ZIP even on an x64-capable
processor.

If you use Scoop on x64 or ARM64, choose the **Scoop manifest** from
[Windows downloads](https://emulebb.org/downloads/#package-windows).
The manifest selects the matching ZIP and includes its SHA-256.

Extract the complete ZIP into a writable application directory. Keep `webui`
and the packaged runtime files beside `emulebb-rust.exe`, then double-click
the executable or run the following command in that directory.

```powershell
.\emulebb-rust.exe
```

If an older Windows ZIP reports that `VCRUNTIME140.dll` is missing, install the
current [Microsoft Visual C++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist)
for the ZIP's architecture and launch the executable again.

If Windows Defender Firewall prompts on first launch, allow inbound access
on the network profile you use for peer traffic or remote WebUI access. On
a trusted home LAN, select **Private networks**. Keep the browser console on
loopback if you only use it from the daemon PC.

The default profile and `emulebb-rust-settings.toml` are beside the executable.
For a separate writable profile, run
`.\emulebb-rust.exe --profile <profile-directory>`. Open the browser console as
described above. The ZIP does not install a Windows service. The hosted
runner version does not establish an oldest supported Windows version.

### Stop the Windows daemon

Use WebUI shutdown or the authenticated REST shutdown request, including
when the daemon has no attached console. In its own console, press Ctrl+C
or, starting in 0.1.2, Ctrl+Break. Wait for the process to exit before
restarting it, moving the profile or updating the program. In 0.1.2 a
second console signal leaves the first shutdown's cleanup running.

Closing the console window, signing out and shutting down Windows can cut
short the time available to save state. Stop eMuleBB first. Forcibly
terminating the process can skip cleanup entirely.

### Update a portable installation

Use this procedure for a Windows ZIP or an extracted Linux or Android shell
archive. Keep the old archive until the new build and your profile are verified.

1. Stop the daemon gracefully from the WebUI or its terminal and wait for it
   to exit. Find the profile you normally use. This is the selected
   `--profile` directory or, for the default portable launch, the executable
   directory. Copy the stopped profile to a backup location. Include the
   bootstrap TOML, all SQLite files, and transfer payloads. Include payloads
   in any configured Temp or Incoming folders outside the profile.
2. Verify the new archive digest against its release checksums. Extract to a
   fresh staging directory. In the existing application directory, replace the
   daemon executable and the complete bundled `webui` directory with the new
   copies. Update the downloaded package's companion executables, runtime
   libraries and documentation that are present in the staging directory.
   Leave the live `emulebb-rust-settings.toml`, SQLite files, profile files,
   and payload directories in place. The staged starter TOML is for a new
   installation.
3. Start the new executable with your usual profile selection. Allow any
   startup migration to finish. Check the version, saved settings and transfer
   state in the WebUI before removing the staging directory.
4. To roll back a migrated profile, stop the new daemon and keep a copy of the
   current state for recovery. Restore the old application files and the
   matching offline profile and payload backup. Start the old build using the
   restored profile.

### Keep a Windows host running

On Windows 10, open **Control Panel → Hardware and Sound → Power Options →
Change plan settings** and set **Put the computer to sleep** to **Never**
for plugged-in operation. The screen can still turn off.

On Windows 11, open **Settings → System → Power & battery → Screen, sleep,
& hibernate timeouts**. Set plugged-in sleep to **Never** and check that
hibernate and lid-close settings suit how you use the PC. The display can
turn off while the PC stays awake. [Windows power settings](https://support.microsoft.com/en-gb/windows/experience/power-battery/power-settings-in-windows-11)

Keep the daemon's console open. You can close the browser and reconnect
later. For the ZIP setup above, launch the executable again after Windows
restarts and use the same writable profile.

## Linux

Choose the matching native CPU package. `uname -m` normally reports `x86_64`
for x64 (`amd64`) or `aarch64` for ARM64. The variants below share the same daemon
and WebUI; choose according to the host's package and library requirements.

### Alpine Linux

Use [Alpine downloads](https://emulebb.org/downloads/#package-linux-alpine)
to get the APK and signing key for the same architecture. Choose
`emulebb-rust-alpine-x86_64.rsa.pub` for x64 or
`emulebb-rust-alpine-aarch64.rsa.pub` for ARM64. Verify the key and package
against the release checksums before trusting the key. These APKs are for
Alpine's package manager.

### Debian/Ubuntu DEB

Choose `-linux-amd64.deb` or `-linux-arm64.deb` and install the downloaded file
through the host package manager. Replace `<downloaded-file>` below:

```sh
sudo apt install ./<downloaded-file>.deb
emulebb-rust --profile "$HOME/.config/emulebb-rust"
```

The CLI command explicitly chooses a writable profile because the installed
binary lives under `/usr/lib/emulebb-rust`. Its bootstrap is
`$HOME/.config/emulebb-rust/emulebb-rust-settings.toml`. Alternatively, use the
desktop launcher, which opens the browser console. Starting in 0.1.2 it uses
`$XDG_CONFIG_HOME/emulebb-rust` when `XDG_CONFIG_HOME` is absolute. An empty
value falls back to `$HOME/.config/emulebb-rust`. A relative value triggers
a warning and the same fallback. This fallback needs an absolute `HOME`.
If neither root is available, pass `--profile` explicitly. The daemon has no
implicit home-directory fallback when called directly.

The dated nightly below declares `libc6 (>= 2.38)`, `libgcc-s1 (>= 4.2)` and
`ca-certificates`. Inspect the chosen build's dependencies; these are not a
promise that every Debian/Ubuntu release can run it.

### Portable GNU AppImage

Choose `-linux-x86_64.AppImage` or `-linux-aarch64.AppImage`. Mark the downloaded
file executable, then launch it; replace `<downloaded-file>` below:

```sh
chmod +x ./<downloaded-file>.AppImage
./<downloaded-file>.AppImage
```

Its launcher uses the same absolute XDG or home directory rules as the
Linux desktop launcher for the profile and bootstrap. Pass
`--profile <profile-directory>` to select another writable location. This
packages the GNU daemon; host kernel, libraries and AppImage runtime/FUSE
compatibility still matter. An exact oldest distribution or FUSE requirement
has not been established here.

### Portable GNU Archives { #portable-gnu-archives-for-ibm-z-and-loongarch64 }

Check the selected release's package index first. These filenames identify
the target architecture. Availability varies by release.

| GNU/Linux system | Archive suffix |
| --- | --- |
| IBM Z | `-linux-s390x-gnu.tar.zst` |
| LoongArch64 | `-linux-loong64-gnu.tar.zst` |
| 32-bit ARMv7 with hard-float libraries (armhf) | `-linux-armv7-gnu.tar.zst` |
| 32-bit x86 (i686) | `-linux-i686-gnu.tar.zst` |
| 64-bit RISC-V | `-linux-riscv64-gnu.tar.zst` |
| 64-bit little-endian PowerPC | `-linux-ppc64le-gnu.tar.zst` |

Check `uname -m` and your distribution's package architecture. For example,
on a Raspberry Pi with a 64-bit kernel, `dpkg --print-architecture` can
still report `armhf`. Choose the ARMv7 build if listed and your CPU
supports ARMv7 or newer. Older ARMv6 CPUs cannot use that build.
Extract the complete archive with a tar/zstd-capable tool, keep the bundled
WebUI beside the daemon and use a writable profile directory.

### Static musl Archive

Choose `-linux-amd64-musl.tar.zst` or `-linux-arm64-musl.tar.zst`. Use a
tar/zstd-capable extractor and preserve the complete layout. For example:

```sh
tar --zstd -xf ./<downloaded-file>.tar.zst
cd emulebb-rust
./emulebb-rust
```

Keep adjacent `webui` files. The writable extracted executable directory is the
default profile, including `emulebb-rust-settings.toml`; pass an explicit
`--profile <profile-directory>` to change it. A compatible CPU/kernel and system
CA certificates are still needed. No exact oldest kernel or minimum RAM/storage
guarantee is established. A Linux musl binary is not an Android binary.

For each Linux variant, keep the daemon or launcher process running and open
the console at `http://127.0.0.1:20017/`. Stop through WebUI shutdown or Ctrl+C
when launched from a terminal. These packages do not install a system service.
The DEB/AppImage browser opener uses port 20017; if you override the REST port,
open the matching URL manually.

Use the [portable update procedure](#update-a-portable-installation) when
replacing an extracted Linux archive.

### Keep a native Linux host running

Set the desktop or laptop power policy to keep the host awake on AC, and
check what closing the lid does. Keep the DEB executable, AppImage file, or
extracted musl archive at a stable path with a persistent, writable profile.
The browser can close while the daemon runs. For a launch over SSH, use a
persistent terminal session or the host's supervisor so disconnecting your
session does not end the daemon. Relaunch after reboot unless you have
configured the host to start the daemon under the intended account.
[systemd service documentation](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

## Chromebook

Chromebooks can run eMuleBB Rust in the Linux development environment
(Crostini) or the ChromeOS Android runtime when those features are available.
Choose a runtime that your device and administrator allow. Device-specific
storage, networking and sleep results are tracked in
[Chromebook qualification](https://github.com/emulebb/emulebb-rust/issues/230).

### Linux development environment (Crostini)

Enable the Linux development environment in ChromeOS and open its Terminal.
Run `uname -m` to identify the container architecture and `getconf GNU_LIBC_VERSION`
to check glibc. Download the matching file from
[GitHub Releases](https://github.com/emulebb/emulebb-rust/releases) and compare
its SHA-256 with the same release's `SHA256SUMS`.

| Terminal architecture | Debian package | Portable archive for an older glibc |
| --- | --- | --- |
| `x86_64` | `-linux-amd64.deb` | `-linux-amd64-musl.tar.zst` |
| `aarch64` | `-linux-arm64.deb` | `-linux-arm64-musl.tar.zst` |

The Stable 0.1.1 DEBs require `libc6 >= 2.38`. Debian 12 containers
with glibc 2.36 can use the matching [static musl archive](#static-musl-archive).
Check the selected DEB's actual dependency with `dpkg-deb -f ./<file>.deb Depends`
before installing a different version.

1. Move the download into **Linux files** in the ChromeOS Files app. Follow the
   [DEB](#debianubuntu-deb) or [static musl](#static-musl-archive) steps. Launch
   the daemon with `--profile "$HOME/.config/emulebb-rust-crostini"` to keep
   its writable profile in the container.
2. Open [the WebUI on port 20017](http://localhost:20017/) in Chrome and enter
   the key for the Linux profile. If Chrome cannot reach the port, check that
   the Linux container and daemon are running and verify access from the
   container first.
3. Keep files used only by the daemon under **Linux files**. For ChromeOS file
   exchange, copy completed downloads into a folder shared with Linux, or
   explicitly share a ChromeOS folder and select its Linux path in the WebUI.
   Keep the active profile and incomplete downloads in the container.

Same-device WebUI access does not require a LAN port forward. If another device
needs access, review ChromeOS **Linux port forwarding** and your network
permissions first. The REST/WebUI port is TCP 20017. The default P2P ports are
TCP 20019 and UDP 20020, each with its own exposure. Keep the WebUI authenticated
and forward only the ports and protocols your setup needs.

### ChromeOS Android runtime

If your Chromebook supports Android 9 or newer and permits installing the
signed APK, verify your APK against the release's checksums and use
the [Android app steps](#android-application). Start its foreground service and
select **Open WebUI** and **Copy API key** in the app. App storage and
Android-shared folders depend on the permissions available on the Chromebook.
Use the Files app to copy completed downloads between runtimes where supported.
Keep the Android profile and the Crostini profile separate.

Keep the [Chromebook sleep and restart checks](#keep-a-chromebook-running) in
your device verification. Record the Chromebook model, ChromeOS version, CPU,
runtime and any administrator restrictions when reporting a result.

## BSD Native Packages

**Plan for temporary storage on OpenBSD, NetBSD and DragonFly BSD.**
The daemon can finish a download and still have its temporary copy on
disk. Removing the job can also leave data behind, even when you request
deletion. On these systems the daemon lacks the atomic move it uses to
protect unrelated files during cleanup. It keeps the cleanup request and
retries it after a restart. A restart alone cannot provide that operation.

Check **Diagnostics > Storage** and the free space on the Temp volume.
If the log says `temporary download directory retained`, leave the job
directory and its ownership marker intact. Re-adding the same file starts
a separate job and can use more space. Follow
[storage cleanup on portable Unix](https://github.com/emulebb/emulebb-rust/issues/231)
for the current limits.

Download the package listed for your BSD release and CPU. Match its SHA-256
against the release's `SHA256SUMS` before giving the package manager access to it.

| System | Install a verified local package | Remove the installed package |
| --- | --- | --- |
| FreeBSD and DragonFly BSD | `pkg add ./PACKAGE.pkg` | `pkg delete emulebb-rust` |
| OpenBSD | `pkg_add -D unsigned ./emulebb-rust-PKG_VERSION.tgz` | `pkg_delete emulebb-rust-PKG_VERSION` |
| NetBSD | `pkg_add ./emulebb-rust-PKG_VERSION.tgz` | `pkg_delete emulebb-rust-PKG_VERSION` |

For the two `.tgz` packages, read `pkgVersion` from the matching
`.manifest.json`. Copy the verified archive to `emulebb-rust-PKG_VERSION.tgz`
using that value. Check the installed version with `pkg_info` before removing
it. Use the local unsigned-package option on OpenBSD for the verified GitHub
archive only.

Installation leaves the daemon stopped. Start it from your user account with
an explicit writable profile. Use `/usr/pkg/bin/emulebb-rust` on NetBSD if
`/usr/pkg/bin` is outside your PATH.

```sh
mkdir -p "$HOME/.emulebb-rust"
chmod 700 "$HOME/.emulebb-rust"
emulebb-rust --profile "$HOME/.emulebb-rust"
```

Open `http://127.0.0.1:20017/` on the daemon host. Follow the
[profile and bootstrap settings guide](GUIDE-GETTING-STARTED.md#profile-and-control-plane-settings)
for the API key and listener settings.

To update or roll back, stop the daemon and back up the profile and any
external Temp and Incoming folders. Use `pkg add -f ./PACKAGE.pkg` to
replace the installed FreeBSD or DragonFly package with the selected version.
For OpenBSD and NetBSD, remove the installed version, then add the verified
replacement with the commands above. Keep both archives until you verify the
update. Package removal preserves the writable profile and transfer data.
Start the selected build with the same profile. For rollback after a schema
upgrade, restore the matching database and private TOML before starting the
earlier build.
[Profile backup and rollback](GUIDE-GETTING-STARTED.md#shutdown-updates-and-rollback)

## macOS Intel And Apple Silicon

In **Apple menu → About This Mac**, check the chip or processor.
Choose `-macos-arm64.dmg` for an Apple chip or `-macos-x64.dmg` for Intel.
For one installer that works on both, choose `-macos-universal2.dmg`.
Version 0.1.1 offers only the two architecture-specific installers. Use the
DMG for your processor when installing that version.

Open the DMG, copy **eMuleBB Rust.app**
to Applications, then launch the installed app. The app is unsigned
and has no Apple notarization. Follow the standard macOS
**Privacy & Security** approval flow.

The launcher starts the daemon and browser console and selects
`~/Library/Application Support/emulebb-rust` for its writable profile. Starting
in 0.1.2 it requires an absolute `HOME` for this default. If `HOME` is missing
or relative, supply `--profile` with a writable directory. The profile's
`emulebb-rust-settings.toml` contains the API key. The app can therefore run from
an installation location that is not writable. Quit the app or use WebUI
shutdown to stop the daemon. The launcher opens port 20017; open the matching
browser URL manually if you choose another REST port.

Directly running `Contents/MacOS/emulebb-rust` instead uses the executable
directory unless `--profile` is supplied; use an explicit writable profile for
that CLI mode. The package declares macOS 12.0, while the retained native smoke
below ran on macOS 15. Treat those as different facts.

### Keep a Mac running

On a desktop Mac, check **System Settings → Energy**. On a Mac laptop, check
**Battery → Options** and enable prevention of automatic sleep on the power
adapter when the display is off, where offered. Check lid-close behavior
before using a laptop as an unattended host. [Apple sleep and wake settings](https://support.apple.com/guide/mac-help/set-sleep-and-wake-settings-mchle41a6ccd/mac)

Leave the launcher running when you close the browser. Reopen the app after a
reboot. If you launch the daemon directly, use the same persistent
`--profile` directory each time.

## Native NAS packages

Choose the CPU of the NAS itself. [Synology DSM](https://emulebb.org/downloads/#package-synology)
uses an `.spk` and [QNAP QTS](https://emulebb.org/downloads/#package-qnap)
uses a `.qpkg`. Both have x64 and ARM64 downloads. The build checks the
package structure and bundled daemon. Installation, startup and removal
on DSM and QTS still need testing.

If your NAS runs Linux containers, the
[NAS Compose bundle](https://emulebb.org/downloads/#package-nas) is also
available. The steps below apply to that bundle and other container setups.

## Containers

Pull runnable images from
[`ghcr.io/emulebb/emulebb-rust`](https://github.com/emulebb/emulebb-rust/pkgs/container/emulebb-rust).
Check the selected release's image inventory for the Debian 13 and Alpine
tags available for Linux `amd64` and `arm64`.

| Tag | Meaning |
| --- | --- |
| `<VERSION>-debian`, `<VERSION>` | Versioned Debian image, including the default |
| `<VERSION>-alpine` | Versioned Alpine variant |
| `nightly-debian`, `nightly` | Moving Debian Nightly aliases |
| `nightly-alpine` | Moving nightly Alpine alias |

Historical Ubuntu version tags and the last `nightly-ubuntu` image are still
available. Use the release notes to identify the default for an older version.

There is no published `latest` alias. Use a verified `@sha256:<digest>` reference
for an exact deployment; moving nightly tags can change. An `.oci.tar.manifest.json`
release attachment is publication evidence, not a runnable container archive.

A container engine must support the selected CPU. Provide writable `/config`
and `/data` mounts, configure `PUID`/`PGID` as appropriate for their ownership,
and keep persistent state when replacing the container. The s6 launcher selects
the profile at `/config/emulebb-rust`, completed downloads at `/data/incoming`
and temporary pieces at `/data/temp`.

For example, in a Linux shell replace `VERSION_FROM_RELEASE` with a published
version and choose `debian` or `alpine` when that variant appears
in its release notes. Set PUID/PGID to the intended volume
owner; Docker chooses the native CPU from the image's multiarchitecture index.

```sh
version='VERSION_FROM_RELEASE'
variant='debian'
docker run --detach --name emulebb-rust \
  -e PUID="$(id -u)" -e PGID="$(id -g)" \
  -p 127.0.0.1:20017:20017/tcp -p 20019:20019/tcp -p 20020:20020/udp \
  -v emulebb-config:/config -v emulebb-data:/data \
  "ghcr.io/emulebb/emulebb-rust:${version}-${variant}"
```

Open `http://127.0.0.1:20017/` on the container host. Enter the private
`[rest]` value `api_key` from the container profile. Read it in a private
terminal and keep it out of logs and support reports.

```sh
docker exec emulebb-rust cat /config/emulebb-rust/emulebb-rust-settings.toml
```

The host publishes the WebUI on loopback only. Before opening it to your LAN,
restrict access to trusted devices. If an older profile still uses the example
key, stop the container and replace the key with a private value first.

Both variants run the daemon under s6. Fresh setup generates a key and
stores the incoming and temporary paths. Setup resumes after interruption
and preserves existing profiles and custom settings. The bootstrap TOML
selects the REST listener. SQLite settings select storage and P2P binding.
Stop with `docker stop emulebb-rust` and restart with
`docker start emulebb-rust`. Preserve both volumes when replacing the image.

Inside the image, s6 can restart the service after setup fails or the daemon
exits, even after a WebUI shutdown. Attempts can repeat while the same
container stays up. Docker's restart counter tracks the container itself.
If startup errors repeat, check `docker logs --tail 100 emulebb-rust` for
the first failure, then stop the container before correcting its settings or
mount permissions. Check for one working WebUI after restarting it. Use
`docker stop` to keep the service down while doing maintenance.

The daemon serves plain HTTP; remote TLS belongs at a reverse proxy. P2P TCP/UDP
routing and reachability need deliberate host/router configuration in addition
to the port mappings.

### Choose a Compose recipe

Stable 0.1.1 offers [direct Compose](https://github.com/emulebb/emulebb-rust/releases/download/rust-v0.1.1/emulebb-rust-v0.1.1-compose.zip)
and [generic NAS Compose](https://github.com/emulebb/emulebb-rust/releases/download/rust-v0.1.1/emulebb-rust-v0.1.1-nas-compose.zip).
Use `compose.example.yaml` from the direct ZIP for a host without a VPN.

**0.1.2 candidate.** The planned `-gluetun-compose.zip` includes all five
recipes below and `SETUP.md`. Check the release inventory for availability
and qualification. Keep the bundled `.env` file. Its `EMULEBB_IMAGE` pins the
same Debian OCI index for the direct and Gluetun ZIPs. Docker selects the
Linux amd64 or arm64 image for the host.

1. **Direct connection.** Use `compose.example.yaml` with `direct.env.example`.
2. **Custom OpenVPN with daemon forwarding.** Use `compose.gluetun.example.yaml`
   with `hide-me.env.example`. Only eMuleBB requests PCP/NAT-PMP leases.
   Keep Gluetun forwarding off. For [manual hide.me forwarding](https://hide.me/en/help/how-do-i-activate-dynamic-port-forwarding/),
   use a Premium login ending in `@pf`.
3. **Proton VPN over WireGuard.** Use `compose.gluetun.proton.example.yaml`
   with `proton.env.example` on its own. Gluetun requests the port and
   eMuleBB reads the assignment through the local control API. Use
   `gluetun-auth.toml.example` to limit its key to `GET /v1/portforward`.
4. **Fixed VPN ports.** Add `compose.gluetun.static.yaml` to the custom
   OpenVPN base. Choose `static.env.example` for separate TCP and UDP ports
   or `static-shared.env.example` for one number on both protocols.
5. **Outbound only.** Add `compose.gluetun.outbound.yaml` to the custom
   OpenVPN base with `outbound.env.example`. Leave inbound peer ports closed.

For recipes 4 and 5, select one overlay and keep both automatic mappers
off. For every VPN recipe, keep Gluetun's firewall enabled, bind peers to
`tun0` with VPN Guard **Block** and choose a resolver reachable through the
tunnel. Keep credentials in private, read-only files outside the bundle.
[Check TCP and UDP reachability separately](GUIDE-NETWORKING.md#run-through-a-vpn).

On a fresh 0.1.2 profile, the WebUI starts with eD2K and Kad disconnected.
Gluetun can establish the VPN before you [start peer networking](GUIDE-GETTING-STARTED.md#connect-and-check-reachability).
Existing profiles keep their saved settings. Before switching recipes,
stop the daemon, back up the profile and follow the migration steps in
[Direct and Gluetun Compose setup](https://github.com/emulebb/emulebb-rust/blob/main/packaging/docker/SETUP.md).

On the December 5 Nightly, a Raspberry Pi behind Hide.me remained waiting
to rebind after Gluetun recovered from a tunnel reset. Restarting the eMuleBB
service restored its peer networks and port leases in that run.
[Physical Pi evidence](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-FEAT-157.md#raspberry-pi-with-gluetun-on-2026-12-06)

### Keep Docker, Podman, or NAS Compose running

- **Docker and Docker Compose.** Keep the host awake and arrange for the Docker
  engine to start after a host reboot. Set `--restart unless-stopped` on
  `docker run`, or put `restart: unless-stopped` under the Compose service.
  A container you deliberately stop stays stopped until you start it again.
  [Docker restart policies](https://docs.docker.com/engine/containers/start-containers-automatically/)
- **Podman.** Configure boot startup through `podman-restart.service` or your
  existing Quadlet setup. Check that the service starts in the same user
  context that owns the container and can access its mounts.
  [Podman restart behavior](https://docs.podman.io/en/latest/markdown/podman-run.1.html)
- **NAS Compose.** Use the appliance's project startup controls and confirm
  that its volumes are mounted before eMuleBB starts. Reuse writable
  `/config` and `/data` mounts with the same `PUID` and `PGID` when the
  container is replaced. After a NAS reboot, check that the existing profile
  is loaded and a partial transfer resumes.

## OpenWrt

The tested OpenWrt 25.12.6 candidate uses writable persistent storage.
Keep the profile, temporary files, and delivered files on the intended
mounted volume. After a router reboot, confirm the volume and network are
ready before starting the daemon again. The firmware smoke used a manual
launch after each boot. If you configure your own supervisor, start the
daemon after storage and networking are ready and pass the same profile and
storage paths on every start.

## Android: APK Or Native Shell

Download the signed APK for the Android app. Tap **Start** to run the daemon as
a foreground service. After a reboot, open eMuleBB and tap **Start** again.
For a native Android shell, choose the archive matching your CPU.

| Alternative | CPU | Filename suffix |
| --- | --- | --- |
| Signed Android app for one CPU, when listed | ARM64 | `-android-arm64-v8a.apk` |
| Signed Android app for one CPU, when listed | ARMv7 | `-android-armeabi-v7a.apk` |
| Signed Android app for one CPU, when listed | x86_64 | `-android-x86_64.apk` |
| Signed universal app for Android 9 or later | ARMv7 / ARM64 / x86_64 | `-android-universal.apk` |
| Native Android shell archive | ARM64 / aarch64 | `-android-arm64-v8a.tar.zst` |
| Native Android shell archive | x86_64 / amd64 | `-android-x86_64.tar.zst` |

For installation steps, see [Android installation](https://emulebb.org/android/).
For supported versions and device tests, see [Android 9 and TV](#android-9-and-tv).

Both native archive builds target API 28 (Android 9) with 16 KiB-compatible
ELF alignment. Published archive evidence covers cross-compilation and ELF
checks. Termux and Fire OS runtime qualification remain open.
[Android feature and evidence](https://github.com/emulebb/emulebb-rust/issues/226)

### Choose an Android APK

Download **one** APK. If you know which types of apps your Android system
can run, choose the matching file. The universal APK works on all three.
The Android version installed on a TV can be 32-bit even if the processor
is 64-bit. With ADB, `adb shell getprop ro.product.cpu.abilist` lists
supported app architectures in preference order.

| Choose this file ending | Use it for | Signed size, [0.1.2 development build](https://github.com/emulebb/emulebb-rust/commit/a4c9cc97acf6305315007a1130f8f6f84cae59d4) |
| --- | --- | ---: |
| `-android-arm64-v8a.apk` | Most recent phones, tablets and 64-bit Android TV systems | 52.3 MB |
| `-android-armeabi-v7a.apk` | 32-bit ARM Android, including some TVs with a 64-bit CPU | 39.2 MB |
| `-android-x86_64.apk` | 64-bit Intel or AMD Android | 56.6 MB |
| `-android-universal.apk` | Unsure which app ABI your system supports | 136.2 MB |

For a released build, check the download table and verify the exact
filename against `SHA256SUMS` before installing.

**Updating a GitHub install.** Install a newer GitHub APK over the existing
one to keep your profile, settings and transfers. You can switch from the
0.1.1 universal APK to the matching standalone APK during the update.
All four files use `org.emulebb.android`, the same signing key and the same
version code for a given build. Each newer build has a higher code.

**Switching stores.** [F-Droid inclusion](https://github.com/emulebb/emulebb-rust/issues/226)
is planned. The proposed ARM64 build would use a different signing key.
Android requires you to uninstall the GitHub app before installing
the F-Droid app, and vice versa. Uninstalling deletes the profile, settings
and incomplete transfers in app storage. Save any files you need outside
app storage first.

### Android 9 and TV

Android selects the right code for your device from the universal APK.
Stable 0.1.1 includes `arm64-v8a`, `armeabi-v7a` and `x86_64`. To keep
your 0.1.0 profile, install the signed update over the existing app.
The [Android 14 emulator test](https://github.com/emulebb/emulebb-rust/actions/runs/51157752944/job/158323059680) verified that upgrade. See the table below for
individual TV models and the SHIELD standby test with an existing profile.

Earlier tests covered debug builds on Android 9–11 and a signed candidate on
x86_64 emulators. On Android 17 with 16 KiB pages, the candidate also passed
an upgrade from a compatible Nightly and a separate fresh-profile test of
the previous public APK.
[Android 9](https://github.com/emulebb/emulebb-build/actions/runs/47324249778/job/145011337442) ·
[Android 10](https://github.com/emulebb/emulebb-build/actions/runs/47324249778/job/145011337360) ·
[Android 11](https://github.com/emulebb/emulebb-build/actions/runs/47318529664/job/145004986714)

The earlier debug APK passed TV launcher resolution, D-pad Start and Stop,
authenticated REST and WebUI, and app-managed storage on the x86_64 Android TV
36 emulator. [Android TV smoke](https://github.com/emulebb/emulebb-build/actions/runs/47328985692)

| Device | Expected ABI | Current evidence |
| --- | --- | --- |
| SHIELD TV and Pro (2015 and 2017) on Android 9 or later | `arm64-v8a` | Runtime pending on each model |
| SHIELD TV Pro (2019) | `arm64-v8a` | [Retail debug smoke](#retail-smoke-on-2026-12-04) and [signed standby check](#signed-shield-standby) on Android TV 11 (API 30) |
| SHIELD TV tube (2019) | `armeabi-v7a` | Retail runtime and microSD pending |
| Fire TV Stick 4K Max (2nd gen, AFTKRT, Fire OS 8) | `armeabi-v7a` | [Retail debug smoke](#retail-smoke-on-2026-12-04) passed with app storage |
| Fire TV Stick HD (2024, AFTSS, Fire OS 7) | `armeabi-v7a` | Runtime pending on the retail device |
| Chromebook with the Android runtime | `x86_64` or `arm64-v8a` | Runtime and policy pending on Chromebook hardware |

The stock SHIELD Tablet, Tablet K1, and Portable are below the app's
Android 9 floor. The [Chromebook guide](#chromebook) covers the Android app and
Crostini setups. [NVIDIA ABI notes](https://nvidia.custhelp.com/app/answers/detail/a_id/4911) · [NVIDIA firmware](https://www.nvidia.com/en-us/shield/software-update/) · [Amazon device specifications](https://developer.amazon.com/docs/device-specs/identify-fire-tv-devices)

### Android Application

Verify the APK checksum from the same release, then open the APK and allow
installation from that download source when Android asks. Open eMuleBB and:

1. On a fresh setup with the two-mode APK, select **Grant all-files access**
   on Android 11 or later, including SHIELD, and confirm the grant in Android
   Settings. Return to eMuleBB. Select **Use app storage** before the first
   Start if you prefer it or if the grant is unavailable or stays off, as on
   the tested Fire TV 4K Max. Android 9–10 uses app storage directly. On
   Android API 37, select **Allow local network** when prompted.
2. Select **Allow notifications** for the running-service notification and its
   Stop action. Android 12/12L opens app notification settings; Android 13+
   requests the notification permission. Select **Allow continuous background
   operation** for the Doze exemption, then review **App battery settings**
   and allow unrestricted operation where offered. Start stays available if
   you decline the notification or battery exemption.
3. Review the displayed folders, press **Start**, and wait for **Running**.
   The initial storage choice is used when the daemon creates the profile.
   WebUI Settings and Sharing show and manage the live folders.
4. Select **Copy API key**, then **Open WebUI** and enter that key. On a TV,
   use **Show API key** and open the WebUI from another device on the LAN
   using the TV's LAN address and port 20017. The default listener is
   `0.0.0.0:20017`, and a browser on the same device can open
   `http://127.0.0.1:20017/`. The APK generates its own first-run key.
   Use the WebUI for client settings, search, sharing and transfers.
5. A new profile starts disconnected. In **Servers**, add a server or
   import `server.met`, then choose **Connect**. For Kad, import `nodes.dat`
   and choose **Kad → Start**. You can also enter a URL or
   [enable automatic list downloads](GUIDE-GETTING-STARTED.md#use-local-discovery-files).
   List providers see your IP address. An upgrade keeps your choices and lists.
6. **Use public STUN servers** is also off by default. You can
   enable it separately in WebUI **Settings** and restart the service.
   Review [what STUN providers see](GUIDE-NETWORKING.md#public-ipv4-discovery)
   and the checks VPN Guard requires.

#### Why the shared folders are under Download

- **`Download/eMuleBB/Incoming`** holds verified, completed downloads.
  It is under public Downloads so you can find those files from a file
  manager and open compatible media in a separate player with access to
  the folder. eMuleBB automatically shares files in Incoming.
- **`Download/eMuleBB/Shared`** is a separate folder for files you already
  have and deliberately want to share. Adding it as the default extra
  sharing folder limits that scan to eMuleBB's folder. The rest of public
  Downloads stays outside the default sharing roots.

The daemon profile and incomplete transfers stay in app-managed storage
in both modes. In app storage mode, completed downloads and the extra
sharing folder also stay inside the app's storage. Access from file managers
and players depends on the device. Uninstalling removes app-managed files.
Save anything you want to keep in shared storage before uninstalling.

If Android revokes all-files access during a shared-storage session, eMuleBB
stops. Restore the grant and open eMuleBB to start the same profile again.
Select a different storage mode during fresh setup. USB folders still need
device-specific read and write qualification.

The native shell follows Android's system light/dark setting. The browser
console separately offers **System**, **Light** and **Dark** appearance.

The intended default profile leaves the IP unset, interface empty and VPN Guard
disabled/off for automatic direct routing: the daemon selects a detected local
IPv4 address and lets the operating system route traffic with that source
address. Explicit IP, interface or VPN Guard choices remain strict bindings and
fail when unsupported. The automatic direct-route repair has passed this
API 31 device smoke; older Android kernel binding support and full Android
qualification remain unproved. See the
[evidence record](https://github.com/emulebb/emulebb-tooling/blob/7c486da38fac360687c0f85f5ec058d137036032/docs/products/emulebb-rust/active/items/RUST-FEAT-056.md#api-31-route-repair-smoke).

After Start, a dedicated foreground service and partial wake lock keep the
daemon running independently of the shell and browser. Android still applies
its background process and network policies. Use the app's **Stop daemon**,
the notification's Stop action, or WebUI shutdown to stop cleanly.

Completed-file name collisions preserve the existing file. For example,
`abc.mp3` becomes `abc_01.mp3`, up to `_99`, then `_001` through `_999` and
wider groups when necessary. Atomic rename is used where supported. On other
filesystems, the daemon exclusively creates a free candidate and copies into
it; that filename can appear in a file manager before copying finishes, but
eMuleBB does not share it until verification and durable completion succeed.
An interrupted copy may remain as an unshared partial; the original download
is retained and retry uses another free name.

**Updating Android.** Stop the daemon and install the newer APK with the
same signature over the existing app. Keep app data intact. The daemon
[backs up and upgrades supported profiles](GUIDE-RECOVERY.md#upgrade-to-012).
The app updates the path to its bundled WebUI for the new version. If startup
fails, preserve the profile and the error message. For a different signing
key, review [switching stores](#choose-an-android-apk) before uninstalling.

For the native shell, use `--profile` to reopen the same writable directory.

### Keep an Android phone or tablet running

For sustained use, keep the device on power and use **Allow continuous
background operation**. In **App battery settings**, select unrestricted
background operation if your Android version and device offer it. After
**Start**, lock the screen and check reachability from another device after
the normal idle period.

### Keep a SHIELD or other TV device running

- **NVIDIA SHIELD.** Under **Settings → Device Preferences**, open **Energy
  saver** or **Screen saver**, depending on the firmware, and set the device
  sleep timeout to **Never**. Under **Display & Sound → Power control**,
  disable the HDMI-CEC options that put the SHIELD to sleep when the TV turns
  off or changes input. Use **Allow continuous background operation**, then
  **Start** in eMuleBB. Turn off the TV with its own remote and check the
  WebUI after the old SHIELD sleep timeout. Press **Start** again after a
  SHIELD reboot.
  [SHIELD Pro user guide](https://www.nvidia.com/en-us/shield/support/shield-tv-pro/)
  · [NVIDIA power controls](https://nvidia.custhelp.com/app/answers/detail/a_id/4888)
- **Fire TV and other Android TV devices.** Power a streaming stick with its
  supplied adapter so it stays powered when the TV turns off. Check the
  model's idle sleep and HDMI-CEC settings. Use eMuleBB's background operation
  control where the firmware supports it. Check reachability with the TV off
  and manually start eMuleBB after a reboot. Fire TV standby and endurance
  qualification are pending.

### Keep a Chromebook running

For plugged-in use, check the Chromebook's idle and lid-close settings.
Choose the Android app or the Linux environment and keep separate profiles
for the two runtimes. In the Android app, use background permission controls
where offered and press **Start** after reboot. In Crostini, keep the Linux
environment running and use a persistent terminal session or supervisor if
the terminal window needs to close. Start Linux and relaunch the daemon
after reboot. Check LAN forwarding, sleep and background behavior on the
actual Chromebook before relying on them for sustained use.
[Chromebook sleep settings](https://support.google.com/chromebook/answer/3420029)

### Termux Native Shell

This advanced-shell path uses the native archive and its bundled launcher.
Install Termux using its
[official installation instructions](https://github.com/termux/termux-app#installation).
Match the archive to the CPU running Termux: `uname -m` normally reports
`aarch64` for `arm64-v8a`, or `x86_64` for `x86_64`. No Rust compiler, root,
proot or Linux distribution is required.

Replace `VERSION_FROM_RELEASE` with the exact selected release version, and
choose one ABI below. Run these commands inside Termux:

```sh
pkg install curl coreutils tar zstd
version='VERSION_FROM_RELEASE'
abi='arm64-v8a' # Use x86_64 for an x86_64 Termux environment.
mkdir -p "$HOME/emulebb-native"
cd "$HOME/emulebb-native"
asset="emulebb-rust-v${version}-android-${abi}.tar.zst"
base="https://github.com/emulebb/emulebb-rust/releases/download/rust-v${version}"
curl --fail --location --remote-name "$base/$asset"
curl --fail --location --remote-name "$base/SHA256SUMS"
sha256sum --check --ignore-missing SHA256SUMS
```

Continue only when the exact archive reports `OK`. Extract into a fresh
directory for a new installation; preserve an existing stopped profile before
replacing program files.

```sh
tar --zstd -xf "$asset"
cd emulebb-rust
termux-wake-lock
./run-developer.sh
```

The tar contains an `emulebb-rust` directory with the executable, launcher,
bootstrap TOML, `webui`, licenses and SBOM. Keep them together and use the
launcher: it sets the library path for any bundled runtime dependencies. Without
`--profile`, profile state goes beside the executable, independently of the
shell's working directory. An explicit `--profile` selects a writable profile;
relative paths resolve from the shell working directory. Keep executables,
profile, database and secrets under Termux's private `$HOME`, with the archive's
private directory and bootstrap permissions intact.

Open `http://127.0.0.1:20017/` in the phone browser. The bundled bootstrap uses
`0.0.0.0:20017` and the ready key
`change_me_123change_me_123change_me_123`; see
[control-plane settings](GUIDE-GETTING-STARTED.md#profile-and-control-plane-settings)
to choose your own key. The adjacent `webui` supplies the console.

Shared Android storage, including `~/storage/shared`, is mounted `noexec` and
does not preserve the private profile permissions. Do not extract the program
there. For optional completed-file or shared folders, run `termux-setup-storage`,
grant the requested Android storage access, and create dedicated directories:

```sh
termux-setup-storage
mkdir -p "$HOME/storage/shared/Download/eMuleBB/Incoming"
mkdir -p "$HOME/storage/shared/Download/eMuleBB/Shared"
realpath "$HOME/storage/shared/Download/eMuleBB/Incoming"
realpath "$HOME/storage/shared/Download/eMuleBB/Shared"
```

Paste the printed absolute paths into WebUI Settings and Sharing. The daemon
does not expand shell `$HOME` or `~` in WebUI fields. Granting storage access
does not move a profile or automatically configure these folders. Review the
contents before sharing; the incoming directory is shared automatically.

#### Keep Termux running

Keep the Termux session running and allow unrestricted battery use in Android's
Termux app settings where available. `termux-wake-lock` keeps the CPU awake
while held. Android still controls process survival and network availability.
After reboot, open Termux, take the wake lock again, and relaunch the daemon
with the same profile. Stop gracefully with **Ctrl+C**, wait for the daemon
to exit, and run `termux-wake-unlock`. Android 12+ can end Termux child
processes. See the official
[Termux process notice](https://github.com/termux/termux-app#termux-application)
and [execution/storage restrictions](https://github.com/termux/termux-packages/wiki/Termux-execution-environment).

Archive `*-compile-elf.json` evidence covers compilation, test linking and ELF
inspection. It does not claim target test execution, Termux UID/runtime
qualification or a 24-hour soak. Separate APK/ADB phone transfer and rendered
WebUI proofs do not qualify execution inside Termux.

## What Each Supporting File Does

| Asset family | Purpose |
| --- | --- |
| ZIP, DEB, AppImage, RPM, Pacman, DMG, GNU and musl tar/zstd | Runnable native packages |
| Alpine and OpenWrt APK | Package files for the named Linux distribution or firmware |
| Android APK | Signed Android 9+ app. Choose your CPU or the universal APK. |
| Android tar/zstd | Native shell archives for ARM64 and x86_64 |
| `SHA256SUMS` | Compare downloaded bytes before launch |
| `*.manifest.json` | Package version/source/CPU, payload hashes or OCI publication metadata |
| `*-candidate-manifest.json` | Whole candidate inventory and source/evidence binding |
| `*.sbom.spdx.json` | Component/license inventory |
| `*-package-smoke-*.json` | Exact-source native execution scope and results |
| `*-compile-elf.json` | Android compile/ELF evidence, not runtime proof |
| `*-security.json`, `*.vulnerabilities.txt`, `*-scanner.txt` | Image policy results and scanner identity |
| `*-security-SHA256SUMS`, `*.oci.digest` | Image evidence checksums and published digests |
| `RELEASE-<VERSION>-PACKAGE-INDEX.md` | Download links, sizes, SHA-256 hashes and a link to the candidate manifest |
| `RELEASE-<VERSION>-NOTES.md` | Profile compatibility and source details |
| `RELEASE-<VERSION>-CHANGELOG.md` | Changes since the comparison release |
| GitHub Source code ZIP/tar.gz | Source snapshots; not runnable client packages |

Nightly candidate manifests with `formatVersion: 5` use
`androidNativePackages` for the native shell archives and `androidApk` for
the signed app. The native entries record `runtimeExecution: "not-run"`.
The APK entry records its verified emulator scope. The separate APK package
manifest records packaging, with lifecycle results in the linked evidence.

GitHub provenance attestations bind subjects to workflow/source identity. They
are separate from ordinary release downloads. Native packages can be unsigned
while their build provenance is attested. A checksum alone verifies byte equality,
not the identity or trustworthiness of its publisher.

Download `SHA256SUMS` from the same release as your package. In PowerShell,
`Get-FileHash -Algorithm SHA256 -LiteralPath <downloaded-file>` prints the hash;
compare it to the exact filename's entry. On Linux, `sha256sum <downloaded-file>`
provides the corresponding comparison; on macOS use `shasum -a 256 <downloaded-file>`.
Do not launch a file whose hash differs. Advanced users can verify published
attestations with `gh attestation verify <downloaded-file> --repo emulebb/emulebb-rust`.

## December 2026 package tests { #dated-proof-not-a-blanket-support-claim }

The [historical package tests](../../../history/RUST-PACKAGE-TESTS-2026-12.md#dated-proof-not-a-blanket-support-claim)
record the builds, environments, and results of the December rehearsals.

### Storage-mode emulator tests { #storage-mode-emulator-qualification }

[Archived Android emulator results](../../../history/RUST-PACKAGE-TESTS-2026-12.md#storage-mode-emulator-qualification)

### Retail device tests { #retail-smoke-on-2026-12-04 }

[Archived phone, TV, and Raspberry Pi results](../../../history/RUST-PACKAGE-TESTS-2026-12.md#retail-smoke-on-2026-12-04)

### Signed SHIELD standby

[Archived SHIELD standby results](../../../history/RUST-PACKAGE-TESTS-2026-12.md#signed-shield-standby)
