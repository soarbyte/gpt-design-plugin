# GPT Design

[فارسی](README.fa.md)

Design and edit interfaces in Codex on a live canvas. Supports Persian and Arabic RTL, saved projects, and HTML/PNG export. No separate API key is required.

![GPT Design canvas inside Codex](docs/images/gpt-design-canvas.webp)

## Launch the setup menu

Use Bash with an up-to-date [Codex CLI](https://developers.openai.com/codex/cli), Git, and curl. The menu runs in a real terminal on macOS, Linux, or Windows Git Bash. This is the `installation` branch preview.

```bash
bash -c 'installer=$(curl -fsSL https://raw.githubusercontent.com/soarbyte/gpt-design-plugin/installation/scripts/gpt-design.sh) && test -n "$installer" && bash -c "$installer"'
```

[Review the script](scripts/gpt-design.sh) before running it. The launcher fetches the complete script before executing it and does not save an installer file.

| Menu option | What it does |
| --- | --- |
| **1. Install** | Adds the GitHub marketplace and installs the GPT Design package locally. |
| **2. Connect** | Shows how to connect the registered GPT Design Sites App from the desktop Plugins Directory. |
| **3. Update** | Refreshes the tracked Git ref and reinstalls the package. |
| **4. Uninstall** | Removes the local package and marketplace after confirmation. It does not remove projects or revoke App access. |

## Connect and use

Open Codex or ChatGPT desktop with an account that can access the GPT Design Sites App. In **Plugins**, select the GPT Design marketplace, open **GPT Design**, and choose **Connect** if shown. Then start a new chat and ask for a design.

The package references the existing Sites App; it does not create, publicly list, or grant access to that App. A successful terminal install only verifies the local package. If the App is unavailable in the desktop host, access must be resolved through the App's supported settings. The installer does not use a raw MCP login or handle account credentials.

> Design an iPhone home screen for a fruit shop in Persian.

[Releases](https://github.com/soarbyte/gpt-design-plugin/releases) · [Report an issue](https://github.com/soarbyte/gpt-design-plugin/issues)
