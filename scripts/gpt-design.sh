#!/usr/bin/env bash
# Manage only GPT Design through Codex's supported CLI.
set -euo pipefail

readonly repository='soarbyte/gpt-design-plugin'
readonly marketplace='gpt-design'
readonly plugin='dev-1bf05286a2748191985c18c47a3b472b@gpt-design'
readonly server='gpt-design'

usage() {
  cat <<'HELP'
Usage: bash gpt-design.sh COMMAND

  install [--ref REF] [--no-login]  Install; sign in and try to connect by default
  update                           Refresh the tracked ref and reinstall
  connect                          Sign in and retry GPT Design authorization
  uninstall                        Remove the plugin and its local marketplace
  --help                           Show this help
HELP
}

die() {
  printf 'GPT Design: %s\n' "$*" >&2
  exit 1
}

require_codex() {
  command -v codex >/dev/null 2>&1 ||
    die 'Install the Codex CLI first: https://developers.openai.com/codex/cli'
  codex plugin "$1" --help >/dev/null 2>&1 ||
    die 'Update Codex CLI to a version with plugin management.'
}

connect() {
  # Confirm the existing login is a ChatGPT login, not an API-key login.
  # Never read or copy Codex credentials or send them to the MCP endpoint.
  local status
  status=$(codex login status 2>&1) || status=''
  if [[ $status != *'Logged in using ChatGPT'* ]]; then
    printf 'Sign in with ChatGPT in the browser opened by Codex.\n'
    codex -c 'forced_login_method="chatgpt"' login ||
      die 'ChatGPT sign-in did not finish. Retry with: bash gpt-design.sh connect'
  fi

  if ! codex mcp login "$server"; then
    die 'GPT Design was not connected. If Codex reports unsupported client registration, the service must enable a supported OAuth client. Retry with connect once available.'
  fi
  printf 'GPT Design connected. Open a new Codex chat and enable GPT Design.\n'
}

main() {
  local action=${1:-help} ref=main login=yes output
  if [[ $# -gt 0 ]]; then shift; fi
  case "$action" in
    help|-h|--help)
      usage
      return
      ;;
    install)
      while [[ $# -gt 0 ]]; do
        case "$1" in
          --ref)
            [[ $# -ge 2 && -n $2 && $2 != -* ]] || die '--ref requires a Git ref.'
            ref=$2
            shift 2
            ;;
          --no-login)
            login=no
            shift
            ;;
          *) die "Unknown install option: $1" ;;
        esac
      done
      require_codex add
      command -v git >/dev/null 2>&1 || die 'Git is required to fetch the marketplace.'
      codex plugin marketplace add "$repository" --ref "$ref"
      codex plugin add "$plugin"
      printf 'GPT Design installed locally in Codex.\n'
      if [[ $login == yes ]]; then connect; fi
      ;;
    update)
      [[ $# -eq 0 ]] || die 'update takes no options.'
      require_codex add
      command -v git >/dev/null 2>&1 || die 'Git is required to refresh the marketplace.'
      codex plugin marketplace upgrade "$marketplace"
      codex plugin add "$plugin"
      printf 'GPT Design updated. Open a new Codex chat to use it.\n'
      ;;
    connect)
      [[ $# -eq 0 ]] || die 'connect takes no options.'
      require_codex add
      connect
      ;;
    uninstall)
      [[ $# -eq 0 ]] || die 'uninstall takes no options.'
      require_codex remove
      codex plugin remove "$plugin"
      # Codex currently exits nonzero when asked to remove an absent marketplace.
      if output=$(codex plugin marketplace remove "$marketplace" 2>&1); then
        printf '%s\n' "$output"
      elif [[ $output != *'marketplace `gpt-design` is not configured or installed'* ]]; then
        printf '%s\n' "$output" >&2
        die 'Could not remove the marketplace.'
      fi
      printf 'GPT Design removed from this Codex install. Your account and saved projects are unchanged.\n'
      ;;
    *)
      usage >&2
      die "Unknown command: $action"
      ;;
  esac
}

main "$@"
