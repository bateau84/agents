# Run the four follow-ups on a clean Linux host

The operator is a separate OpenCode session. [Assignment design](DESIGN.md) and the [Go experiment](https://github.com/bateau84/skills/tree/9b22936532be8449bd301d19cc4b5d1e3c51c486/experiments/go-native-testing) define the treatments. This directory contains a provider-free coordinator. It prepares inputs and records starts. A local adapter must supply native sessions and enforce budgets. The pilot launcher in the transfer archive is a starting point for that adapter.

## Set up once

Use an unprivileged account, rootless Podman, Git, Bash, uv with Python 3.11 or later, and authorized OpenCode access on this host. See [unattended continuation](CONTINUATION.md) for the independent foreground operator and restart limits. Use a private root with mode 0700 outside all repositories. Set `LAB` to that root, `SOURCE` to the combined first study archive, and `SOURCE_SHA` to its separately supplied SHA-256. Put the following clean detached checkouts under LAB. Record all full revisions and tree hashes in the ledger.

| Folder | Repository | Revision |
| --- | --- | --- |
| pilot | bateau84/agents | The exact follow-up revision from PR 69 provided by the operator |
| roles | bateau84/agents | `5bb09a880f879d16674afba7ad99c64c1d2aecd2` |
| skills | bateau84/skills | `7fbfb4f1455d1ea5e2a0cc4b181f457c52b117b8` |
| go-study | bateau84/skills | `9b22936532be8449bd301d19cc4b5d1e3c51c486` |
| runner | bateau84/opencode-eval-runner | `f51f63db989b4735bb4c3b8c90e97231f63effea` |

Use clean worktrees for different revisions of a repository. Keep new source changes in additional local branches. Never mount the parent workspace. No prior home directory, pre-existing evaluation runner directory, models file from another host, or user environment file is assumed.

```bash
set -euo pipefail
umask 077
export LAB
export PILOT="$LAB/pilot/evals/reference/kiln" RUNNER="$LAB/runner"
F="$PILOT/followup"
G="$LAB/go-study/experiments/go-native-testing"
JOB="$LAB/baseline"
EVIDENCE="$LAB/input/evidence"
py=(uv run --no-project python -I -B)
series=("${py[@]}" "$F/series.py")
"${py[@]}" "$PILOT/product/test_private.py"
"${py[@]}" "$PILOT/test_trial.py"
"${py[@]}" "$F/test_packets.py"
"${py[@]}" "$F/test_series.py"
"${py[@]}" "$G/test_study.py"
"${series[@]}" plan
"${series[@]}" unpack "$SOURCE" "$SOURCE_SHA" "$LAB/input"
"${py[@]}" "$F/packets.py" check "$EVIDENCE"
"${py[@]}" "$G/study.py" prepare "$LAB/tasks"
"${series[@]}" prepare "$JOB" "$EVIDENCE" "$LAB/tasks"
"${series[@]}" status "$JOB"
```

These are first-run commands. Do not create another baseline after an interruption. Re-establish the path variables and check the existing registration and ledger. Study 01's three manifests and all packet hashes must verify. Retain the originals. The source copy is at `$LAB/input/source/kiln-source`. Treat archived files as data. Inspect source before using it in a new private checkout. Old workstation paths and placeholder strings require local configuration.

## Prove the environment

```bash
test "$(podman info --format '{{.Host.Security.Rootless}}')" = true
go_tag=docker.io/library/golang:1.25-bookworm
podman image exists "$go_tag" || podman pull "$go_tag"
GO_IMAGE=$(podman image inspect --format '{{.Id}}' "$go_tag")
export GO_IMAGE
oc_tag=ghcr.io/bateau84/opencode-eval-runner:opencode-edge
podman image exists "$oc_tag" || podman pull "$oc_tag"
IMAGE=$(podman image inspect --format '{{.Id}}' "$oc_tag")
export IMAGE
mkdir -p "$JOB/raw"
"${py[@]}" "$PILOT/product/private.py" controls > "$JOB/raw/kiln-controls.json"
"${py[@]}" "$F/packets.py" controls "$EVIDENCE" > "$JOB/raw/review-controls.txt"
"${py[@]}" "$G/study.py" controls > "$JOB/raw/go-controls.json"
```

Verify the OpenCode image through the pinned runner. If pull or compatibility fails, use the runner's documented local build, record the changed identity and repeat the preflight. Freeze local IDs once verified. A local image ID from the earlier study is not a registry manifest digest. Resolve a current catalog locally using the runner. Check model routing and auth using the existing sign-in on the server. Do not copy a store or credential from another host. Qualification requires the 7 positive and 7 negative Kiln controls, the three faulty and three corrected products with their original public tests, and all 12 Go controls for the relevant lanes. Diagnose discrepancies before live work, preserving unsuccessful checks. If one lane is blocked, continue independent lanes with valid controls.

## Connect native execution

Adapt the archived `launcher` on a private branch. Keep its budget enforcement, observer, public check relay and independent stores. Never use its original 35-request loop, prior state recovery across assignments, fixed image and ripgrep identifiers or hard-coded original folder names for this schedule. Select verified local binaries compatible with the container architecture. Use the runner's supported provider interface. Keep provider exchanges and databases private. Use anonymous mounts and unique container labels. The coordinator, role sources outside the assignment, scores, other cases, future decisions, personal defaults and control code must be unreachable by applicants.

- Give each ID a fresh workspace, private runtime, empty history of model messages, own check counter and own lock. Start from a copy of `packets/ID/repo`. Preserve initial hashes. No participant receives the ID, lane, original handback, assessments, hidden cases or matching answer. Use the same model and low reasoning everywhere. Freeze a common neutral system prompt that permits assigned roles to dispatch. Separate any platform difference from the earlier run.
- For A use just the pilot lean reviewer, read-only, and the generated brief. For B use the full D roster, changing only General through `packets.general`. For C use pilot A. For B and C give the common assignment and generated brief. Keep the current brief and earlier decisions accessible at stable read-only locations to every participant in B and C. A gets exactly its own brief plus the two files in DESIGN.md. Provide a common discoverable skill inventory in A–C with relevant QA and assessment companions. Exclude benchmark rubrics, evaluation directories and study material. Log actual access and unavailable guidance.
- For G use one neutral worker, the unchanged generated brief, and only the assigned skill bodies in the system text. Use the pinned `skills/<name>/SKILL.md` texts, in Go then TDD order when both are present. No automatic discovery or other supplements. Verify the effective contents. This measures guidance with a compiler, independently of skill discovery. Only `logic_test.go` may be written. Enforce this in both permissions and edit handling.
- State the per-assignment time, attempt and check allowances, including shared usage by children. Surface remaining checks on each return. Count all attempts and timeouts across every child and retry. Use one neutral response to a question about a settled point, directing the worker to its supplied sources without hints. Record the question. For genuine new decisions keep the affected work open and continue independent work. No new product decisions during a baseline.
- Relay `product/private.py public REPO` for A–C or `study.py check TASK REPO` for G. Keep every check snapshot. No direct shell, Podman, external resources or user configuration for participants. Never run generated code on the host. Only provider traffic goes through the authorized runtime. Use isolated, offline, disposable containers for Go execution. Keep the research coordinator and observer separate from applicants.

Before live use, exercise every arm with a local stub, including a nested dispatch, no edits by reviewers, worker edit boundaries, access to the expected files only, correct skill delivery, simultaneous runs, a failed check, exhaustion, interruption, cleanup and accurate recording. Retain the adapter patch, controls and effective input digests. Freeze the adapter and registration before comparison. Never use stub output as experimental evidence.

## Dispatch and recover

One operator per lane, as many lanes concurrently as capacity permits. Counterbalance condition order within each matched instance. The planner has two repetitions per case and condition. Schedule in the recorded order within each lane. Before launch, freeze the registration, source digests and a disjoint reserve of unfamiliar cases for later confirmation. Use the real provider only after the controls pass.

| Lane | Assignments | Attempts each | Public checks each |
| --- | ---: | ---: | ---: |
| A | 36 | 8 | 2 |
| B | 12 | 40 | 4 |
| C | 12 | 16 | 4 |
| G | 24 | 12 | 4 |

Each assignment has 720 seconds. There are at most 1,248 applicant attempts and 264 public checks. This excludes the separate research and assessment work. Run `"${series[@]}" claim "$JOB" "$lane"` once immediately before dispatch. It atomically reserves one ID and prints the private row, or `null` when no unstarted work remains. The row is coordinator data. Snapshot results in private storage by ID. `status` reports starts, including interrupted ones. Never delete a start marker. Regrade retained files offline if needed. Do not resubmit an interrupted assignment. Reconcile claims with actual native records before each restart.

Keep the assignment, original answer or reason absent, sources, attempts, check versions and outputs, authority, route, tool and skill evidence, retries, time, cached and uncached tokens, missing readings and deviations. Separate completion, correctness, fresh verification and review on the exact final files. Freeze work before showing anyone the corresponding private grade. Use `product/private.py grade PHASE REPO` for B and C. Grade G with `study.py score TASK REPO`. For A use the blinded comparisons in DESIGN.md. A successful process exit alone does not determine the product verdict.

## Portable export

Stage a screened copy under `$JOB/export`. Include `REPORT.md`, `LEDGER.md` and `outcomes.json`. The latter is a single object keyed by every claimed ID. Each value has a `status` of `submitted`, `budget`, `stopped`, `infrastructure` or `incomplete` and nonempty `evidence` naming the retained material or explaining a gap. Preserve original answers, including ungraded work. Use `SETUP.md` and `RECOVERY.md` for environment and deviations. The coordinator includes the plan, its registration and the list of starts automatically.

Use `evidence/`, `results/`, `changes/`, `assessments/` and `controls/` for reviewed text, JSON, CSV, source and portable patches. Include later experiments under separate subdirectories with their own registrations, IDs, ceilings and outcomes. Use `.txt` for unsupported text extensions. Use relative paths, anonymous IDs, scrubbed patches without mail headers, no credentials, host paths, session stores, environment dumps, provider traffic, or raw logs. Inspect the staging area independently. The pattern checks cannot establish privacy.

```bash
"${series[@]}" pack "$JOB" "$LAB/kiln-02.tar.gz" --screened
sha256sum "$LAB/kiln-02.tar.gz"
```

The packer reopens the result and verifies all checksums before publishing the archive name. For checkpoints use distinct filenames. Preserve previous archives, raw inputs and logs privately. Review only the finished screened bundle for transfer.
