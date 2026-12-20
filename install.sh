#!/usr/bin/env bash
# Installs the short-form-ads skill and the 22 hook skills into ~/.claude/skills (Claude Code).
# Never overwrites a skill that already exists with the same name.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; S="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"; mkdir -p "$S"
put(){ if [ -e "$S/$2" ]; then echo "already there, kept: $2"; else cp -R "$1" "$S/$2" && echo "installed: $2"; fi; }
put "$ROOT/skills/short-form-ads" short-form-ads
put "$ROOT/vendor/rediumvex_viral-hooks-skill" viral-hooks-100
find "$ROOT/vendor" -mindepth 2 -name SKILL.md | grep -v rediumvex_viral-hooks-skill/SKILL.md | while read -r f; do d=$(dirname "$f"); put "$d" "$(basename "$d")"; done
echo "Done. Start a new Claude Code conversation."
