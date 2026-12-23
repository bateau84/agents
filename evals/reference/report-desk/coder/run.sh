#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ( $# == 2 || ( $# == 3 && $2 == ownership ) ) && ( $1 == plan || $1 == live ) ]] || {
  echo 'Usage: run.sh plan|live INPUT.tar.gz or run.sh plan|live ownership [CODER_REV]' >&2
  exit 2
}
mode=$1
input=$2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
base=${BASE:-"$HOME/git/bateau84"}
skills=$(cd "${SKILLS_ROOT:-$base/skills}" && pwd)
agents=$(cd "${AGENTS_ROOT:-$base/agents}" && pwd)
framework=d417253ca6e7207a5d3e60dfd7821864cdf6c8e7
revision=8a2007dd890fbdd539c37b1dfea2425319fe3f39
if [[ $mode == live ]]; then
  : "${IMAGE:?}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}"
fi
work=$(mktemp -d "$(dirname "$skills")/.coder-tools-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$skills" archive "$framework" scripts skills/architectural-decision | tar -x -C "$work"
git -C "$agents" show "$revision:agents/coder.md" > "$work/coder.md"
py=(uv run --no-project python -I -B)
candidate=()
revision2=
prefix=coder
if [[ $input == ownership ]]; then
  prefix=coder-ownership
  "${py[@]}" "$here/ownership.py" "$work"
  if (( $# == 3 )); then
    revision2=$(git -C "$agents" rev-parse --verify --end-of-options "$3^{commit}")
    git -C "$agents" show "$revision2:agents/coder.md" > "$work/candidate.md"
    candidate=(--qualification-candidate "$work/candidate.md")
  fi
  echo 'Three written Task-manager assignments. No dispatch or implementation.'
else
  "${py[@]}" "$here/handoff.py" "$(realpath -e "$input")" "$work"
  echo 'Eight retained handoffs plus three controls. Zero producer calls.'
fi
command=("${py[@]}" "$work/scripts/run_evals.py" --qualification-role "$work/coder.md"
         --qualification-packet "$work/packet.json" --cases development --iterations 1 --judge-circumstances "${candidate[@]}")
"${command[@]}" --qualification-plan </dev/null | tee "$work/plan.json"
[[ $mode == live ]] || exit 0
args=()
if [[ -n ${CATALOG:-} ]]; then args+=(--models-catalog "$(realpath -e "$CATALOG")"); fi
mkdir -p "$skills/.skill-evals"
out=$(mktemp -d "$skills/.skill-evals/$prefix-XXXXXXXX")
printf 'skills=%s\ncoder=%s\n' "$framework" "$revision" > "$out/revisions.txt"
cp "$work"/{coder.md,packet.json,sources.json,plan.json} "$out/"
if [[ -n ${revision2:-} ]]; then
  printf 'candidate=%s\n' "$revision2" >> "$out/revisions.txt"
  cp "$work/candidate.md" "$out/"
fi
rc=0
"${command[@]}" --engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low \
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium --artifact-dir "$out/readers" "${args[@]}" </dev/null || rc=$?
cd "$out"
files=(revisions.txt coder.md packet.json sources.json plan.json status.txt)
[[ -z ${revision2:-} ]] || files+=(candidate.md)
for name in results.md answers.json provenance.json; do
  matches=(readers-report-*/"$name")
  if [[ ${#matches[@]} == 1 && -f ${matches[0]} ]]; then
    files+=("${matches[0]}")
  else
    echo "Incomplete reader report. Missing $name" >&2
    rc=2
  fi
done
printf 'exit=%s\n' "$rc" > status.txt
tar -czf "$out.tar.gz" -- "${files[@]}"
echo "Review before sharing $out.tar.gz"
exit "$rc"
