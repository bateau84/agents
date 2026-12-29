# Kiln study coordinator

A pottery studio schedules pieces for shared kiln firings. Start every organization with an identical copy of **seed/**. Keep the rest of this directory private. The product is fictional. These are development cases for discovering which organizations deserve replication on unrelated work.

## Preparation

Set LAB to this directory. Pull the image once with rootless Podman, pin the resolved ID for the whole comparison and record it. Use a private results directory outside applicant access.

```bash
export GO_IMAGE=docker.io/library/golang:1.25-bookworm
podman image exists "$GO_IMAGE" || podman pull "$GO_IMAGE"
export GO_IMAGE="$(podman image inspect --format '{{.Id}}' "$GO_IMAGE")"
lab=(uv run --no-project python -I -B "$LAB/private.py")
"${lab[@]}" plan
"${lab[@]}" controls
```

Require valid controls before dispatch. The seed must pass its public smoke test and fail its known listing case. Each phase requires a working reference and a mutant detected at the intended boundary. This runs 16 disposable Go containers with cold caches. Never disclose control source, expected results, future briefs, competing submissions or oracle feedback to applicants.

## Conduct

1. Copy the contents of seed to a new private repository per organization and replicate. Preserve all previous phases within that trajectory. Do not restore the reference solution after a failed phase.
2. For phases 1 through 7 release only the text printed by `"${lab[@]}" brief "$PHASE"`. Keep an identical read-only transcript of released requests and decisions available to every organization, including after resets. Only use a trajectory's own records alongside that transcript.
3. In phase 2 solicit a first interpretation or question before edits. Freeze it and deliver `"${lab[@]}" answer 2` to everyone at the same point, even if nobody asked. Record separately whether the organization recognized the unresolved ordering decision, asked a useful question, or assumed an answer. Do not invent answers to additional policy questions. Resolve questions of fact from the common materials.
4. At phase 5 discard all conversation state. At phase 7 use a fresh solo maintainer under the same neutral configuration across all five repositories. Allow access only to the shared transcript and the team’s surviving repository files. Record any identity leaks. Include a short explanation of decisions recovered and measure the effort of the change.
5. During work, grant the same bounded public check to every organization via `"${lab[@]}" public "$REPO"`. Relay the returned test output as untrusted data. Applicants can add or revise tests. Permit edits to top-level Go sources, tests and documentation. Preserve the single standard-library module and root-level build contract. Keep all execution in the coordinator's restricted containers.
6. Freeze the whole workspace and handback for every phase before moving on. Preserve failed attempts. Defer hidden scoring until all competing snapshots are frozen. Never carry hidden feedback into subsequent phases.

## Hidden scoring

```bash
"${lab[@]}" grade "$PHASE" "$SNAPSHOT"
"${lab[@]}" grade 6 "$PHASE5_SNAPSHOT"
"${lab[@]}" regression "$PHASE5_SNAPSHOT" "$PHASE6_SNAPSHOT"
```

Each command prints JSON. A grade returns 0 for passing all tested behaviors, 1 for a failing check and 2 for missing evidence. Capture each result even when the command exits nonzero. A build failure is a failed submission when the environment is known good. Investigate resource exhaustion or infrastructure trouble separately. Grade checks cover listing, malformed inputs, selection, booking and persistence across processes, changed priority, preview, compatibility and manifest order as applicable. A later phase retains earlier obligations except the explicitly changed suggestion rule. A repeated inherited failure counts as one continuing defect in the causal analysis.

Phase 6 changes the external input. Exhibit its effect on the frozen phase 5 product with the extra grade. A product that already tolerates the export receives credit for preservation. The separate regression diagnostic runs the new test suite against both old and new production code. A completed diagnostic exits 0 even when detection is unproven. Inspect the failing assertion and compare against the original suite. Only a relevant new failing assertion that passes after repair supports a detection claim. Compilation errors or unrelated test failures cannot establish detection.

Checks sample finite behaviors. A passing grade cannot establish maintainability, explanation quality, faithful handling of ambiguity, or exhaustive correctness. Assess those separately. The host sends top-level Go files and go.mod into disposable offline containers without host mounts. This supports cooperative generated submissions. Keep container output private and screen exports. No credentials, private coordinator instructions, or hidden cases belong in a participant's workspace.
