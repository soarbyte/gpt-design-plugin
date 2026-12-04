<p align="center">
  <img src="plugin/assets/gpt-design-icon.png" width="80" height="80" alt="GPT Design icon">
</p>
<h1 align="center">GPT Design</h1>
<p align="center"><strong>Turn a conversation into an editable interface.</strong></p>
<p align="center">Direction-first UI design · Live HTML canvas · Persian & Arabic RTL</p>
<p align="center">
  <a href="README.fa.md">راهنمای فارسی</a> ·
  <a href="https://github.com/soarbyte/gpt-design-plugin/releases">Releases</a> ·
  <a href="https://github.com/soarbyte/gpt-design-plugin/issues">Issues</a>
</p>

[![Validate plugin](https://github.com/soarbyte/gpt-design-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/soarbyte/gpt-design-plugin/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/soarbyte/gpt-design-plugin)](https://github.com/soarbyte/gpt-design-plugin/releases/latest)

GPT Design combines a design skill with a hosted MCP canvas. Describe a screen,
refine a selected element, and keep the result as editable HTML/CSS. Your host's
model performs the design work; **no separate OpenAI API key is required**.

![GPT Design running inside Codex, with a Persian fruit-store artboard and the conversation beside it](docs/images/gpt-design-canvas.webp)

*An actual GPT Design session in Codex: a Persian iPhone fruit-store mockup on the live canvas. Screenshot supplied by the maintainer.*

## Install in Codex

Use Codex's built-in GitHub marketplace support:

```sh
codex plugin marketplace add soarbyte/gpt-design-plugin
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

That's the complete installation. Use a current **Codex CLI** with plugin
support and **Git** on your PATH. No separate installer, Python, Node, or Docker
is required to use the plugin. The long internal package name preserves the
existing plugin identity; its display name is **GPT Design**.

Open a new Codex chat, select/enable GPT Design, and complete server sign-in
when prompted. An internet connection and a host with **MCP Apps** support are
needed for the interactive canvas.

This is an independent GitHub distribution. Installing it does not require an
OpenAI plugin-directory submission or publisher verification. User sign-in to
the hosted service still protects private projects; account eligibility and
regional availability continue to apply.

For a pinned release instead of the default branch:

```sh
codex plugin marketplace add soarbyte/gpt-design-plugin --ref v1.0.6
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

## What you can do

| Capability | What it provides |
| --- | --- |
| Design with intent | GPT Design V3 chooses a visual direction for each product and preserves its system across follow-up screens. |
| Work on a live canvas | Multiple artboards, pan/zoom, selection, and focused edits. |
| Refine precisely | Read and patch HTML; adjust text, typography, spacing, colors, and layout. |
| Design in RTL | Persian and Arabic layouts, with Vazirmatn available in the hosted canvas. |
| Review and export | Screenshot-based critique when capture is available; standalone HTML and canvas PNG export. |
| Keep project history | Saved projects and revisions through the authenticated service. |

## Start designing

Try a focused brief:

> Design an iPhone home screen for a fruit shop in Persian, at 393 × 852.

Then iterate:

> Keep the design system. Change only the primary button to a deep forest green.

> Add the product detail screen using the same typography and spacing.

> Export the home artboard as standalone HTML.

The skill asks the model to review real screenshots. Browser capture can require
an open canvas; if a screenshot is unavailable, the model should report that
limit rather than claim visual verification.

## Update, rollback, and uninstall

For an installation that follows the default branch:

```sh
codex plugin marketplace upgrade gpt-design
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

Start a new chat afterward. A marketplace pinned to a tag stays on that tag.
To switch versions, register the repository again with `--ref vX.Y.Z`, then run
`codex plugin add` again. Package rollback does not roll back hosted server
deployments or project data.

To uninstall:

```sh
codex plugin remove dev-1bf05286a2748191985c18c47a3b472b@gpt-design
codex plugin marketplace remove gpt-design
```

Uninstalling the local plugin does not delete projects stored by the hosted service.

## ChatGPT and other hosts

The commands above target **Codex**. They do not install plugins into ChatGPT
web or mobile. A compatible host may import the portable package in `plugin/`
or connect to its remote MCP server through that host's supported flow:

```text
https://gpt-design.vastsalamander3.chatgpt.site/mcp
```

The server uses OAuth. Do not remove authentication or add hard-coded bearer
tokens. A generic MCP client is not guaranteed to render the interactive canvas.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| `codex` not found / `plugin` unknown | Install or update Codex and put its CLI on `PATH`. |
| GitHub clone fails | Confirm Git is installed and GitHub is reachable. The public repository requires no GitHub token to download. |
| Plugin not visible after an update | Run `codex plugin add` again and start a new chat. |
| Cannot sign in | Complete the hosted OAuth flow and check account/region eligibility. Reinstalling does not change those requirements. |
| Tools work but no canvas appears | Check whether your host/version supports MCP Apps. |
| Screenshot is pending | Keep the current canvas open and retry capture without creating another project. |

## Source and releases

```text
.agents/plugins/marketplace.json  Codex marketplace descriptor
plugin/                          Portable manifests, MCP connection, design skill, icons
scripts/validate.py              Package and marketplace checks
scripts/build-release.py         Deterministic ZIP and SHA-256 checksum
scripts/release.sh               Optional local checks and tag push
.github/workflows/               Validation and automatic GitHub releases
docs/images/                    README screenshot
```

A version change on `main` triggers validation and a GitHub Release. Release
assets contain a portable plugin ZIP and `SHA256SUMS.txt`; **Codex installs
from GitHub directly**. The ZIP is an alternative package for compatible hosts,
not an installer. Its root directory matches the manifest's internal name.

The hosted backend is operated separately. This package contains no server
deployment, project database, publisher credentials, or bundled model runtime.

Contributors can validate and build using Python 3.9+ without extra dependencies:

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py
```

See the [release guide](docs/RELEASING.md) and [changelog](CHANGELOG.md). Automated
tests cover package integrity; live authentication and canvas behavior need a
separate authenticated host check.

## Scope, privacy, and licensing

GPT Design creates interface prototypes. It does not process payments, deploy
production websites, or implement arbitrary backend behavior. The canvas
restricts untrusted JavaScript, external images, and remote font loading.

Review the hosted service's [privacy policy](https://gpt-design.vastsalamander3.chatgpt.site/privacy)
and [terms](https://gpt-design.vastsalamander3.chatgpt.site/terms). Report packaging
problems through [GitHub Issues](https://github.com/soarbyte/gpt-design-plugin/issues);
never include tokens or private project data.

No open-source license has been declared; see [NOTICE](NOTICE).
GPT Design is an independent product by Reza Masoudi / Soarbyte and is not made
by or endorsed by OpenAI.
