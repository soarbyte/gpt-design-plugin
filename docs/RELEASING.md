# Releasing GPT Design

## Requirements

Use Python 3.9+, Git, repository write access, and enabled GitHub Actions. Release
automation uses GitHub's built-in `GITHUB_TOKEN` with `contents: write` only for
the publishing job. No OpenAI publishing credentials or custom GitHub secret are
required. Organization policies can restrict Actions or release creation.

## Prepare a version

1. Change `version` in both `plugin/plugin.json` and
   `plugin/.codex-plugin/plugin.json`. Use stable `X.Y.Z`; prereleases are not
   supported by the easy installer.
2. Keep the two interface objects and package names synchronized. The package
   identity is deliberately preserved to avoid inventing a replacement plugin.
3. Update `CHANGELOG.md`, review the skill and endpoint, and run:

   ```sh
   python3 -m unittest discover -s tests -v
   python3 scripts/build-release.py --tag v1.0.5
   ```

4. Commit the reviewed files and push the source commit to the default branch.

## Publish

Pushing a change to either version manifest on `main` automatically builds and
publishes that version. This also creates the first release after the initial
source upload. The tag is created at the exact source commit. Reusing an existing
version for another commit fails; bump both manifests first.

Alternatively, from a clean checkout of a source commit already pushed to GitHub, run:

```sh
sh scripts/release.sh
```

The script derives the tag from the manifest, tests and builds locally, creates
an annotated tag, and pushes it. The `Release plugin` workflow validates the
exact tag on Ubuntu, macOS, and Windows, then builds and uploads the ZIP,
installers, and checksums to a GitHub Release. It refuses a tag that differs
from the manifest version. The first release is `v1.0.5`.

Watch the run in the repository's Actions tab. Installation URLs work only after
the release is published. A tag alone does not create downloadable assets.

You can retry a failed run using GitHub's rerun control. For manual dispatch,
select `main` or an existing `vX.Y.Z` tag. Tagged runs enforce manifest/tag equality. Do not move an already published
tag or replace assets under the same version; make a new version instead.

## What goes into the ZIP

The builder uses a fixed allowlist: `plugin/`, the marketplace descriptor,
README files, changelog, NOTICE, and this guide. It excludes backend source,
`.env`, account bindings, credentials, project databases, and build caches.
ZIP entry ordering, timestamps, and file modes are fixed. Identical source
with the same Python/zlib toolchain produces identical ZIP bytes.

## Local release verification

```sh
python3 scripts/install.py --archive dist/gpt-design-plugin-1.0.5.zip \
  --checksums dist/SHA256SUMS.txt --prefix /tmp/gpt-design-check --no-register
```

This verifies and extracts without modifying Codex. It does not test OAuth,
tool discovery, or the interactive canvas. Those need an authenticated host
session against the live service. Never add reviewer credentials or user
project data to this repository.

Reference: [GitHub automatic token authentication](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token).
