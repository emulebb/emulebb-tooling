---
description: Run eMuleBB Rust on a PC, NAS, Android device or server. Keep downloads moving, share large libraries and manage the daemon from a browser.
---

<div class="docs-hero" markdown="1">
<div class="docs-intro" markdown="1">
<p class="docs-eyebrow">eMuleBB Rust &nbsp; / &nbsp; eD2K &nbsp; / &nbsp; Kad</p>

# The universal eMule daemon

Keep downloads moving while you're away. Run one lightweight Rust
daemon on your PC, NAS, Android device or server. Use the WebUI from
your desktop or phone, or connect your tools to the authenticated REST API.

[Download Stable](https://emulebb.org/downloads/){ .md-button .md-button--primary }
[First launch](products/emulebb-rust/reference/GUIDE-GETTING-STARTED.md){ .md-button }

[Docker setup](https://github.com/emulebb/emulebb-rust/blob/main/packaging/docker/SETUP.md)
· [API guide](products/emulebb-rust/api/GUIDE-API-CONSUMERS.md)

</div>
<figure class="docs-devices" markdown="1">

[![Search results in the desktop WebUI](assets/emulebb-rust/webui-desktop-search.png)](assets/emulebb-rust/webui-desktop-search.png)
[![Downloads in the phone WebUI](assets/emulebb-rust/webui-phone-downloads.png)](assets/emulebb-rust/webui-phone-downloads.png)

<figcaption>One daemon, two browser views. Example data.</figcaption>
</figure>
</div>

## Built to run unattended

A 0.1.1 development build on Linux x64 completed a verified transfer during hashing
and restored its catalog after restart under these test conditions.

<div class="docs-measures" markdown="1">
<dl>
<dt>100,000</dt><dd>shared files</dd>
</dl>
<dl>
<dt>100,000</dt><dd>retained jobs</dd>
</dl>
<dl>
<dt>1 GiB</dt><dd>one CPU, no swap</dd>
</dl>
</div>

The retained jobs included 99,000 completed, 900 stopped and 100 queued.
The test measured a separate active transfer. See the
[full results, smaller systems and workload definitions](products/emulebb-rust/reference/GUIDE-SCALABILITY.md)
before choosing hardware.

Use the [product overview](products/emulebb-rust/README.md) to explore
recovery, storage and scheduling. For regular use, choose a numbered
Stable release. Dated [Nightly builds](https://github.com/emulebb/emulebb-rust/releases)
are available for testing.

## Use the daemon

<div class="docs-card-grid" markdown="1">
<article markdown="1">
<span>01 &nbsp; Install</span>

### Choose a package

Find the right OS and CPU. Check package contents, startup requirements
and where your profile will live.

[Downloads and platforms](products/emulebb-rust/reference/GUIDE-DOWNLOADS-PLATFORMS.md)

</article>
<article markdown="1">
<span>02 &nbsp; Connect</span>

### Protect access

Keep the management port private. Check peer reachability, VPN binding,
port forwarding and Kad recovery.

[Networking and security](products/emulebb-rust/reference/GUIDE-NETWORKING.md)

</article>
<article markdown="1">
<span>03 &nbsp; Operate</span>

### Manage transfers

Add eD2K links, search for files, see why a download is waiting and
recover a verified file after a storage problem.

[WebUI walkthrough](products/emulebb-rust/reference/GUIDE-GETTING-STARTED.md)

</article>
</div>

## Engineering and archive

[Quick Help](HELP.md) ·
[Architecture](products/emulebb-rust/design/architecture.md) ·
[Contribute](products/emulebb-rust/reference/GUIDE-CONTRIBUTING.md) ·
[Roadmap](https://github.com/orgs/emulebb/projects/3)

[Workspace Policy](WORKSPACE-POLICY.md) ·
[Agent Checklist](reference/AGENT-CHECKLIST.md) ·
[Project inventory](reference/ED2K-PROJECT-INVENTORY.md) ·
[Archive](history/INDEX.md)
