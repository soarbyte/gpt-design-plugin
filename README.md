# GPT Design

[فارسی](README.fa.md)

Design and edit interfaces in Codex on a live canvas. Supports Persian and Arabic RTL, saved projects, and HTML/PNG export. No separate API key required.

![GPT Design canvas inside Codex](docs/images/gpt-design-canvas.webp)

## Install in Codex (installation branch preview)

Requires Bash (macOS, Linux, or Windows Git Bash with a working Codex CLI),
Git, curl, and an up-to-date [Codex CLI](https://developers.openai.com/codex/cli).
Run this in a terminal:

```sh
curl -fsSL https://raw.githubusercontent.com/soarbyte/gpt-design-plugin/installation/scripts/gpt-design.sh -o gpt-design.sh && bash gpt-design.sh install --ref installation
```

You can [review the script](scripts/gpt-design.sh) before running it. It adds
the marketplace and plugin, starts official ChatGPT sign-in if needed, and
then asks Codex to authorize the GPT Design service in a browser. These are
two distinct authorizations. The script does not read tokens or passwords.

The current service does not offer a client registration method the tested
standalone Codex CLI accepts. If Codex reports a registration error, the
plugin remains installed but is not connected. Use `install --no-login` for
a local install without browser prompts. Once a compatible OAuth client is
available, retry with `bash gpt-design.sh connect`.

A local Codex installation is not an installation in ChatGPT web or mobile.
Distribution there requires a supported ChatGPT plugin installation or
public listing through OpenAI.

## Use

Start a new Codex chat, enable **GPT Design**, and sign in to the service when prompted. Then describe what you want to design:

> Design an iPhone home screen for a fruit shop in Persian.

You can ask for changes in the same chat and export the result from the canvas.

## Update or uninstall

```sh
bash gpt-design.sh update
bash gpt-design.sh uninstall
```

Update follows the Git ref selected during install. Start a new Codex chat
after updating. Uninstall removes GPT Design and its local marketplace
from this Codex installation; it does not sign you out, revoke remote access,
or delete projects.

[Releases](https://github.com/soarbyte/gpt-design-plugin/releases) · [Report an issue](https://github.com/soarbyte/gpt-design-plugin/issues)
