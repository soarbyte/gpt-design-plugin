#!/usr/bin/env python3
"""Install a verified GitHub release using Codex's supported plugin commands."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from urllib.error import URLError
from urllib.request import Request, urlopen
import zipfile

REPO = "soarbyte/gpt-design-plugin"
PLUGIN = "dev-1bf05286a2748191985c18c47a3b472b"
MARKETPLACE = "gpt-design"
ENDPOINT = "https://gpt-design.vastsalamander3.chatgpt.site/mcp"
VERSION = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"
MAX_BYTES = 20 * 1024 * 1024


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
    require(server["extensions"]["com.openai"]["auth"]["type"] == "oauth", "OAuth must be preserved")
    skill = (root / "plugin/skills/gpt-design/SKILL.md").read_text(encoding="utf-8")
    require(skill.startswith("---\nname: gpt-design\n") and "gpt-design-v3" in skill, "Design skill missing")
    for path in root.rglob("*"):
        require(not path.is_symlink(), f"Symlink not allowed: {path}")
        require(path.name not in {".app.json", ".env", ".DS_Store"}, f"Private file: {path}")
    return manifest["version"]


def download(url, destination):
    accept = "application/vnd.github+json" if url.startswith("https://api.github.com/") else "application/octet-stream"
    request = Request(url, headers={"User-Agent": "gpt-design-installer", "Accept": accept})
    with urlopen(request, timeout=30) as response:
        data = response.read(MAX_BYTES + 1)
    require(len(data) <= MAX_BYTES, "Download exceeds 20 MiB")
    destination.write_bytes(data)


def verify(archive, checksums):
    matches = []
    for line in checksums.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([a-fA-F0-9]{64})\s+\*?([^/\\]+)", line)
        if match and match[2] == archive.name:
            matches.append(match[1].lower())
    require(len(matches) == 1, f"Expected one checksum for {archive.name}")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    require(digest == matches[0], "SHA-256 mismatch; installation stopped")
    return digest


def unpack(archive, destination):
    with zipfile.ZipFile(archive) as bundle:
        entries = bundle.infolist()
        require(len(entries) <= 500, "Too many archive entries")
        require(sum(x.file_size for x in entries) <= MAX_BYTES, "Expanded archive exceeds 20 MiB")
        seen = set()
        for item in entries:
            name = PurePosixPath(item.filename)
            require(name.parts and name.parts[0] == "gpt-design-plugin", "Unexpected archive root")
            require(not name.is_absolute() and ".." not in name.parts and "\\" not in item.filename and ":" not in item.filename, "Unsafe archive path")
            require(not stat.S_ISLNK(item.external_attr >> 16), "Archive contains a symlink")
            require(item.filename.casefold() not in seen, "Duplicate archive path")
            seen.add(item.filename.casefold())
        # Write checked relative paths ourselves; never invoke an external unzip tool.
        for item in entries:
            target = destination.joinpath(*PurePosixPath(item.filename).parts)
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(bundle.read(item))
    return destination / "gpt-design-plugin"


def register(root, codex="codex"):
    subprocess.run([codex, "plugin", "marketplace", "add", str(root)], check=True)
    subprocess.run([codex, "plugin", "add", f"{PLUGIN}@{MARKETPLACE}"], check=True)


def main(argv=None):
    require(sys.version_info >= (3, 9), "Python 3.9+ is required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="latest", help="Stable release, e.g. 1.0.5 (default: latest)")
    parser.add_argument("--archive", type=Path, help="Use a downloaded release ZIP")
    parser.add_argument("--checksums", type=Path, help="SHA256SUMS.txt for that ZIP")
    default = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share")) / "gpt-design-plugin"
    parser.add_argument("--prefix", type=Path, default=default, help="Installation directory")
    parser.add_argument("--no-register", action="store_true", help="Only extract and verify; do not change Codex")
    args = parser.parse_args(argv)
    require(bool(args.archive) == bool(args.checksums), "Use --archive and --checksums together")
    version = args.version.removeprefix("v")
    require(version == "latest" or re.fullmatch(VERSION, version), "Invalid release version")
    codex = shutil.which("codex")
    require(args.no_register or codex, "Codex CLI not found. Install/update Codex first and put codex on PATH.")
    if not args.no_register:
        subprocess.run([codex, "plugin", "add", "--help"], check=True, stdout=subprocess.DEVNULL)
    with tempfile.TemporaryDirectory(prefix="gpt-design-download-") as temp:
        work = Path(temp)
        archive, sums = args.archive, args.checksums
        if not archive:
            if version == "latest":
                metadata = work / "release.json"
                download(f"https://api.github.com/repos/{REPO}/releases/latest", metadata)
                version = read_json(metadata)["tag_name"].removeprefix("v")
                require(re.fullmatch(VERSION, version), "Latest release is not a stable version")
            base = f"https://github.com/{REPO}/releases/download/v{version}"
            archive = work / f"gpt-design-plugin-{version}.zip"
            sums = work / "SHA256SUMS.txt"
            download(f"{base}/{archive.name}", archive)
            download(f"{base}/{sums.name}", sums)
        digest = verify(archive, sums)
        root = unpack(archive, work / "extracted")
        actual = validate(root)
        require(version == "latest" or version == actual, "Requested version differs from package")
        prefix = args.prefix.expanduser().resolve()
        prefix.mkdir(parents=True, exist_ok=True)
        # Fresh directories preserve previous installations for a manual rollback.
        installed = Path(tempfile.mkdtemp(prefix=f"{actual}-{digest[:8]}-", dir=prefix))
        shutil.copytree(root, installed, dirs_exist_ok=True)
    print(f"Verified GPT Design {actual}: {installed}", flush=True)
    if not args.no_register:
        register(installed, codex)
        print("Installed. Start a new Codex chat, enable GPT Design, and complete server sign-in when requested.")
    else:
        print("Package extracted. Codex configuration was not changed.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, URLError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        sys.exit(1)
