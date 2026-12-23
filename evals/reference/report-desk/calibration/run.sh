#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 2 && ( $1 == plan || $1 == live ) ]] || { echo 'Usage: run.sh plan|live boundary.tar.gz' >&2; exit 2; }
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
skills=$(cd "${SKILLS_ROOT:-${BASE:-$HOME/git/bateau84}/skills}" && pwd)
work=$(mktemp -d "$(dirname "$skills")/.calibration-tools-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
pin=d417253ca6e7207a5d3e60dfd7821864cdf6c8e7
git -C "$skills" archive "$pin" scripts skills/architectural-decision | tar -x -C "$work"
cp "$here"/{policy.json,calibrate.py,test_calibration.py} "$work/"
args=()
if [[ $1 == plan ]]; then uv run --no-project python -I -B "$work/test_calibration.py"; fi
if [[ $1 == live ]]; then
  args+=(--engine podman --image "${IMAGE:?}" --report-model "${JUDGE_MODEL:?}" --report-reasoning medium)
  if [[ -n ${CATALOG:-} ]]; then args+=(--models-catalog "$(realpath -e "$CATALOG")"); fi
fi
uv run --no-project python -I -B "$work/calibrate.py" "$1" "$2" "$skills/.skill-evals" "${args[@]}" </dev/null
