#!/usr/bin/env bash
# One bounded run. No retries, provider changes or silent repeats.
set -euo pipefail
umask 077
export TZ=Europe/Oslo
case "${PANELS-guided control}" in
  "guided control") panels=(guided control) ;;
  guided|control) panels=("$PANELS") ;;
  *) echo "Select guided, control, or both in that order." >&2; exit 2 ;;
esac
here=$(cd "$(dirname "$0")" && pwd)
export BASE=${BASE:-"$HOME/git/bateau84"}
source_root=$(realpath -e "$BASE")
export REPS=3
end=$(date -d '2026-12-25 10:00:00' +%s)
remaining() { echo $((end - $(date +%s))); }
(( $(remaining) > 1800 )) || { echo 'Too late to start.' >&2; exit 2; }
: "${IMAGE:?}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}" "${CATALOG:?}"
test -s "$CATALOG"
podman image exists "$IMAGE"
export GO_IMAGE
GO_IMAGE=$(podman image inspect --format '{{.Id}}' "${GO_IMAGE:-docker.io/library/golang:1.25-bookworm}")
parent="${XDG_STATE_HOME:-$HOME/.local/state}/idea/coder-evals"
mkdir -p "$parent"
exec 9>"$parent/coder-night.lock"
flock -n 9 || { echo 'Night job already active.' >&2; exit 2; }
job=$(mktemp -d "$parent/coder-night-XXXXXXXX")
echo "Night directory $job"
mkdir "$job/export"
date --iso-8601=seconds > "$job/export/status.txt"
finish() {
  date --iso-8601=seconds >> "$job/export/status.txt"
  tar -C "$job/export" -czf "$job.tar.gz" .
  echo "Review before sharing $job.tar.gz"
}
trap finish EXIT
# Keep the private jobs, script snapshot and clean detached inputs for inspection.
export BASE="$job/workspace"
mkdir "$BASE" "$job/tmp"
export TMPDIR="$job/tmp"
export SKILLS_ROOT="$BASE/skills" AGENTS_ROOT="$BASE/agents"
export SKILLS_EVAL_RUNNER_ROOT="$BASE/opencode-eval-runner"
for repo in agents skills opencode-eval-runner; do
  case "$repo" in
    agents) pin=5bb09a880f879d16674afba7ad99c64c1d2aecd2 ;;
    skills) pin=7fbfb4f1455d1ea5e2a0cc4b181f457c52b117b8 ;;
    opencode-eval-runner) pin=f51f63db989b4735bb4c3b8c90e97231f63effea ;;
  esac
  git -C "$source_root/$repo" -c core.hooksPath=/dev/null worktree add --detach "$BASE/$repo" "$pin"
  echo "$repo $pin" >> "$job/export/status.txt"
done
mkdir "$job/harness"
cp -r "$here"/{check.py,prepare.py,test_check.py,run.sh,overnight.sh,sample} "$job/harness/"
here="$job/harness"
cd "$here"
sha256sum *.sh *.py sample/case.json sample/oracle_test.go sample/testdata/*.txt > "$job/export/harness.sha256"
uv run --no-project python -I -B "$here/test_check.py"
for panel in "${panels[@]}"; do
  PANEL=$panel bash "$here/run.sh" plan sample > "$job/$panel.plan"
done
for panel in "${panels[@]}"; do
  left=$(remaining)
  if (( left <= 1800 )); then echo "$panel deferred for deadline" >> "$job/export/status.txt"; exit 2; fi
  rc=0
  echo "Starting $panel at $(date --iso-8601=seconds)"
  PANEL=$panel timeout -k 30s "$((left - 600))s" bash "$here/run.sh" live sample > "$job/$panel.log" 2>&1 || rc=$?
  echo "$panel exit=$rc" >> "$job/export/status.txt"
  path=$(sed -n 's/^Private run //p' "$job/$panel.log" | head -1)
  if [[ $path == "$SKILLS_ROOT/.skill-evals"/coder-qualification-???????? && -d "$path/share" ]]; then
    cp -r "$path/share" "$job/export/$panel"
  fi
  if (( rc > 1 )) || [[ ! -s "$job/export/$panel/sample/observations.md" ]]; then
    echo "Stopped. Inspect $job/$panel.log" >&2
    exit 2
  fi
done
