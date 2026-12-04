#!/usr/bin/env sh
set -eu
command -v python3 >/dev/null 2>&1 || { echo 'Python 3.9+ is required.' >&2; exit 1; }
command -v curl >/dev/null 2>&1 || { echo 'curl is required.' >&2; exit 1; }
task_tmp=$(mktemp -d)
trap 'rm -rf "$task_tmp"' EXIT HUP INT TERM
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 \
  'https://github.com/soarbyte/gpt-design-plugin/releases/latest/download/install.py' \
  --output "$task_tmp/install.py"
python3 "$task_tmp/install.py" "$@"
