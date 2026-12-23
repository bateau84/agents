#!/usr/bin/env bash
set -euo pipefail
umask 077
mode=${1:---plan}
if (( $# > 1 )) || [[ $mode != --plan && $mode != --live ]]; then
  echo "Usage: bash run.sh [--plan|--live]" >&2
  exit 2
fi
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
skills=$(cd "${SKILLS_ROOT:-${BASE:-$HOME/git/bateau84}/skills}" && pwd)
role=4f0d656ae41c4eeffdcc262ca9b72cfd543eb51e
framework=d5a040151f66a435d6c2b3451f8ee92accd9e832
catalog=()
if [[ $mode == --live ]]; then
  : "${IMAGE:?}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}"
  if [[ -n ${CATALOG:-} ]]; then catalog=(--models-catalog "$(realpath -e "$CATALOG")"); fi
fi

work=$(mktemp -d "$(dirname "$skills")/.bus-board-tools-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$skills" archive "$framework" scripts skills/architectural-decision | tar -x -C "$work"
git -C "${AGENTS_ROOT:-$here}" show "$role:agents/architect.md" > "$work/architect.md"
cp "$here"/{architect.json,export_answers.py} "$work/"
cd "$work"
py=(uv run --no-project python -I -B)
args=(scripts/run_evals.py --matrix-role architect.md --matrix-packet architect.json
      --cases architectural-decision:Bus-Foundation,architectural-decision:Bus-Challenge
      --iterations 1 --judge-circumstances)
"${py[@]}" "${args[@]}" --matrix-plan </dev/null | tee plan.json
[[ $mode == --live ]] || exit 0
mkdir -p "$skills/.skill-evals"
out=$(mktemp -d "$skills/.skill-evals/bus-board-XXXXXXXX")
echo "Private run directory $out"
cp architect.json architect.md plan.json "$out/"
printf 'architect=%s\nskills=%s\n' "$role" "$framework" > "$out/revisions.txt"
rc=0
"${py[@]}" "${args[@]}" --engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low \
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium --artifact-dir "$out/matrix" \
  "${catalog[@]}" </dev/null || rc=$?
"${py[@]}" export_answers.py "$out" "$rc" </dev/null
exit "$rc"
