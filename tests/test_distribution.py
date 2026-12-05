"""Check the native Codex package, release integrity, and version safety."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate import APP_ID, PLUGIN, validate

spec = importlib.util.spec_from_file_location("builder", ROOT / "scripts/build-release.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.version = validate(ROOT)

    def source_copy(self):
        root = self.work / "source"
        shutil.copytree(ROOT / "plugin", root / "plugin")
        shutil.copytree(ROOT / ".agents", root / ".agents")
        return root

    def test_build_reproducible_and_matches_source(self):
        archive = builder.build(self.work / "release", f"v{self.version}")
        initial = archive.read_bytes()
        builder.build(archive.parent)
        self.assertEqual(initial, archive.read_bytes())
        sums = (archive.parent / "SHA256SUMS.txt").read_text()
        self.assertEqual(sums, f"{hashlib.sha256(initial).hexdigest()}  {archive.name}\n")
        with zipfile.ZipFile(archive) as bundle:
            self.assertIsNone(bundle.testzip())
            names = bundle.namelist()
            self.assertIn(f"{PLUGIN}/plugin.json", names)
            self.assertIn(f"{PLUGIN}/.app.json", names)
            self.assertIn(f"{PLUGIN}/.codex-plugin/plugin.json", names)
            self.assertTrue(all(".git/" not in p and ".env" not in p and "install" not in p for p in names))
            source = {f"{PLUGIN}/{p.relative_to(ROOT / 'plugin').as_posix()}": p.read_bytes() for p in (ROOT / "plugin").rglob("*") if p.is_file()}
            self.assertEqual({name: bundle.read(name) for name in names}, source)

    def test_tag_must_match_manifest(self):
        with self.assertRaisesRegex(ValueError, "must match"):
            builder.build(self.work / "bad", "v999.0.0")

    def test_app_binding_cannot_change_silently(self):
        root = self.source_copy()
        path = root / "plugin/.app.json"
        path.write_text(path.read_text().replace(APP_ID, "plugin_asdk_app_other"))
        with self.assertRaisesRegex(ValueError, "registered GPT Design"):
            validate(root)

    def test_raw_mcp_cannot_shadow_the_managed_app(self):
        root = self.source_copy()
        (root / "plugin/mcp.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "duplicate raw MCP"):
            validate(root)

    def test_versions_must_match(self):
        root = self.source_copy()
        path = root / "plugin/.codex-plugin/plugin.json"
        data = json.loads(path.read_text())
        data["version"] = "999.0.0"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "versions differ"):
            validate(root)

    def test_marketplace_must_reference_actual_plugin(self):
        root = self.source_copy()
        path = root / ".agents/plugins/marketplace.json"
        data = json.loads(path.read_text())
        data["plugins"][0]["source"]["path"] = "../other"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "marketplace source"):
            validate(root)

    def test_app_mapping_must_not_contain_credentials(self):
        root = self.source_copy()
        path = root / "plugin/.app.json"
        data = json.loads(path.read_text())
        data["apps"]["gpt-design"]["token"] = "example"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "registered GPT Design"):
            validate(root)

    def test_unrelated_files_not_packaged(self):
        root = self.source_copy()
        (root / "plugin/private-notes.txt").write_text("must not ship")
        with patch.object(builder, "ROOT", root):
            with self.assertRaisesRegex(ValueError, "Unrelated"):
                builder.build(self.work / "bad")


if __name__ == "__main__":
    unittest.main()
