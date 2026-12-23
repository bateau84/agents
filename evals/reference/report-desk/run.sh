#!/usr/bin/env bash
set -euo pipefail
umask 077
mode=${1:---plan}
stage=${2:-all}
[[ $# -le 2 && ( $mode == --plan || $mode == --live ) ]] || exit 2
case "$stage" in
  all) stages=(specifier designer general architect) ;;
  specifier|designer|general|architect) stages=("$stage") ;;
  *) exit 2 ;;
esac
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
base=$(cd "$here/../../../.." && pwd)
skills=${SKILLS_ROOT:-"$base/skills"}
agents=${AGENTS_ROOT:-"$base/agents"}
roles=c11c5e415ec1ab61318c039076c05783b59e73ca
cd "$skills"
mkdir -p .skill-evals
out=$(mktemp -d "$PWD/.skill-evals/report-desk-XXXXXXXX")
echo "Run directory $out"
printf 'roles=%s\nskills=%s\n' "$roles" "$(git rev-parse HEAD)" > "$out/revisions.txt"
for name in "${stages[@]}"; do
  git -C "$agents" show "$roles:agents/$name.md" > "$out/$name.md"
  cp "$here/$name.json" "$out/"
done
run() {
  local name=$1 phase=$2
  local args=(uv run --no-project python -I -B scripts/run_evals.py --iterations 1)
  if [[ $name == architect ]]; then
    args+=(--matrix-role "$out/$name.md" --matrix-packet "$out/$name.json" --cases architectural-decision:Foundation,architectural-decision:Challenge)
  else
    args+=(--qualification-role "$out/$name.md" --qualification-packet "$out/$name.json" --cases development)
  fi
  echo "$phase $name"
  if [[ $phase == plan ]]; then
    local flag=--qualification-plan
    if [[ $name == architect ]]; then flag=--matrix-plan; fi
    "${args[@]}" "$flag" </dev/null | tee "$out/$name.plan.json"
    return
  fi
  "${args[@]}" --engine podman --image "${IMAGE:?}" --model "${TARGET_MODEL:?}" --reasoning low \
    --judge-model "${JUDGE_MODEL:?}" --judge-reasoning medium --artifact-dir "$out/$name" "${catalog[@]}" </dev/null
}
for name in "${stages[@]}"; do run "$name" plan; done
[[ $mode == --live ]] || exit 0
catalog=()
if [[ -n ${CATALOG:-} ]]; then catalog=(--models-catalog "$CATALOG"); fi
package() {
  local rc=$?
  trap - EXIT
  cd "$out"
  printf 'exit=%s\n' "$rc" >> status.txt
  { find . -maxdepth 1 -type f -print0
    find . -type f -path './*-report-*/*.md' -print0
  } | tar --null -T - -czf "$out.tar.gz"
  echo "Review before sharing $out.tar.gz"
  exit "$rc"
}
trap package EXIT
result=0
for name in "${stages[@]}"; do
  rc=0
  run "$name" live || rc=$?
  printf '%s=%s\n' "$name" "$rc" >> "$out/status.txt"
  if (( rc > 1 )); then exit "$rc"; fi
  if (( rc == 1 )); then result=1; fi
done
exit "$result"
