#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 3 ]] || { echo "Usage: assess.sh plan|offline|confirmation|live STUDY_DIR CONFIRMATION_DIR" >&2; exit 2; }
mode=$1
study=$(realpath -e "$2")
confirmation=$(realpath -e "$3")
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
skills=$(cd "${SKILLS_ROOT:-${BASE:-$HOME/git/bateau84}/skills}" && pwd)
framework=d417253ca6e7207a5d3e60dfd7821864cdf6c8e7
args=()
case "$mode" in
  live|confirmation)
    args+=(--engine podman --image "${IMAGE:?}" --report-model "${JUDGE_MODEL:?}" --report-reasoning medium)
    if [[ -n ${CATALOG:-} ]]; then args+=(--models-catalog "$(realpath -e "$CATALOG")"); fi ;;
  offline|plan) ;;
  *) exit 2 ;;
esac
work=$(mktemp -d "$(dirname "$skills")/.assessment-tools-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$skills" archive "$framework" scripts skills/architectural-decision | tar -x -C "$work"
cp "$here"/{assess.py,assessment.json} "$work/"
uv run --no-project python -I -B "$work/assess.py" "$study" "$confirmation" --mode "$mode" "${args[@]}" </dev/null
