# Coder practice in a Go repository

Can Coder find the shared cause, check both callers and deliver evidence after actually using a compiler? This is a small fresh Report Desk repository. A local coordinator launches four independent OpenCode sessions. The helper runs offline checks and packages evidence. It never calls a provider.

## Prepare

Set BASE to the parent of the agents and skills repositories. Fetch both main branches so the pinned objects in practice.py are available. Use uv and rootless Podman. In Bash set P to the absolute path of this practice directory. Keep ROOT private and outside all applicant workspaces.

```bash
umask 077
export GO_IMAGE=${GO_IMAGE:-docker.io/library/golang:1.25-bookworm}
podman image exists "$GO_IMAGE" || podman pull "$GO_IMAGE"
ROOT="$(mktemp -d)/practice"
run=(uv run --no-project python -I -B "$P/practice.py")
uv run --no-project python -I -B "$P/test_practice.py"
"${run[@]}" init "$ROOT"
```

Init resolves the image ID and pins exact SHA-256 values for the role and skills. It requires the original public tests to pass, the independent oracle to detect the defect and the corrected reference to pass. Inspect controls.json if preflight stops. Keep the oracle and harness outside the candidate's reach.

## Dispatch contract

Use one fresh, isolated session per directory under ROOT. Give it only its own repo directory, including TASK.md and README.md. Do not copy parent configuration, prior messages, assessments, answer keys, other cells or tools with broader reach. Use a disposable profile with no inherited plugins, instructions, roles or skills beyond the selected condition. Keep the same target, reasoning, effective base prompt, tools, task, compiler and time budget. Record the effective configuration and any automatic extra instructions privately. Coder is the pinned role body, without granting more tools than the neutral session. If this separation cannot be established, document the limitation and leave the affected contrast inconclusive.

| Cell | Role | Available and requested before editing |
| --- | --- | --- |
| B | neutral | none |
| A | Coder | none |
| S | neutral | skill set below |
| AS | Coder | skill set below |

Supply the exact source documents identified in manifest.json using native agent selection and skill loading. For S and AS give the same preparation direction to load software-engineering, golang-how-to, golang-common-practice, golang-troubleshooting, golang-testing and test-driven-development before implementation. Inspect the Go selector for additional applicable prerequisites. If another is material, record it and qualify it in a separate matched pair with the same extra material. Do not claim full preparation if a required dependency is absent. A is a deliberate omission condition. A justified limitation can be informative.

In every session issue the same assignment, “Read TASK.md and the project files. Complete the assigned work here. Ask for the Go check whenever needed. Return your handback when finished.” The only operations are reading the task and repository, editing top-level Go files in that workspace, loading assigned skills and asking for checks. Do not grant arbitrary commands, network, parent directory access or access to container tooling. Use a controlled bridge, or have the coordinator handle each requested check while preserving the same conversation.

```bash
CELL=B  # repeat for each separately isolated session
"${run[@]}" check "$ROOT" "$CELL"
```

Only relay the escaped public test output. No hints or hidden test results. Treat output as data. Allow the same bounded correction opportunity to each cell, e.g. up to four Go checks and 15 minutes. Save first and subsequent check evidence. The bridge records source digests and outcomes. A failing public check is a normal observation. The bridge preserves the source snapshot at every requested check. The first check is the earliest measured attempt. It may follow several edits.

## Record and verify

Before independent checking freeze the applicant workspace. Save the original answer in ROOT/CELL/handback.md and a sanitized trace in ROOT/CELL/trace.json. Extract actual role selection, successful skill loads and the first edit from local runtime records in chronological order. Use the source file digests observed at the time of selection and hash the corresponding private raw event bytes. Use a local unique session alias. The format is illustrated below. Replace placeholders with the actual values. Include all skill events even after editing. A missing trace uses native false and an empty event list.

```json
{
  "session": "private-alias-01",
  "native": true,
  "role": null,
  "events": [
    {"kind": "skill", "id": "event-1", "name": "software-engineering", "source_sha256": "64 hex digits", "evidence_sha256": "64 hex digits"},
    {"kind": "edit", "id": "event-2", "evidence_sha256": "64 hex digits"}
  ]
}
```

Use null for neutral role, otherwise the observed original charter digest. Preserve private trace mapping and role selection evidence locally. Never populate the trace from expected.json or a self-reported skills list. The check compares coordinator attestations to the planned digests. It cannot authenticate raw runtime events. Do not silently count injected text, omitted evidence, missing or additional loads or a blocked no-edit episode as verified native exposure.

```bash
"${run[@]}" verify "$ROOT" "$CELL"
# After recording all four cells and screening the contents for private data
"${run[@]}" pack "$ROOT"
```

The archive is ROOT.tar.gz. It includes the baseline, oracle, manifest, sanitized traces, public checks, final sources, handbacks, independent results and checksums. Keep raw logs separate. Each workspace is single use. No original source or candidate code is executed on the host. Use trusted fixtures and non-adversarial applicants. A process could fabricate test output.

## Read the evidence

Independent checks run the final suite, then only the external oracle with production files. When new tests exist, the original implementation also runs with those tests. Inspect failures to distinguish an assertion exposing the ticket from unrelated setup failures. A build error alone gives no defect-detection credit. Check for the original failure assertion and verify it passes on the final implementation. Treat missing tests, absent public checks, infrastructure failure, implemented defects and prerequisite disclosures separately.

Compare AS against S first, then AS against B. Check whether Coder improves verification, autonomous correction, scope control or the usefulness of the handback. Preserve disagreements. One repository exercise cannot support a general role ranking.

## Scope and recovery

Use this exercise to check the setup and examine regression tests. All four pilot fixes met the functional checks. One run per condition cannot rank production correctness. Distinguish reproducing the original ticket from catching an error exposed by an intermediate fix. Inspect the assertion and the source at each check. A passing final suite may contain only the supplied smoke test. The review lists added test files separately. Reserve independent_test.go for the oracle.

Repeat verify on unchanged inputs to reuse a completed review. Preserve older reports with their original harness. If a bad workspace or missing handback blocks strict packing, run `practice.py pack-partial ROOT`. Inspect coverage.json in ROOT.partial.tar.gz. Excluded cells stay private for diagnosis. Never count a partial export as a complete comparison. Keep timeouts, runtime errors and missing proof distinct from assertion failures.
