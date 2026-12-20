#!/usr/bin/env bash
# Instala a skill short-form-ads e as 22 skills de gancho em ~/.claude/skills (Claude Code).
# Não substitui skill que já exista com o mesmo nome.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; S="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"; mkdir -p "$S"
put(){ if [ -e "$S/$2" ]; then echo "já existe, mantida: $2"; else cp -R "$1" "$S/$2" && echo "instalada: $2"; fi; }
put "$ROOT/skills/short-form-ads" short-form-ads
put "$ROOT/vendor/rediumvex_viral-hooks-skill" viral-hooks-100
find "$ROOT/vendor" -mindepth 2 -name SKILL.md | grep -v rediumvex_viral-hooks-skill/SKILL.md | while read -r f; do d=$(dirname "$f"); put "$d" "$(basename "$d")"; done
echo "Pronto. Abra uma conversa nova no Claude Code."
