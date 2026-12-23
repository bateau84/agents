#!/usr/bin/env bash
# Combine three separately versioned experiments without changing the checkout.
set -euo pipefail
umask 077
[[ $# == 4 && ( $1 == plan || $1 == live ) ]] || {
  echo 'Usage: suite.sh plan|live INPUT.tar.gz CODER_REV BUS_REV' >&2; exit 2
}
mode=$1
if [[ $mode == live ]]; then
  missing=()
  for name in IMAGE TARGET_MODEL JUDGE_MODEL; do
    if [[ -z ${!name:-} ]]; then missing+=("$name"); fi
  done
  if (( ${#missing[@]} )); then
    echo "Missing or empty live settings: ${missing[*]}. Export these in the calling shell." >&2
    echo "Use a full local Podman image ID (podman images --no-trunc) and provider/model IDs. No calls made." >&2
    exit 2
  fi
fi
input=$(realpath -e "$2")
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
base=${BASE:-"$HOME/git/bateau84"}
export AGENTS_ROOT=$(cd "${AGENTS_ROOT:-$base/agents}" && pwd)
export SKILLS_ROOT=$(cd "${SKILLS_ROOT:-$base/skills}" && pwd)
: "${AGENTS_ROOT:?}" "${SKILLS_ROOT:?}"
coder=$(git -C "$AGENTS_ROOT" rev-parse --verify --end-of-options "$3^{commit}")
bus=$(git -C "$AGENTS_ROOT" rev-parse --verify --end-of-options "$4^{commit}")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
c=evals/reference/report-desk/coder
b=evals/reference/bus-board
git -C "$AGENTS_ROOT" archive "$coder" "$c" | tar -x -C "$work"
git -C "$AGENTS_ROOT" archive "$bus" "$b" | tar -x -C "$work"

run_stage() {
  case "$1" in
    calibration) bash "$here/run.sh" "$2" "$input" ;;
    coder) bash "$work/$c/run.sh" "$2" "$input" ;;
    bus) bash "$work/$b/run.sh" "--$2" ;;
  esac
}
stages=(calibration coder bus)
for stage in "${stages[@]}"; do
  echo "Planning $stage"
  run_stage "$stage" plan
done
echo 'Maximum 8 new producer, 22 reader, 44 judge and 3 report calls. Planning uses zero.'
[[ $mode == live ]] || exit 0
root="$SKILLS_ROOT/.skill-evals"
mkdir -p "$root"
out=$(mktemp -d "$root/architecture-study-XXXXXXXX")
printf 'coder=%s\nbus=%s\n' "$coder" "$bus" > "$out/status.txt"
echo "Suite directory $out"
pids=()
for stage in "${stages[@]}"; do
  run_stage "$stage" live 2>&1 | tee "$work/$stage.log" | sed -u "s/^/[$stage] /" &
  pids+=("$!")
done
result=0
for i in "${!stages[@]}"; do
  stage=${stages[i]}
  rc=0
  wait "${pids[i]}" || rc=$?
  printf '%s=%s\n' "$stage" "$rc" >> "$out/status.txt"
  archive=$(sed -n 's/^Review before sharing //p' "$work/$stage.log" | tail -1)
  case "$stage" in
    calibration) prefix=boundary-calibration ;;
    coder) prefix=coder ;;
    bus) prefix=bus-board ;;
  esac
  if [[ "$archive" == "$root/$prefix-"????????.tar.gz && -f "$archive" && ! -L "$archive" ]] &&
     tar -tzf "$archive" >/dev/null; then
    cp -- "$archive" "$out/$stage.tar.gz"
  else
    echo "Missing $stage bundle" | tee -a "$out/status.txt" >&2
    rc=2
  fi
  if (( rc > result )); then result=$rc; fi
done
tar -C "$out" -czf "$out.tar.gz" .
echo "Review before sharing $out.tar.gz"
exit "$result"
