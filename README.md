# GPT Design

[فارسی](README.fa.md)

Design and edit interfaces in Codex on a live canvas. Supports Persian and Arabic RTL, saved projects, and HTML/PNG export. No separate API key is required.

![GPT Design canvas inside Codex](docs/images/gpt-design-canvas.webp)

[Install](#1-install) · [Connect](#2-connect-your-account) · [Update](#3-update) · [Uninstall](#4-uninstall)

## Before you start

- Install the current [Codex CLI](https://developers.openai.com/codex/cli). Make sure `codex --version` runs in your terminal.
- Use Bash on macOS, Linux, or Windows Git Bash. Git and curl must also be available in that terminal.
- These commands install the **`installation` branch preview in Codex**. They do not install the plugin in ChatGPT web or mobile.

## 1. Install

Run this one command to download the installer and install GPT Design without signing in:

```bash
curl -fsSL https://raw.githubusercontent.com/soarbyte/gpt-design-plugin/installation/scripts/gpt-design.sh -o gpt-design.sh && bash gpt-design.sh install --ref installation --no-login
```

[Review the installer](scripts/gpt-design.sh) before running it if you prefer. Keep the downloaded `gpt-design.sh` file and run the commands below from the same directory.

## 2. Connect your account

```bash
bash gpt-design.sh connect
```

Codex opens the official ChatGPT sign-in if needed, then attempts to authorize the GPT Design service separately. You approve sign-in in your browser; the installer does not read your passwords or tokens.

> **Current limitation:** The tested Codex CLI stops at `Dynamic client registration not supported` before it can open GPT Design's authorization page. The plugin stays installed, but it is not connected. Retry the command above once the service has a compatible OAuth client.

Once OAuth works, omit `--no-login` from the install command to start both installation and connection with one command.

## 3. Update

```bash
bash gpt-design.sh update
```

This refreshes the Git branch or tag selected during installation and reinstalls the plugin. Open a new Codex chat afterward.

## 4. Uninstall

```bash
bash gpt-design.sh uninstall
```

This removes the local plugin and its marketplace. It does not sign you out of ChatGPT, revoke remote access, or delete saved projects. You can delete the downloaded installer file separately.

## Use GPT Design

After connecting, start a new Codex chat and enable **GPT Design**. For example:

> Design an iPhone home screen for a fruit shop in Persian.

Ask for revisions in the same chat and export the result from the canvas.

[Releases](https://github.com/soarbyte/gpt-design-plugin/releases) · [Report an issue](https://github.com/soarbyte/gpt-design-plugin/issues)
