# Kiln 03 on an unattended Linux server

**Historical protocol.** No live trials started. Keep the original registration and clock unchanged. Changes to the host boundary require new controls and separate registration. See the [next evaluation](../04/README.md).

The original design was to run four investigations concurrently, then compare the smallest supported combination against both existing approaches. No production changes. Keep the operation private and restartable. The [research protocol](https://github.com/nrkno/mats-opencode-setup/pull/112) specifies the decisions.

## What runs here

This branch supplies packets, a host integration interface, per-attempt metering, private graders, a handover test and a verified exporter. It does **not** supply an authenticated OpenCode installation or a universal provider driver. Use the site's supported interface. The trusted host must retain exclusive control of access and accounting. Read [the budget contract](BUDGET.md) before binding any provider.

| Queue | Initial assignments | Maximum attempts | What to compare |
|---|---:|---:|---|
| Organization | 2 builds and 2 handovers | 270 | Full professional route and a worker with an independent reviewer |
| Review | 16 | 240 | Current Reviewer and one instruction about tracing consequences and substantiating blockers |
| Go | 36 | 576 | No guidance, current guidance and a shorter candidate on test-only and repair work |
| Loom | 48 | 384 | Existing information, a plain comparison and the same information on demand |
| Sealed integration | 3 builds and 3 handovers | 405 | Frozen candidate and both original teams on a different product |

The 110 assignments allow 1,875 applicant attempts and 262 public checks. Private grading, control programs and host probes are separate from applicant checks. Charge live probes, judges, challenge sessions, retries and further experiments to the same 3,600-attempt limit. Record routine supervision overhead separately. Five elapsed days is a ceiling. Stop sooner on a supported decision.

## Separate host control from the experiment

Only a trusted outer driver may operate the authorized native provider, inspect sandbox policy, control Podman or own the ledger. Give the mutable research coordinator only its isolated experiment data and narrow job operations. Give each applicant only the rendered brief, approved guidance, current product snapshot and allowed tools. Never run model-generated commands on the host. Keep model-controlled executable files outside the trusted import path. No host home, credential material, provider exchanges, identity, sockets, environment dumps, arbitrary host commands or access to other sessions. No ad hoc credential checks or direct store access. An instruction, profile deny rule or self-authored note cannot serve as proof of confinement.

Use the existing host-owned, authenticated OpenCode route if it can enforce these limits. Prepare new experiments, role changes and plugins in disposable private copies. Keep privileged integration and admission decisions outside the mutable coordinator. Never import the old archived launcher's authentication or recovery code. If the approved route is missing, run independent offline analysis and controls, prepare candidates and export what can be verified. Do not replace an unavailable native run with synthetic evidence.

## Prepare privately

Use clean, detached, pinned sources. Set K03 to this directory, SKILLS to the matching [skills checkout](https://github.com/bateau84/skills/tree/2947e2ef3868278eb8dfa4481dda0ad778e9b41c/experiments/go-native-testing) and LAB to a fresh 0700 research directory outside all repos. Keep CONTROL on trusted local storage outside LAB. The following examples use Bash on the trusted side. Run a new preparation once. On restart check the existing registration, ledger, owned jobs and frozen revisions.

```bash
set -euo pipefail
umask 077
py=(uv run --no-project python -I -B)
k=("${py[@]}" "$K03/campaign.py")
g=("${py[@]}" "$SKILLS/experiments/go-native-testing/kiln03.py")
d=("${py[@]}" "$K03/cases/depot.py")
JOB="$LAB/job"
for t in "$K03"/test_*.py "$K03"/cases/test_*.py "$SKILLS"/experiments/go-native-testing/test_*.py; do
  "${py[@]}" "$t"
done
"${k[@]}" prepare "$JOB" "$SKILLS"
"${k[@]}" status "$JOB"
```

If the prior archive is available use `campaign.py reuse ARCHIVE EXTERNAL_SHA256 NEW_PRIVATE_DIRECTORY`. Read its data offline. Never execute its code. Revisit W2 and W4 and the five protected-file handbacks before interpreting new results. If unavailable mark that gap and use fresh packets. No first-study archive is needed.

From the trusted host, fetch the Go image if absent. Inspect the exact local image identity. Freeze every image and rerun the affected controls after any substitution. Pull approved native runtime images by the required digest where necessary. Reuse local images only after checking compatibility.

```bash
pod=(podman --remote=false)
tag=docker.io/library/golang:1.25-bookworm
"${pod[@]}" image exists "$tag" || "${pod[@]}" pull "$tag"
GO_IMAGE=$("${pod[@]}" image inspect --format '{{.Id}}' "$tag")
export GO_IMAGE
"${py[@]}" "$K03/preflight.py"
"${d[@]}" controls
"${g[@]}" controls
```

Keep the outputs and exit status. The preflight checks access to an inert sibling file, an environment marker, network isolation, and writes to the workspace and temporary directory. It looks for the host user name, host name and home path in the container's mount information, network configuration and environment. A pass applies only to that tool container. Qualify each independent lane and the native route separately.

### Prepare the tool image

The trusted launcher must call `guard.unpack(image, work)` before each `guard.sandbox(image, work)`. Both use the same pinned local image and the same fresh, private workspace. Use an absolute, canonical path in a dedicated host-owned directory with mode 0700. Neither path may contain host names. Keep credentials, control files, host launchers and model-selected mounts out of the workspace.

An ordinary overlay mount can expose the host user's storage path. The launcher exports a trusted image into the private parent of the workspace and runs the copy read-only. Allow about 850 MB for the Go image. Its environment must use explicit, single-line `KEY=value` assignments. On SELinux systems use an approved location with the [label required by Podman](https://docs.podman.io/en/latest/markdown/podman-run.1.html#rootfs). If the location is unsuitable, stop the affected lane. Leave host permissions and enforcement intact.

Lanes sharing a parent reuse one copy. A file lock serializes preparation and allows cleanup of interrupted exports. A metadata check detects changes to the copy between launches. Keep the directory and its seal under trusted host control. The graders use a temporary copy per process unless `KILN_ROOTS` points to a dedicated private directory. Keep the two repositories' `neutral.py` files identical. After the last container stops, retain any required work products and remove the disposable directory. If a copy is altered or incomplete, stop its users and prepare a fresh one.

## Bind the host

Use `dispatch.execute(job, control, adapter, phase="development")` from the pinned directory, with Path arguments. This API runs one queue per investigation. Use `phase="integration"` separately after freezing the candidate. Preserve the supervisor, driver and plan hashes outside LAB. Only the host makes the following bindings.

- `registration` is the trusted initial plan digest. `forbidden` lists additional private identifiers to exclude. Screen effective model inputs, tool results and any injected source links before dispatch. Preserve hashes of the original and anonymized text. Do not pass private fixture names, arm IDs, outcomes or host paths.
- `probe()` must check each property in `guard.REQUIRED` on the actual route. Use native sandbox inspection and inert controls for the coordinator and a nested applicant. Demonstrate that a synthetic host-only file and environment marker are inaccessible, the correct assignment is accessible, identity and credentials are absent, no other outbound route is available, child calls are counted and a stop cancels work. Test crash recovery and an interrupted send. Revalidate on a changed launch or restart. Never return constant success or use the unit-test driver live.
- `send_once(model, reasoning, rendered, receipt)` owns exactly one provider request with transparent retries disabled. The payload is the complete screened serialized native request. The private receipt stays at the host. Enforce the task and global deadlines, earlier host limits and LAB/STOP on every send. All retries, children and independent judges use new debits. On denial stop that route. No fallback to a different account, model or service. Keep unrelated analysis separate.
- `ready(row)` checks controls, pacing, stop state, packet and roster integrity and capacity. It can defer an unavailable lane. `run(row, packet, send)` opens one fresh anonymous session, enforces tools, edits, check limits and allowed files, and binds every provider attempt including children to `send(rendered)`. The model never receives the host adapter or invokes Python. Limit each build to 45 minutes and other assignments to 20 minutes within the global deadline. Respect lower host limits. Keep each returned answer before grading, reconcile and persist the outcome, then return delivered, stopped or unknown. A thrown exception leaves a claim for reconciliation. Preserve a final build snapshot even on exhaustion.
- `predecessor(id)` returns the private frozen build directory or None if unavailable. `fresh_directory(id)` supplies a new destination for a handover. `candidate_frozen()` verifies independent registration of the integrated revision before any block-two build is released. Keep hidden cases from authors, including during setup. See [case instructions](cases/README.md). Use only the quoted supplements from POLICIES.md for the simple team. The Kiln 03 brief, authority and check caps supersede the earlier common prompt.

Verify the native integration against the installed host in disposable trials, starting with a local stand-in. The tests exercise the interface with no live provider. The host may implement the equivalent contract natively if callbacks cannot be bound directly. Require evidence of the same controls and the same ledger. No in-process guard can isolate an unrestricted host shell.

## Run and preserve the evidence

Organization and Reviewer use [the casebook](cases/README.md). Go uses [the treatment protocol](https://github.com/bateau84/skills/blob/2947e2ef3868278eb8dfa4481dda0ad778e9b41c/experiments/go-native-testing/KILN03.md). Only block one of Go is in this plan. Loom uses [the protected-file trial](LOOM.md). All applicants use the same recorded model and reasoning. Workspaces expose no study material. Exclude hidden grading files, previous messages and other sessions. Give neutral cases no automatic guidance.

Use a single foreground owner under the existing host's session-independent supervision where available. Save exact versions, a private ledger, the next action and a verified partial export after each lane or decision. Checkpoint after every assignment. Keep operator STOP, deadline, backoff and bounded restart ownership. The previous watch.py reservation scheme is retired for this campaign. A restart must first reconcile charged attempts and active claims against the trusted records. Never delete or resubmit an existing claim. Record a missing answer or regrade the retained answer offline.

For probes, independent assessments and optional follow-ups register separate `JOB/additions/NAME/plan.json` containing a rows array with unique id, lane, attempts, checks and the task specification. Write its SHA-256 as the plan field in registration.json. Pin these before release. Use separate registered Gate rows with the original CONTROL. Describe any replacement and its predecessor. Keep protected allocations for the actual integration and maintenance work.

## Produce the transfer

Screen text into JOB/export. Require REPORT.md, LEDGER.md, outcomes.json, results/CHECKPOINT.json, results/budget.json from budget.py export, controls/access.json and controls/versions.json. For a denied route record the reason and offline disposition. Preserve original answers even without grades. Keep one entry per claimed ID, with status submitted, budget, stopped, infrastructure or incomplete and a nonempty evidence path or explanation. Include missing planned work in the report. Include the final product files, checks, exact case sources and reserve graders, anonymized attempt and tool traces, local patches without mail headers, dissent and reproduction instructions. Include an independent access decision reference where available. Never export a credential, machine identity, provider exchange, host store or raw log. Review the transfer independently.

Use the same Bash arrays as above. The host stages the screened budget snapshot. The packer checks registrations, claim and debit counts and hashes, then reopens the archive and verifies its manifest before publishing. It refuses overwrites. Use fresh names for partial exports and keep the last verified one.

```bash
"${k[@]}" pack "$JOB" "$LAB/kiln-03.tar.gz" --screened
sha256sum "$LAB/kiln-03.tar.gz"
```
