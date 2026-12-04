<p align="center">
  <img src="plugin/assets/gpt-design-icon.png" width="80" height="80" alt="GPT Design icon">
</p>

<h1 align="center">GPT Design</h1>
<p align="center"><strong>Turn a conversation into an editable interface.</strong></p>
<p align="center">Direction-first UI design · Live HTML canvas · Persian & Arabic RTL</p>
<p align="center">
  <a href="https://github.com/soarbyte/gpt-design-plugin/releases">Releases</a> ·
  <a href="README.fa.md">راهنمای فارسی</a> ·
  <a href="https://gpt-design.vastsalamander3.chatgpt.site/about">About</a> ·
  <a href="https://github.com/soarbyte/gpt-design-plugin/issues">Issues</a>
</p>

[![Validate plugin](https://github.com/soarbyte/gpt-design-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/soarbyte/gpt-design-plugin/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/soarbyte/gpt-design-plugin)](https://github.com/soarbyte/gpt-design-plugin/releases/latest)

GPT Design combines a design skill with a hosted MCP canvas. Describe a screen,
refine a selected element, and keep the result as editable HTML/CSS. Your host's
model performs the design work; **no separate OpenAI API key is required**.

This repository is the independent GitHub distribution of the plugin. Install
it directly in **Codex**, without an OpenAI plugin-directory submission or
publisher identity verification. User sign-in to the hosted service remains
required to protect private projects. Host/account eligibility and regional
availability still apply.

## What you can do

| Capability | What it provides |
| --- | --- |
| Design with intent | GPT Design V3 chooses a visual direction for each product and preserves its system across follow-up screens. |
| Work on a live canvas | Multiple artboards, pan/zoom, selection, and focused edits. |
| Refine precisely | Read and patch HTML; adjust text, typography, spacing, colors, and layout. |
| Design in RTL | Persian and Arabic layouts, with Vazirmatn available in the hosted canvas. |
| Review and export | Screenshot-based critique when capture is available; standalone HTML and canvas PNG export. |
| Keep project history | Saved projects and revisions through the authenticated service. |

## Install in Codex

**Requirements:** a current Codex installation with `codex plugin add` available,
Python **3.9+**, and internet access to GitHub and the hosted MCP server. The shell
bootstrap also needs `curl`. You do not need Node, Docker, or a model API key for
this plugin package.

### macOS / Linux

```sh
curl -fsSL https://github.com/soarbyte/gpt-design-plugin/releases/latest/download/install.sh -o install-gpt-design.sh
sh install-gpt-design.sh
```

To install a specific version:

```sh
sh install-gpt-design.sh --version 1.0.5
```

### Windows / PowerShell

```powershell
Invoke-WebRequest https://github.com/soarbyte/gpt-design-plugin/releases/latest/download/install.py -OutFile install-gpt-design.py
py -3 install-gpt-design.py
```

If Python is installed as `python`, replace `py -3` with `python`. A native
[`install.ps1`](install.ps1) wrapper is also included for environments that permit
PowerShell scripts; it accepts `-Version`, `-Prefix`, and `-NoRegister`.

### What the installer changes

1. Downloads the latest stable release, or the requested `X.Y.Z` version.
2. Checks the ZIP's SHA-256 against that release's `SHA256SUMS.txt`.
3. Rejects unsafe paths, symlinks, duplicate entries, and oversized archives.
4. Verifies both manifests, plugin identity, skill, marketplace, and MCP endpoint.
5. Saves a versioned copy and registers it using `codex plugin marketplace add`
   followed by `codex plugin add`.

Default package directory: `~/.local/share/gpt-design-plugin` on macOS/Linux,
or `%LOCALAPPDATA%\gpt-design-plugin` on Windows. Use `--prefix PATH` to change it.
Previous package copies are retained for rollback. No `sudo` is needed.

These commands download executable installer code from this repository over
HTTPS. Review it before running if needed. Release checksums detect damaged
downloads; they are not an independent publisher signature.

### Install with Git and Codex directly

```sh
codex plugin marketplace add soarbyte/gpt-design-plugin --ref v1.0.5
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

The long internal package name preserves the existing plugin identity. Its
display name in the host is **GPT Design**.

### Download once, install locally

Download `install.py`, `gpt-design-plugin-1.0.5.zip`, and `SHA256SUMS.txt` from
the same release, then run:

```sh
python3 install.py --archive gpt-design-plugin-1.0.5.zip --checksums SHA256SUMS.txt
```

On Windows, use `py -3` instead of `python3`. The downloaded files can be moved
to another machine; the hosted design service still needs an internet connection.
Use `--no-register` to verify and extract without changing Codex configuration.

To independently check a downloaded installer before running it:

```sh
# macOS
shasum -a 256 install.py
# Linux
sha256sum install.py
```

Compare the result with the `install.py` entry in that release's checksum file.
PowerShell provides `Get-FileHash install.py -Algorithm SHA256`.

## Start designing

Open a new Codex chat, select/enable **GPT Design**, and complete the service's
sign-in flow when prompted. A host that supports MCP Apps is needed for the
interactive canvas. UI support varies between host versions.

Try a focused brief:

> Design an iPhone home screen for a fruit shop in Persian, at 393 × 852.

Then iterate:

> Keep the design system. Change only the primary button to a deep forest green.

> Add the product detail screen using the same typography and spacing.

> Export the home artboard as standalone HTML.

The skill asks the model to review real screenshots. Browser capture can require
an open canvas; if a screenshot is unavailable, the model should report that
limit rather than claim visual verification.

## ChatGPT and other hosts

The easy installer targets the **Codex CLI/plugin system**. It does not install
plugins into ChatGPT web or mobile. A compatible host may import the portable
package in `plugin/` or connect to its remote MCP server through that host's
supported flow:

```text
https://gpt-design.vastsalamander3.chatgpt.site/mcp
```

The server uses OAuth. Do not remove authentication, add hard-coded bearer
tokens, or treat a local install as access to another user's projects. A generic
MCP client is not guaranteed to render the interactive canvas.

## Update, rollback, and uninstall

**Update:** rerun the easy installer. It downloads the current stable release
and installs a fresh verified copy. Start a new chat afterward.

**Rollback:** run the installer with `--version X.Y.Z` for an earlier GitHub
release. This changes the plugin package; it does not roll back hosted server
deployments or project data.

**Uninstall:**

```sh
codex plugin remove dev-1bf05286a2748191985c18c47a3b472b@gpt-design
codex plugin marketplace remove gpt-design
```

You can then delete the package directory printed by the installer. Removing
local files does not delete projects stored by the hosted service.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| `codex` not found / `plugin add` unknown | Install or update Codex and put its CLI on `PATH`. |
| Release download returns 404 | Confirm the repository is public and the release has finished publishing; GitHub's automatic source ZIP is not the installable release asset. |
| SHA-256 mismatch | Download the ZIP and checksum file again from the same release. The installer intentionally stops. |
| Cannot sign in | Complete the hosted OAuth flow and check account/region eligibility. Reinstalling the package does not change those requirements. |
| Tools work but no canvas appears | Check whether your host/version supports MCP Apps. |
| Screenshot is pending | Keep the current canvas open and retry capture without creating another project. |

## Source and releases

```text
.agents/plugins/marketplace.json  Codex marketplace descriptor
plugin/                          Portable plugin, compatibility manifest, skill, icons
scripts/install.py               Verified cross-platform installation
scripts/build-release.py         Deterministic release packaging
scripts/release.sh               Local checks and tag push
.github/workflows/               Validation and release automation
```

The hosted backend is operated separately. This package contains no server
deployment, project database, publisher credentials, or bundled model runtime.

Contributors can validate and build without installing dependencies:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py
```

See [the release guide](docs/RELEASING.md) and [changelog](CHANGELOG.md). Automated
tests cover packaging and installation logic; live authentication and canvas
behavior need a separate authenticated host check.

## Scope, privacy, and licensing

GPT Design creates interface prototypes. It does not process payments, deploy
production websites, or implement arbitrary backend behavior. The canvas
restricts untrusted JavaScript, external images, and remote font loading.

Project content is handled by the hosted service. Review its
[privacy policy](https://gpt-design.vastsalamander3.chatgpt.site/privacy) and
[terms](https://gpt-design.vastsalamander3.chatgpt.site/terms). Report packaging
problems through [GitHub Issues](https://github.com/soarbyte/gpt-design-plugin/issues);
never include tokens or private project data.

No open-source license has been declared; see [NOTICE](NOTICE).
GPT Design is an independent product by Reza Masoudi / Soarbyte and is not made
by or endorsed by OpenAI.
