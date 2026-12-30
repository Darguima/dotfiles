#!/usr/bin/env bash
# Copies the Claude Desktop settings managed by these dotfiles from the live
# app config into files/claude_desktop/config.json.
# The managed settings are listed in files/claude_desktop/managed_paths.json.
set -euo pipefail

usage() {
  echo "Usage: bash $0 [--diff]" >&2
  echo "  --diff  only show what would change, do not write" >&2
}

diff_only=false
case "${1:-}" in
  "") ;;
  --diff) diff_only=true ;;
  *) usage; exit 1 ;;
esac

role_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
paths_file="$role_dir/files/claude_desktop/managed_paths.json"
dotfiles_file="$role_dir/files/claude_desktop/config.json"
live_file="${CLAUDE_DESKTOP_CONFIG:-$HOME/.config/Claude/claude_desktop_config.json}"

if [[ ! -f "$live_file" ]]; then
  echo "Claude Desktop config not found: $live_file (open the app once first)" >&2
  exit 1
fi

# Keep only the managed paths; a path missing from the app is left out.
exported=$(jq --slurpfile paths "$paths_file" '
  . as $live
  | reduce $paths[0][] as $p ({};
      ($live | getpath($p)) as $v
      | if $v == null then . else setpath($p; $v) end)
' "$live_file")

if [[ -f "$dotfiles_file" ]] && diff -q <(jq -S . "$dotfiles_file") <(jq -S . <<< "$exported") > /dev/null; then
  echo "Already up to date: $dotfiles_file"
  exit 0
fi

if $diff_only; then
  diff -u --label dotfiles --label app \
    <(if [[ -f "$dotfiles_file" ]]; then jq -S . "$dotfiles_file"; fi) \
    <(jq -S . <<< "$exported") || true
  exit 0
fi

printf '%s\n' "$exported" > "$dotfiles_file"
echo "Updated: $dotfiles_file"
echo "Review it with: git diff -- $dotfiles_file"
