#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 2 && ( $1 == plan || $1 == live ) ]] || { echo 'Usage: run.sh plan|live RECOVERY.tar.gz' >&2; exit 2; }
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
base=${BASE:-"$HOME/git/bateau84"}
skills=$(cd "${SKILLS_ROOT:-$base/skills}" && pwd)
agents=$(cd "${AGENTS_ROOT:-$base/agents}" && pwd)
work=$(mktemp -d "$(dirname "$skills")/.pilot-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
mkdir "$work/new"
fw=d417253ca6e7207a5d3e60dfd7821864cdf6c8e7
new=5f3ba2ac328fe5362bfcd5c15a64b7bd56fcfb70
role=4f0d656ae41c4eeffdcc262ca9b72cfd543eb51e
git -C "$skills" archive "$fw" scripts skills/architectural-decision/SKILL.md | tar -x -C "$work"
git -C "$skills" archive "$new" skills/architectural-decision/SKILL.md | tar -x -C "$work/new"
git -C "$skills" archive "$new" skills/architectural-decision/evals | tar -x -C "$work"
git -C "$agents" show "$role:agents/architect.md" > "$work/architect.md"
git -C "$agents" show 613455ab998b7fabd8271ea1b461988f1e8832ff:evals/reference/report-desk/architect.json > "$work/architect.json"
cp "$here"/finish.py "$here"/../report-desk/calibration/{policy.json,calibrate.py} "$work/"
printf 'framework_and_original=%s\nrevised=%s\narchitect=%s\n' "$fw" "$new" "$role" > "$work/revisions.txt"
uv run --no-project python -I -B "$work/finish.py" "$1" "$2" </dev/null
