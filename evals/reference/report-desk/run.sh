#!/usr/bin/env bash
set -euo pipefail
umask 077
mode=${1:---plan}
scope=${2:-targeted}
[[ "$mode" == --plan || "$mode" == --live ]] || exit 2
if (( $# >= 2 )); then shift 2; else set --; fi
case "$scope" in
  targeted|all) stages=(specifier designer general architect) ;;
  specifier|designer|general|architect) stages=("$scope") ;;
  replay) stages=() ;;
  confirmation) stages=(confirmation) ;;
  *) exit 2 ;;
esac
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
base=${BASE:-"$HOME/git/bateau84"}
skills=$(cd "${SKILLS_ROOT:-$base/skills}" && pwd)
agents=$(cd "${AGENTS_ROOT:-$base/agents}" && pwd)
old=c11c5e415ec1ab61318c039076c05783b59e73ca
new=63fa24c7f977dd09182c2d3f99b647500f8f924f
framework=d5a040151f66a435d6c2b3451f8ee92accd9e832
if [[ $scope == architect && $# == 1 ]]; then
  new=$(git -C "$agents" rev-parse --verify --end-of-options "$1^{commit}")
  shift
fi
sources=()
if [[ $scope == replay || $scope == all ]]; then
  (( $# )) || { echo 'Pass original Report Desk run roots after the scope.' >&2; exit 2; }
  for dir in "$@"; do
    dir=$(cd "$dir" && pwd)
    before=${#sources[@]}
    for role in specifier designer general architect; do
      if [[ -f $dir/$role.json ]]; then
        [[ -d $dir/$role/jobs ]] || { echo "Missing original jobs in $dir/$role" >&2; exit 2; }
        sources+=(--source "$dir/$role")
      fi
    done
    (( ${#sources[@]} > before )) || { echo "No study packets at $dir" >&2; exit 2; }
  done
elif (( $# )); then exit 2; fi
if [[ $mode == --live ]]; then
  : "${IMAGE:?}" "${JUDGE_MODEL:?}"
  if (( ${#stages[@]} )); then : "${TARGET_MODEL:?}"; fi
fi
catalog=()
if [[ -n ${CATALOG:-} ]]; then catalog=(--models-catalog "$(realpath -e "$CATALOG")"); fi
mkdir -p "$skills/.skill-evals"
out=$(mktemp -d "$skills/.skill-evals/report-desk-v3-XXXXXXXX")
work=$(mktemp -d "$(dirname "$skills")/.report-desk-tools-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
echo "Private run directory $out"
git -C "$skills" archive "$framework" scripts skills/architectural-decision | tar -x -C "$work"
cd "$work"
printf 'original=%s\ncandidate=%s\nskills=%s\njudge=case-constraints/v1 (treatment-blind)\n' "$old" "$new" "$framework" > "$out/revisions.txt"
cp "$here"/*.json "$out/"
if (( ${#sources[@]} )); then
  # Regrade against the original applicant conditions, never the new constraints.
  prior=e4e19e1604e82c2bc5179ff69b47212a2ed2a665
  mkdir "$out/replay-packets"
  printf 'replay_packets=%s\n' "$prior" >> "$out/revisions.txt"
  for role in general designer specifier architect; do
    git -C "$agents" show "$prior:evals/reference/report-desk/$role.json" > "$out/replay-packets/$role.json"
  done
fi
for name in "${stages[@]}"; do
  role=$name
  if [[ $name == confirmation ]]; then role=architect; fi
  git -C "$agents" show "$old:agents/$role.md" > "$out/$name.original.md"
  git -C "$agents" show "$new:agents/$role.md" > "$out/$name.md"
done
py=(uv run --no-project python -I -B)
run() {
  local phase=$1 name=$2 selector=resolved flag=--qualification-plan
  local args=("${py[@]}" scripts/run_evals.py --iterations 1 --judge-circumstances)
  if [[ $name == replay ]]; then
    args=("${py[@]}" scripts/reassess_responses.py "${sources[@]}" --packets "$out/replay-packets" --out "$out/replay")
    if [[ $phase == live ]]; then
      args+=(--live --engine podman --image "$IMAGE" --report-model "$JUDGE_MODEL" --report-reasoning medium "${catalog[@]}")
    fi
    "${args[@]}" </dev/null
    return
  fi
  if [[ $name == architect ]]; then
    args+=(--matrix-role "$out/$name.md" --matrix-packet "$out/$name.json" --cases architectural-decision:Challenge)
    flag=--matrix-plan
  else
    if [[ $name == general ]]; then selector=incomplete; fi
    if [[ $name == confirmation ]]; then selector=confirmation-mismatch; fi
    args+=(--qualification-role "$out/$name.original.md" --qualification-candidate "$out/$name.md"
           --qualification-packet "$out/$name.json" --cases "$selector")
  fi
  if [[ $phase == plan ]]; then
    "${args[@]}" "$flag" </dev/null | tee "$out/$name.plan.json"
    return
  fi
  "${args[@]}" --engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low \
    --judge-model "$JUDGE_MODEL" --judge-reasoning medium --artifact-dir "$out/$name" "${catalog[@]}" </dev/null
}
if (( ${#sources[@]} )); then stages=(replay "${stages[@]}"); fi
for name in "${stages[@]}"; do echo "Plan $name"; run plan "$name"; done
[[ $mode == --live ]] || exit 0
package() {
  local rc=$?
  trap - EXIT
  rm -rf -- "$work"
  cd "$out"
  printf 'exit=%s\n' "$rc" >> status.txt
  { find . -maxdepth 1 -type f -print0
    find . -type f \( -path './replay-packets/*.json' -o -path './*-report-*/*.md' -o -path './*-report-*/answers.json' -o -path './*-report-*/provenance.json' \
      -o -path './replay/results.md' -o -path './replay/observations.jsonl' \) -print0
  } | tar --null -T - -czf "$out.tar.gz"
  echo "Review before sharing $out.tar.gz"
  exit "$rc"
}
trap package EXIT
result=0
for name in "${stages[@]}"; do
  rc=0
  echo "Live $name"
  run live "$name" || rc=$?
  printf '%s=%s\n' "$name" "$rc" >> "$out/status.txt"
  if (( rc > 1 )); then exit "$rc"; fi
  if (( rc == 1 )); then result=1; fi
done
exit "$result"
