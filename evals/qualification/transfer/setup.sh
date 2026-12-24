#!/usr/bin/env bash
# Usage: bash setup.sh /absolute/new/private/directory
set -euo pipefail
umask 077
: "${BASE:=$HOME/git/bateau84}"
job=${1:?provide a new absolute job directory}
[[ $job == /* && ! -e $job ]] || exit 2
mkdir -m 700 "$job"
mkdir "$job"/{work,results,logs}
add_input() {
  local repo=$1 path=$2 pin=$3 ref=$4
  if ! git -C "$BASE/$repo" cat-file -e "$pin^{commit}" 2>/dev/null; then
    git -C "$BASE/$repo" fetch origin "$ref"
  fi
  git -C "$BASE/$repo" -c core.hooksPath=/dev/null worktree add --detach "$job/work/$path" "$pin"
  printf '%s %s %s\n' "$repo" "$path" "$pin" >>"$job/revisions.txt"
}
add_input agents roles 5bb09a880f879d16674afba7ad99c64c1d2aecd2 main
add_input agents calibration b2bb3492ce70e57c79124866fde7212791d35da6 pull/65/head
add_input agents historical 84e1dcc040a56adf96cb15db4a1d7ea6d59c302b pull/66/head
add_input agents practice 591696f39911160c7018a6ea255b2fb2b2bdac0e pull/67/head
add_input skills baseline 7fbfb4f1455d1ea5e2a0cc4b181f457c52b117b8 main
add_input skills wrapper a28bcad4ca942907bd483ee7ea4c7e5e9c0e94f3 pull/102/head
add_input skills study 4a104beeecb60adf06618348da61ad58ac41c612 pull/103/head
add_input opencode-eval-runner runner f51f63db989b4735bb4c3b8c90e97231f63effea main
cat >"$job/paths.sh" <<'ENV'
export ROLE_ROOT="$JOB/work/roles"
export CODER_PACKET="$JOB/work/calibration/evals/qualification/coder/calibration.json"
export SKILLS_EVAL_RUNNER_ROOT="$JOB/work/runner"
export EVAL_ROOT="$JOB/work/wrapper"
export STUDY="$JOB/work/study/experiments/go-test-data"
export PRACTICE="$JOB/work/practice/evals/qualification/coder/practice"
export HISTORICAL="$JOB/work/historical/evals/qualification/coder"
ENV
echo "Inputs ready. Set JOB and source its paths.sh in the coordinating Bash session."
