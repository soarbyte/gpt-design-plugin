"""Exercise release bytes, installer trust boundaries, and real extraction."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install

spec = importlib.util.spec_from_file_location("builder", ROOT / "scripts/build-release.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.version = install.validate(ROOT)

    def release(self):
        archive = builder.build(self.work / "release", f"v{self.version}")
        return archive, archive.parent / "SHA256SUMS.txt"

    def test_build_reproducible_and_allowlisted(self):
        archive, sums = self.release()
        initial = archive.read_bytes()
        builder.build(archive.parent)
        self.assertEqual(initial, archive.read_bytes())
        self.assertEqual(install.verify(archive, sums), hashlib.sha256(initial).hexdigest())
        with zipfile.ZipFile(archive) as bundle:
            names = bundle.namelist()
            self.assertIn("gpt-design-plugin/.agents/plugins/marketplace.json", names)
            self.assertIn("gpt-design-plugin/plugin/.codex-plugin/plugin.json", names)
            self.assertTrue(all(".git/" not in p and ".env" not in p and "/tests/" not in p for p in names))

    def test_tag_must_match_manifest(self):
        with self.assertRaisesRegex(ValueError, "must match"):
            builder.build(self.work / "bad", "v999.0.0")

    def test_tampered_zip_fails_before_extraction(self):
        archive, sums = self.release()
        archive.write_bytes(archive.read_bytes() + b"tampered")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            install.verify(archive, sums)

    def test_missing_and_duplicate_checksums_fail(self):
        archive, sums = self.release()
        sums.write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Expected one checksum"):
            install.verify(archive, sums)
        record = f"{'0' * 64}  {archive.name}\n"
        sums.write_text(record * 2, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Expected one checksum"):
            install.verify(archive, sums)

    def test_archive_rejects_escape_paths(self):
        for name in ("../escape", "/tmp/escape", "gpt-design-plugin/../../escape", "gpt-design-plugin/..\\escape", "gpt-design-plugin/C:escape", "wrong/plugin.json"):
            with self.subTest(name=name):
                archive = self.work / "unsafe.zip"
                with zipfile.ZipFile(archive, "w") as bundle:
                    bundle.writestr(name, "unsafe")
                with self.assertRaises(ValueError):
                    install.unpack(archive, self.work / "extracted")
        self.assertFalse((self.work / "escape").exists())

    def test_archive_rejects_symlink_and_case_collision(self):
        archive = self.work / "unsafe.zip"
        item = zipfile.ZipInfo("gpt-design-plugin/link")
        item.create_system = 3
        item.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr(item, "../../escape")
        with self.assertRaisesRegex(ValueError, "symlink"):
            install.unpack(archive, self.work / "out")
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("gpt-design-plugin/README.md", "first")
            bundle.writestr("gpt-design-plugin/readme.md", "second")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            install.unpack(archive, self.work / "out")

    def test_expanded_archive_limit(self):
        archive = self.work / "large.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            bundle.writestr("gpt-design-plugin/large", b"x" * (install.MAX_BYTES + 1))
        with self.assertRaisesRegex(ValueError, "exceeds"):
            install.unpack(archive, self.work / "out")

    def test_full_local_install_and_no_register(self):
        archive, sums = self.release()
        prefix = self.work / "package copies"
        with patch.object(install, "register") as register, contextlib.redirect_stdout(io.StringIO()):
            install.main(["--archive", str(archive), "--checksums", str(sums), "--prefix", str(prefix), "--no-register"])
            register.assert_not_called()
        installed = list(prefix.iterdir())
        self.assertEqual(len(installed), 1)
        self.assertEqual(install.validate(installed[0]), self.version)

    def test_install_registers_exact_verified_directory(self):
        archive, sums = self.release()
        prefix = self.work / "installed"
        with patch.object(install.shutil, "which", return_value="/fake/codex"), patch.object(install.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()):
            install.main(["--archive", str(archive), "--checksums", str(sums), "--prefix", str(prefix)])
        installed = next(prefix.iterdir()).resolve()
        self.assertEqual(run.call_args_list[-2].args[0], ["/fake/codex", "plugin", "marketplace", "add", str(installed)])
        self.assertEqual(run.call_args_list[-1].args[0], ["/fake/codex", "plugin", "add", f"{install.PLUGIN}@gpt-design"])

    def test_registration_failure_propagates(self):
        with patch.object(install.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "codex")):
            with self.assertRaises(subprocess.CalledProcessError):
                install.register(self.work)

    def test_manifest_endpoint_and_version_mismatches(self):
        archive, _ = self.release()
        root = install.unpack(archive, self.work / "copy")
        path = root / "plugin/mcp.json"
        original = path.read_text(encoding="utf-8")
        path.write_text(original.replace(install.ENDPOINT, "https://invalid.example/mcp"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "endpoint"):
            install.validate(root)
        path.write_text(original, encoding="utf-8")
        path = root / "plugin/.codex-plugin/plugin.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["version"] = "999.0.0"
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "versions differ"):
            install.validate(root)

    def test_cli_failure_when_codex_missing(self):
        with patch.object(install.shutil, "which", return_value=None):
            with self.assertRaisesRegex(ValueError, "Codex CLI not found"):
                install.main([])


if __name__ == "__main__":
    unittest.main()
