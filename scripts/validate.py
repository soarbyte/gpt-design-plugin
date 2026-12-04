#!/usr/bin/env python3
"""Validate the plugin and its Codex marketplace without installing anything."""
import json
from pathlib import Path, PurePosixPath
import re

PLUGIN = "dev-1bf05286a2748191985c18c47a3b472b"
MARKETPLACE = "gpt-design"
ENDPOINT = "https://gpt-design.vastsalamander3.chatgpt.site/mcp"
VERSION = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(root):
    manifest = read_json(root / "plugin/plugin.json")
    compat = read_json(root / "plugin/.codex-plugin/plugin.json")
    require(manifest["name"] == compat["name"] == PLUGIN, "Plugin identity mismatch")
    require(manifest["version"] == compat["version"], "Manifest versions differ")
    require(re.fullmatch(VERSION, manifest["version"]), "Expected a stable SemVer")
    require(manifest.get("$schema") == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "Invalid schema")
    interface = manifest["extensions"]["com.openai"]["interface"]
    require(interface == compat["interface"], "Compatibility listing differs")
    for doc in (manifest, compat):
        require(not doc.get("apps") and not doc.get("extensions", {}).get("com.openai", {}).get("apps"), "Unexpected app binding")
    for key in ("logo", "composerIcon"):
        path = PurePosixPath(interface[key])
        require(not path.is_absolute() and ".." not in path.parts, "Icon escapes plugin")
        require((root / "plugin" / path).is_file(), "Referenced icon missing")
    require(len(interface["shortDescription"]) <= 30, "Subtitle exceeds 30 characters")
    market = read_json(root / ".agents/plugins/marketplace.json")
    require(market["name"] == MARKETPLACE, "Unexpected marketplace")
    require(len(market["plugins"]) == 1, "Expected one plugin")
    entry = market["plugins"][0]
    require(entry["name"] == PLUGIN and entry["source"] == {"source": "local", "path": "./plugin"}, "Invalid marketplace source")
    servers = read_json(root / "plugin/mcp.json")["mcpServers"]
    require(len(servers) == 1, "Unexpected MCP servers")
    server = servers["gpt-design"]
    require(server["type"] == "streamable-http" and server["url"] == ENDPOINT, "MCP endpoint changed")
    require(not server.get("headers"), "Credential headers must not ship")
    # Codex discovers OAuth from the protected MCP endpoint. An OpenAI auth
    # extension on this entry prevents the tested CLI from loading the server.
    require(set(server) == {"type", "url"}, "Unexpected MCP configuration")
    skill = (root / "plugin/skills/gpt-design/SKILL.md").read_text(encoding="utf-8")
    require(skill.startswith("---\nname: gpt-design\n") and "gpt-design-v3" in skill, "Design skill missing")
    for path in root.rglob("*"):
        require(not path.is_symlink(), f"Symlink not allowed: {path}")
        require(path.name not in {".app.json", ".env", ".DS_Store"}, f"Private file: {path}")
    return manifest["version"]



if __name__ == "__main__":
    print("Validated GPT Design " + validate(Path(__file__).resolve().parents[1]))
