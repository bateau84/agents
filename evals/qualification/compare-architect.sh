#!/usr/bin/env bash
# Run from the skills checkout. Pass the Architect pilot commit from ../agents.
set -euo pipefail
umask 077
ref=${1:?provide the pilot commit}
mode=${2:---plan}
[[ $mode == --plan || $mode == --live ]] || exit 2
candidate=$(git -C ../agents rev-parse --verify "$ref^{commit}")
base=09d2d99b5153caed9056d1bc34e3ce55a3982533
if [[ $mode == --live ]]; then
  : "${IMAGE:?}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}" "${MODELS_CATALOG:?}"
  test -s "$MODELS_CATALOG"
fi
mkdir -p .skill-evals
out=$(mktemp -d "$PWD/.skill-evals/architect-charter-XXXXXXXX")
echo "Evidence directory $out"
printf '%s\n' "$base" "$candidate" > "$out/revisions.txt"
for role in current candidate; do
  commit=$base
  if [[ $role == candidate ]]; then commit=$candidate; fi
  git -C ../agents show "$commit:agents/architect.md" > "$out/$role.md"
done
run=(uv run --no-project python -I -B scripts/run_evals.py)
cases=architectural-decision:Decision-02,architectural-decision:Decision-03,architectural-decision:Decision-05
stage() {
  local name=$1 kind=$2 rc=0
  shift 2
  if [[ $mode == --plan ]]; then
    "${run[@]}" "--$kind-plan" "$@"
    return
  fi
  "${run[@]}" "$@" --engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low \
    --judge-model "$JUDGE_MODEL" --judge-reasoning medium --models-catalog "$MODELS_CATALOG" \
    --iterations 1 --artifact-dir "$out/$name" || rc=$?
  local reports=("$out/$name"-report-*)
  [[ $rc -le 1 && ${#reports[@]} == 1 && -s ${reports[0]}/results.md ]] || return 2
  if [[ $kind == matrix ]]; then
    jq -se 'map({evidence_id:.artifact_evidence_id,classification,response:.target.attempts[-1].result.text,
      grade:.judge.semantic.data.grade}) | if length == 12 and all(.[]; (.classification=="pass" or .classification=="fail") and (.response|type=="string"))
      then . else error("incomplete matrix") end' "$out/$name"/jobs/case-*/iteration-1.json > "${reports[0]}/answers.json"
  else
    jq -e '.interview.records | length == 9 and all(.[]; .classification=="pass" or .classification=="fail")' "${reports[0]}/answers.json" >/dev/null
  fi
}
package() {
  local status=$?
  trap - EXIT
  (cd "$out"; shopt -s nullglob
   printf 'exit=%s\n' "$status" > status.txt
   tar -czf "$out.tar.gz" revisions.txt status.txt *-report-*/results.md *-report-*/answers.json *-report-*/provenance.json *-report-*/architectural-decision/*.md)
  echo "Review before sharing $out.tar.gz"
  exit "$status"
}
if [[ $mode == --live ]]; then
  command -v jq >/dev/null
  trap package EXIT
fi
for packet in architect.v2 architect.organization.v1; do
  git -C ../agents show "$base:evals/qualification/$packet.json" > "$out/$packet.json"
  selection=development
  if [[ $packet == architect.organization.v1 ]]; then selection=development,reserve; fi
  stage "$packet" qualification --qualification-packet "$out/$packet.json" --qualification-role "$out/current.md" \
    --qualification-candidate "$out/candidate.md" --cases "$selection"
done
for role in current candidate; do
  stage "$role" matrix --matrix-role "$out/$role.md" --cases "$cases"
done
