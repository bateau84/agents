#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 2 && ( $1 == plan || $1 == live ) ]] || { echo 'Usage: recover.sh plan|live SUITE.tar.gz' >&2; exit 2; }
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
skills=$(cd "${SKILLS_ROOT:-${BASE:-$HOME/git/bateau84}/skills}" && pwd)
work=$(mktemp -d "$(dirname "$skills")/.judge-recovery-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$skills" archive d417253ca6e7207a5d3e60dfd7821864cdf6c8e7 scripts skills/architectural-decision | tar -x -C "$work"
cp "$here"/{calibrate.py,policy.json,diagnose.py,recover.py,test_recover.py} "$work/"
# Avoid silently reusing the catalog associated with the failed study.
unset OPENCODE_EVAL_RUNNER_MODELS
uv run --no-project python -I -B "$work/recover.py" "$1" "$2" </dev/null
