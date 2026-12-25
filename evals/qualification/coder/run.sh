#!/usr/bin/env bash
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
base=${BASE:-"$HOME/git/bateau84"}
agents="$base/agents"
skills="$base/skills"
role=5bb09a880f879d16674afba7ad99c64c1d2aecd2
framework=7fbfb4f1455d1ea5e2a0cc4b181f457c52b117b8
mode=${1:-plan}
stage=${2:-sample}
[[ $# -le 2 && $mode =~ ^(plan|live)$ && $stage =~ ^(all|personal|organization|sample)$ ]] ||
  { echo "Usage: run.sh plan|live [all|personal|organization|sample]" >&2; exit 2; }
work=$(mktemp -d "$base/.coder-tools-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$agents" show "$role:agents/coder.md" > "$work/coder.md"
git -C "$skills" archive "$framework" scripts skills/golang-common-practice skills/golang-testing skills/software-engineering | tar -x -C "$work"
py=(uv run --no-project python -I -B)
if [[ $stage == sample || $stage == all ]]; then
  panel=${PANEL:-guided}
  reps=${REPS:-1}
  [[ $reps =~ ^[123]$ ]] || exit 2
  "${py[@]}" "$here/prepare.py" "$work" "$panel" "$reps"
  echo "Go panel $panel, repetitions $reps"
fi
cmd=("${py[@]}" "$work/scripts/run_evals.py" --judge-circumstances)
parts=("$stage")
if [[ $stage == all ]]; then parts=(personal organization sample); fi
for part in "${parts[@]}"; do
  if [[ $part == sample ]]; then
    args=(--iterations "$reps" --matrix-role "$work/coder.md" --matrix-packet "$work/sample.json"
      --cases golang-common-practice:Coder-Report-Window --matrix-supplemental golang-testing)
    flag=--matrix-plan
  else
    args=(--iterations 1 --qualification-role "$work/coder.md" --qualification-packet "$here/$part.json" --cases development)
    flag=--qualification-plan
  fi
  echo "Planning $part"
  "${cmd[@]}" "${args[@]}" "$flag" | tee "$work/$part.plan.json"
  declare -a "${part}_args"
  declare -n dest="${part}_args"
  dest=("${args[@]}")
  unset -n dest
done
[[ $mode == live ]] || exit 0
: "${IMAGE:?Set the local immutable OpenCode image}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}"
live=(--engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium)
if [[ -n ${CATALOG:-} ]]; then live+=(--models-catalog "$(realpath -e "$CATALOG")"); fi
if [[ $stage == sample || $stage == all ]]; then
  export GO_IMAGE_ID
  GO_IMAGE_ID=$(podman image inspect --format '{{.Id}}' "${GO_IMAGE:-docker.io/library/golang:1.25-bookworm}")
  "${py[@]}" "$here/check.py" controls
fi
mkdir -p "$skills/.skill-evals"
out=$(mktemp -d "$skills/.skill-evals/coder-qualification-XXXXXXXX")
echo "Private run $out"
mkdir "$out/share"
cp "$work"/{coder.md,*.plan.json} "$out/share/"
if [[ -f "$work/panel.json" ]]; then
  cp "$work"/{panel,sample}.json "$out/share/"
fi
printf 'agents=%s\nskills=%s\ngo=%s\n' "$role" "$framework" "${GO_IMAGE_ID:-unused}" > "$out/share/revisions.txt"
bundle() {
  tar -C "$out/share" -czf "$out.tar.gz" .
  echo "Review before sharing $out.tar.gz"
}
trap 'bundle; rm -rf -- "$work"' EXIT
result=0
for part in "${parts[@]}"; do
  echo "Running $part"
  declare -n selected="${part}_args"
  rc=0
  "${cmd[@]}" "${selected[@]}" "${live[@]}" --artifact-dir "$out/$part" || rc=$?
  unset -n selected
  echo "$part exit=$rc" >> "$out/share/status.txt"
  if ! "${py[@]}" "$here/check.py" "$part" "$out"; then
    echo "$part incomplete. Keeping private jobs for recovery." >&2
    exit 2
  fi
  if (( rc > 1 )); then exit "$rc"; fi
  if (( rc == 1 )); then result=1; fi
done
exit "$result"
