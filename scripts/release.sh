#!/usr/bin/env sh
# Validate locally, create an annotated tag, then push it to trigger Actions.
set -eu
cd "$(dirname "$0")/.."
command -v python3 >/dev/null 2>&1 || { echo 'Python 3.9+ is required.' >&2; exit 1; }
if [ -n "$(git status --porcelain)" ]; then
  echo 'Commit or stash all changes before releasing.' >&2
  exit 1
fi
release_version=$(python3 -c 'import json; print(json.load(open("plugin/plugin.json"))["version"])')
release_tag="v$release_version"
python3 -m unittest discover -s tests -v
python3 scripts/build-release.py --tag "$release_tag"
git rev-parse --verify "refs/tags/$release_tag" >/dev/null 2>&1 && { echo "Tag $release_tag already exists." >&2; exit 1; }
git tag -a "$release_tag" -m "GPT Design $release_version"
git push origin "$release_tag"
