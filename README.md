# GPT Design

[فارسی](README.fa.md)

Design and edit interfaces in Codex on a live canvas. Supports Persian and Arabic RTL, saved projects, and HTML/PNG export. No separate API key required.

![GPT Design canvas inside Codex](docs/images/gpt-design-canvas.webp)

## Install

Requires an up-to-date Codex CLI and Git.

```sh
codex plugin marketplace add soarbyte/gpt-design-plugin
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

## Use

Start a new Codex chat, enable **GPT Design**, and sign in to the service when prompted. Then describe what you want to design:

> Design an iPhone home screen for a fruit shop in Persian.

You can ask for changes in the same chat and export the result from the canvas.

## Update

```sh
codex plugin marketplace upgrade gpt-design
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

Start a new chat after updating.

[Releases](https://github.com/soarbyte/gpt-design-plugin/releases) · [Report an issue](https://github.com/soarbyte/gpt-design-plugin/issues)
