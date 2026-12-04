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

    def test_install_tracks_requested_branch_and_connects(self):
        self.assertEqual(self.invoke("install", "--ref", "installation").returncode, 0)
        self.assertEqual(self.commands(), [
            "plugin add --help",
            "plugin marketplace add soarbyte/gpt-design-plugin --ref installation",
            f"plugin add {PLUGIN}",
            "login status", "mcp login gpt-design",
        ])

    def test_no_login_and_default_ref(self):
        self.assertEqual(self.invoke("install", "--no-login").returncode, 0)
        self.assertIn("plugin marketplace add soarbyte/gpt-design-plugin --ref main", self.commands())
        self.assertNotIn("login status", self.commands())

    def test_api_key_login_requires_official_chatgpt_sign_in(self):
        result = self.invoke("connect", LOGIN_STATUS="Logged in using an API key")
        self.assertEqual(result.returncode, 0)
        self.assertIn('-c forced_login_method="chatgpt" login', self.commands())

    def test_oauth_failure_does_not_claim_connection(self):
        result = self.invoke("install", MCP_EXIT="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("installed locally", result.stdout)
        self.assertNotIn("GPT Design connected", result.stdout)
        self.assertIn("was not connected", result.stderr)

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
