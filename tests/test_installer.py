"""Exercise the shell entry point without using an account or contacting GitHub."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "gpt-design.sh"
PLUGIN = "dev-1bf05286a2748191985c18c47a3b472b@gpt-design"


@unittest.skipUnless(shutil.which("bash") and shutil.which("git"), "requires Bash and Git")
class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.log = root / "commands"
        fake = root / "codex"
        fake.write_text(
            """#!/bin/sh
printf '%s\n' "$*" >> "$CALLS"
case "$*" in
  'login status') printf '%s\n' "${LOGIN_STATUS:-Logged in using ChatGPT}" ;;
  'mcp login gpt-design') exit "${MCP_EXIT:-0}" ;;
  'plugin marketplace upgrade gpt-design') exit "${UPGRADE_EXIT:-0}" ;;
  'plugin marketplace remove gpt-design')
    if [ "${MARKET_MISSING:-0}" -eq 1 ]; then
      echo 'Error: marketplace `gpt-design` is not configured or installed' >&2
      exit 1
    fi ;;
esac
""",
            encoding="utf-8",
        )
        fake.chmod(0o755)
        self.env = {**os.environ, "PATH": f"{root}{os.pathsep}{os.environ['PATH']}", "CALLS": str(self.log)}

    def invoke(self, *args, **env):
        return subprocess.run(
            ["bash", str(SCRIPT), *args], env={**self.env, **env},
            capture_output=True, text=True, check=False,
        )

    def commands(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_install_tracks_requested_branch_without_starting_oauth(self):
        self.assertEqual(self.invoke("install", "--ref", "preview").returncode, 0)
        self.assertEqual(self.commands(), [
            "plugin add --help",
            "plugin marketplace add soarbyte/gpt-design-plugin --ref preview",
            f"plugin add {PLUGIN}",
        ])

    def test_default_ref_and_legacy_no_login_option(self):
        self.assertEqual(self.invoke("install", "--no-login").returncode, 0)
        self.assertIn("plugin marketplace add soarbyte/gpt-design-plugin --ref installation", self.commands())
        self.assertNotIn("login status", self.commands())

    def test_connect_guides_to_managed_app_without_raw_oauth(self):
        result = self.invoke("connect")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Use Connect if shown", result.stdout)
        self.assertEqual(self.commands(), [])

    def test_menu_requires_terminal_and_does_not_change_anything(self):
        result = subprocess.run(
            ["bash", str(SCRIPT)], env=self.env, capture_output=True,
            text=True, start_new_session=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("interactive terminal", result.stderr)
        self.assertEqual(self.commands(), [])

    def test_update_refreshes_before_reinstall(self):
        self.assertEqual(self.invoke("update").returncode, 0)
        self.assertEqual(self.commands(), [
            "plugin add --help", "plugin marketplace upgrade gpt-design", f"plugin add {PLUGIN}",
        ])

    def test_update_does_not_continue_after_failed_refresh(self):
        self.assertNotEqual(self.invoke("update", UPGRADE_EXIT="1").returncode, 0)
        self.assertNotIn(f"plugin add {PLUGIN}", self.commands())

    def test_uninstall_is_idempotent_and_does_not_sign_out(self):
        self.assertEqual(self.invoke("uninstall", MARKET_MISSING="1").returncode, 0)
        self.assertEqual(self.commands(), [
            "plugin remove --help", f"plugin remove {PLUGIN}", "plugin marketplace remove gpt-design",
        ])

    def test_invalid_args_do_not_change_anything(self):
        self.assertNotEqual(self.invoke("install", "--ref", "--no-login").returncode, 0)
        self.assertEqual(self.commands(), [])
