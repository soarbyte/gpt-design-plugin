#!/usr/bin/env bash
# Manage only GPT Design through Codex's supported CLI.
set -euo pipefail

readonly repository='soarbyte/gpt-design-plugin'
readonly marketplace='gpt-design'
readonly plugin='dev-1bf05286a2748191985c18c47a3b472b@gpt-design'
readonly preview_ref='installation'


# Animation is for people at terminals, never for redirected logs or CI.
interactive=no
if [[ -t 2 && ${TERM:-dumb} != dumb && -z ${CI:-} ]]; then interactive=yes; fi
cyan='' green='' red='' dim='' reset=''
if [[ $interactive == yes && -z ${NO_COLOR:-} ]]; then
  cyan=$'\033[1;36m' green=$'\033[1;32m' red=$'\033[1;31m'
  dim=$'\033[2m' reset=$'\033[0m'
fi
spinner_pid=''
step=0
total=0

badge() {
  printf '%s[%s]%s %s\n' "$1" "$2" "$reset" "$3" >&2
}

banner() {
  if [[ $interactive == yes ]]; then
    # An artboard and pointer, drawn in ASCII so no special font is needed.
    printf '\n%s%s%s\n%s%s%s  %sGPT Design%s\n%s%s%s  %s%s%s\n%s%s%s\n%s%s%s\n\n' \
      "$cyan" '   +------+' "$reset" \
      "$cyan" '   | .--. |' "$reset" "$cyan" "$reset" \
      "$cyan" '   | :  : |' "$reset" "$dim" "$1" "$reset" \
      "$cyan" '   +--\---+' "$reset" \
      "$cyan" '       \>' "$reset" >&2
  else
    printf 'GPT Design | %s\n' "$1" >&2
  fi
}

spin() {
  local label=$1 frames='|/-\' i=0
  while :; do
    printf '\r%s%s%s %s' "$cyan" "${frames:i:1}" "$reset" "$label" >&2
    i=$(( (i + 1) % 4 ))
    sleep 0.12
  done
}

stop_spinner() {
  if [[ -n $spinner_pid ]]; then
    kill "$spinner_pid" 2>/dev/null || :
    wait "$spinner_pid" 2>/dev/null || :
    spinner_pid=''
    # Erase the previous frame even when ANSI escapes are disabled.
    printf '\r%*s\r' "$((${#step_label} + 3))" '' >&2
  fi
}
trap stop_spinner EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

next_step() {
  step=$((step + 1))
  step_label="($step/$total) $1"
}

run_step() {
  local label=$1 output rc=0
  shift
  next_step "$label"

  # Background only the display, not the Codex operation.
  if [[ $interactive == yes ]]; then
    spin "$step_label" &
    spinner_pid=$!
  else
    badge "$dim" RUN "$step_label"
  fi
  output=$("$@" 2>&1) || rc=$?
  stop_spinner

  if [[ $rc -eq 0 ]]; then
    badge "$green" OK "$step_label"
    if [[ -n $output && ${GPT_DESIGN_VERBOSE:-0} == 1 ]]; then
      printf '%s\n' "$output" >&2
    fi
  else
    badge "$red" FAIL "$step_label"
    if [[ -n $output ]]; then printf '%s\n' "$output" >&2; fi
  fi
  return "$rc"
}

remove_marketplace() {
  local output rc=0
  # Treat only Codex's specific "already absent" error as a successful removal.
  output=$(LC_ALL=C codex plugin marketplace remove "$marketplace" 2>&1) || rc=$?
  if [[ $output == *'marketplace `gpt-design` is not configured or installed'* ]]; then
    return 0
  fi
  if [[ -n $output ]]; then printf '%s\n' "$output"; fi
  return "$rc"
}

usage() {
  cat <<'HELP'
Usage: bash gpt-design.sh [COMMAND]

  menu                             Open the interactive menu (default)
  install [--ref REF]              Install from the selected branch
  update                           Refresh the tracked ref and reinstall
  connect                          Show how to connect the managed Sites App
  uninstall                        Remove the plugin and its local marketplace
  --help                           Show this help

  NO_COLOR=1                       Disable colors
  GPT_DESIGN_VERBOSE=1             Show Codex output for successful steps
HELP
}

die() {
  badge "$red" FAIL "$*"
  exit 1
}

require_codex() {
  command -v codex >/dev/null 2>&1 ||
    die 'Install the Codex CLI first: https://developers.openai.com/codex/cli'
  codex plugin "$1" --help >/dev/null 2>&1 ||
    die 'Update Codex CLI to a version with plugin management.'
}

connect() {
  banner 'Connect'
  printf '%s\n' \
    'Open Codex or ChatGPT desktop with the account that can access GPT Design.' \
    'Go to Plugins, select the GPT Design marketplace, then open GPT Design.' \
    'Use Connect if shown, then open a new chat.' \
    'If the App is unavailable, the current account does not have confirmed access.' \
    'This terminal command does not log in or change the App’s access.'
}

menu() {
  local choice confirm rc=0
  # The bootstrap supplies Bash source without a script file; read menu choices
  # from the real terminal rather than from the caller's stdin.
  if ! { exec 3<>/dev/tty; } 2>/dev/null; then
    die 'The menu needs an interactive terminal. Use an explicit command in non-interactive environments.'
  fi
  while :; do
    banner 'Setup'
    printf '%s\n' '  1  Install GPT Design' '  2  Connect the Sites App' \
      '  3  Update GPT Design' '  4  Uninstall GPT Design' '  0  Exit' '' >&3
    printf 'Select an option: ' >&3
    IFS= read -r choice <&3 || break
    rc=0
    case "$choice" in
      1) ( main install --ref "$preview_ref" ) || rc=$? ;;
      2) ( main connect ) || rc=$? ;;
      3) ( main update ) || rc=$? ;;
      4)
        printf 'Remove GPT Design from this Codex install? [y/N] ' >&3
        IFS= read -r confirm <&3 || break
        if [[ $confirm == [yY] || $confirm == [yY][eE][sS] ]]; then
          ( main uninstall ) || rc=$?
        else
          printf 'Uninstall cancelled.\n' >&3
        fi
        ;;
      0|q|Q) break ;;
      *) printf 'Choose 0–4.\n' >&3 ;;
    esac
    if [[ $rc -ne 0 ]]; then
      printf 'The operation did not complete (exit %s).\n' "$rc" >&3
    fi
    printf '\nPress Enter to return to the menu… ' >&3
    IFS= read -r choice <&3 || break
  done
  exec 3>&-
}

main() {
  local action=${1:-menu} ref=$preview_ref
  if [[ $# -gt 0 ]]; then shift; fi
  case "$action" in
    menu)
      [[ $# -eq 0 ]] || die 'menu takes no options.'
      menu
      ;;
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
            # Backward compatibility: installs no longer attempt raw OAuth.
            shift
            ;;
          *) die "Unknown install option: $1" ;;
        esac
      done
      require_codex add
      command -v git >/dev/null 2>&1 || die 'Git is required to fetch the marketplace.'
      banner 'Install'
      total=2
      run_step 'Fetch the marketplace' codex plugin marketplace add "$repository" --ref "$ref" || exit $?
      run_step 'Install the plugin' codex plugin add "$plugin" || exit $?
      printf 'GPT Design installed locally in Codex.\n'
      printf 'To set up the App, choose Connect in the menu.\n'
      ;;
    update)
      [[ $# -eq 0 ]] || die 'update takes no options.'
      require_codex add
      command -v git >/dev/null 2>&1 || die 'Git is required to refresh the marketplace.'
      banner 'Update'
      total=2
      run_step 'Refresh the marketplace' codex plugin marketplace upgrade "$marketplace" || exit $?
      run_step 'Install the latest tracked version' codex plugin add "$plugin" || exit $?
      printf 'GPT Design updated. Open a new Codex chat to use it.\n'
      ;;
    connect)
      [[ $# -eq 0 ]] || die 'connect takes no options.'
      connect
      ;;
    uninstall)
      [[ $# -eq 0 ]] || die 'uninstall takes no options.'
      require_codex remove
      banner 'Uninstall'
      total=2
      run_step 'Remove the plugin' codex plugin remove "$plugin" || exit $?
      run_step 'Remove the marketplace' remove_marketplace || exit $?
      printf 'GPT Design removed from this Codex install. Your account and saved projects are unchanged.\n'
      ;;
    *)
      usage >&2
      die "Unknown command: $action"
      ;;
  esac
}

main "$@"
