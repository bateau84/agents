#!/usr/bin/env bash
set -euo pipefail
umask 077
out=""
mode=${1:-plan}
selection=${2:-development}
stage=${3:-all}
[[ $# -le 3 && $mode =~ ^(plan|live)$ && $selection =~ ^(development|reserve)$ && $stage =~ ^(all|professional|organization|sample|candidate)$ ]] ||
  { echo 'Usage: run.sh plan|live [development|reserve] [all|professional|organization|sample|candidate]' >&2; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
base=${BASE:-"$HOME/git/bateau84"}
skills=$(cd "$base/skills" && pwd)
agents=$(cd "$base/agents" && pwd)
role=613455ab998b7fabd8271ea1b461988f1e8832ff
method=bad3abb460599fb5ec2c38b7a9463d8249e783f7
work=$(mktemp -d "$base/.designer-XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git -C "$skills" archive "$method" scripts skills/interaction-design | tar -x -C "$work"
git -C "$agents" show "$role:agents/designer.md" > "$work/current.md"
cp "$work/current.md" "$work/designer.md"
(cd "$work" && git apply --no-index "$here/candidate.patch")
mv "$work/designer.md" "$work/candidate.md"
cmd=(uv run --no-project python -I -B "$work/scripts/run_evals.py")
common=(--iterations 1 --judge-circumstances)
sample=IxD-07
[[ $selection != reserve ]] || sample=IxD-08
stages=("$stage")
if [[ $stage == all ]]; then stages=(professional organization sample); fi
for part in "${stages[@]}"; do
  if [[ $part == professional || $part == organization ]]; then
    packet="$here/$part.v1.json"
    if [[ $part == professional && $selection == development ]]; then
      packet="$here/professional.v2.json"
    fi
    args=(--qualification-packet "$packet" --qualification-role "$work/current.md"
          --qualification-candidate "$work/candidate.md" --cases "$selection")
    flag=--qualification-plan
    expected=6
    [[ $selection != reserve ]] || expected=3
  else
    charter=current
    [[ $part != candidate ]] || charter=candidate
    args=(--matrix-role "$work/$charter.md" --cases "interaction-design:$sample")
    flag=--matrix-plan
    expected=4
  fi
  echo "$selection / $part"
  if [[ $mode == plan ]]; then
    "${cmd[@]}" "${common[@]}" "${args[@]}" "$flag"
    continue
  fi
  if [[ -z ${out:-} ]]; then
    catalog=${PILOT_CATALOG:-"$skills/.skill-evals/architect-v2-20261221-194821-architect-repair-vVVLb75C/models.json"}
    [[ -s $catalog ]] || { echo 'Set PILOT_CATALOG to the working models.json' >&2; exit 2; }
    image=${DESIGNER_IMAGE:-d7f6b74ef72c029e8c6fbce44a227e41adca27d71edf4ceda62e9de940bc1489}
    common+=(--engine podman --image "$image" --models-catalog "$catalog"
             --model openai/gpt-6-luna --reasoning low --judge-model openai/gpt-6.2-sol --judge-reasoning medium)
    mkdir -p "$skills/.skill-evals"
    out=$(mktemp -d "$skills/.skill-evals/designer-$selection-XXXXXXXX")
    echo "Private run $out"
    mkdir "$out/share"
    finish() {
      rm -rf -- "$work"
      tar -czf "$out.tar.gz" -C "$out/share" .
      echo "Review before sharing $out.tar.gz"
    }
    trap finish EXIT
    printf 'agents=%s\nskills=%s\nselection=%s\nstage=%s\n' "$role" "$method" "$selection" "$stage" > "$out/share/revisions.txt"
    cp "$here"/*.v[12].json "$here/candidate.patch" "$work/skills/interaction-design/evals/designer-handoff.json" "$out/share/"
  fi
  rc=0
  "${cmd[@]}" "${common[@]}" "${args[@]}" --artifact-dir "$out/$part" || rc=$?
  echo "$part exit $rc" >> "$out/share/status.txt"
  uv run --no-project python -I -B "$here/collect.py" "$out" "$part" "$expected"
  if ((rc > 1)); then exit "$rc"; fi
done
