Install GPT Design from this release without an OpenAI directory submission.

Assets:

- `gpt-design-plugin-X.Y.Z.zip`: plugin, Codex marketplace descriptor, and documentation.
- `install.py`: cross-platform Python installer, including local ZIP installation.
- `install.sh` / `install.ps1`: convenient bootstrap installers for the latest release.
- `SHA256SUMS.txt`: checksums of the four downloadable assets.

The installer checks the ZIP against SHA256SUMS.txt before extracting it. Checksums
detect corruption; they are not an independent publisher signature. The bootstrap
and Python installer are trusted code downloaded over HTTPS from this repository.
For inspection and verification instructions, see the README.

The hosted canvas still requires server sign-in. Account eligibility, regional
availability, and host support continue to apply. A separate model API key is
not required. This release does not install a local backend or publish mockups
as production websites.
