# Releasing GPT Design

## Requirements

Use Python 3.9+, Git, repository write access, and enabled GitHub Actions. Release
automation uses GitHub's built-in `GITHUB_TOKEN` with `contents: write` only for
the publishing job. No OpenAI publishing credentials or custom GitHub secret are
required. Organization policies can restrict Actions or release creation.

Python is a contributor dependency. Users install through Codex's native GitHub
marketplace commands and do not need Python or a separate installer.

## Prepare a version

1. Change `version` in both `plugin/plugin.json` and
   `plugin/.codex-plugin/plugin.json`. Use stable `X.Y.Z`.
2. Keep the two interface objects and package names synchronized. The package
   identity is deliberately preserved.
3. Update `CHANGELOG.md`, review the skill and endpoint, and run:

   ```sh
   python3 scripts/validate.py
   python3 -m unittest discover -s tests -v
   python3 scripts/build-release.py --tag v1.0.6
   ```

4. Commit the reviewed files and push to `main`.

## Publish

A change to either version manifest on `main` automatically builds and publishes
that version. GitHub creates the `vX.Y.Z` tag at the exact source commit. Reusing
an existing version for a different commit fails; bump both manifests first.
Superseded builds on the same ref are canceled.

You can also push an annotated version tag from a clean checkout of source that
has already been pushed:

```sh
sh scripts/release.sh
```

The script derives the tag from the manifest, tests and builds locally, creates
an annotated tag, and pushes it. Tagged workflow runs enforce tag/manifest
equality. Manual dispatch supports `main` or an existing `vX.Y.Z` tag.

Watch the Actions run. A tag alone does not create release assets. Never move a
published tag or replace its assets; publish another version instead.

## Release assets

- `gpt-design-X.Y.Z.zip`: the portable plugin, with one top-level directory whose
  name matches `plugin.json`. It includes the compatibility manifest, icons, and
  the non-secret reference to the registered GPT Design Sites App.
- `SHA256SUMS.txt`: the ZIP's SHA-256 checksum.

Codex installs directly from the GitHub marketplace. These assets are an
alternative package for compatible hosts, not an installer and not an OpenAI
directory submission.

The builder includes only approved files from `plugin/`. It excludes the
marketplace wrapper, README images, backend code, `.env`, OAuth credentials, user tokens, and databases. ZIP entries, timestamps, and modes are fixed. With
the same Python/zlib toolchain, identical source produces identical ZIP bytes.
The archive is reopened and compared byte-for-byte with the approved source.

Validate the downloaded checksum with `sha256sum` on Linux, `shasum -a 256` on
macOS, or `Get-FileHash -Algorithm SHA256` on Windows. A checksum detects damaged
downloads; it is not an independent publisher signature.

CI checks Python 3.9 and 3.12. These checks cover packaging and marketplace
configuration. OAuth, tool discovery, and the interactive canvas require a
separate authenticated host test.

Reference: [GitHub automatic token authentication](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token).
