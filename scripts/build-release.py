#!/usr/bin/env python3
"""Build deterministic, allowlisted release assets without directory submission."""
import argparse
import hashlib
from pathlib import Path
import zipfile
from validate import PLUGIN, validate, require

ROOT = Path(__file__).resolve().parents[1]


def build(output, tag=None):
    version = validate(ROOT)
    if tag:
        require(tag == f"v{version}", f"Tag {tag!r} must match manifest v{version}")
    paths = [p for p in (ROOT / "plugin").rglob("*") if p.is_file()]
    for path in paths:
        require(path.is_file() and not path.is_symlink(), f"Missing or unsafe file: {path}")
        relative = path.relative_to(ROOT)
        require(not any(p.startswith(".env") or p in {".git", "node_modules", ".app.json", ".DS_Store"} for p in relative.parts), f"Forbidden file: {relative}")
        require(relative.parts[1] in {"plugin.json", "mcp.json", ".codex-plugin", "skills", "assets"}, f"Unrelated plugin file: {relative}")
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"gpt-design-{version}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for path in sorted(paths):
            item = zipfile.ZipInfo(PLUGIN + "/" + path.relative_to(ROOT / "plugin").as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            item.compress_type = zipfile.ZIP_DEFLATED
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            bundle.writestr(item, path.read_bytes())
    with zipfile.ZipFile(archive) as bundle:
        require(bundle.testzip() is None, "ZIP integrity check failed")
        for path in paths:
            name = PLUGIN + "/" + path.relative_to(ROOT / "plugin").as_posix()
            require(bundle.read(name) == path.read_bytes(), f"ZIP content differs: {name}")
    checksums = f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n"
    (output / "SHA256SUMS.txt").write_text(checksums, encoding="utf-8")
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--tag", help="Require this exact vX.Y.Z tag to match both manifests")
    args = parser.parse_args()
    print(build(args.output, args.tag))
