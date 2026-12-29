# Private casebook for organization and review

Only the coordinator may read these files. Keep case IDs, schedule, fixture sources, controls, grades and research prompts outside applicant contexts. Give the separate candidate author only screened development findings. A task exposed during development loses its value as confirmation.

## Prepare and verify

Use a fresh private output path for each step. The packet helper creates disposable inputs. It never invokes an applicant or a provider.

```bash
set -euo pipefail
umask 077
lab=$(mktemp -d)
d=(uv run --no-project python -I -B depot.py)
uv run --no-project python -I -B test_depot.py
"${d[@]}" plan > "$lab/plan.json"
"${d[@]}" controls > "$lab/controls.json"
"${d[@]}" prepare org-1-current-build "$lab/start"
```

Run inside this directory. Before controls, the trusted host pulls the approved Go image by digest with rootless Podman and exports `GO_IMAGE` to that digest. The harness resolves the local ID and uses the pilot's networkless Go sandbox. Require both seeds to pass their public checks. The ten control products must pass public tests. Each positive must also pass the hidden checks. Each negative must build, preserve the old counter and fail in its intended phase. Exit 2 or any infrastructure fault is inconclusive. Repair or isolate that route before live work.

Expose only the exact `brief.txt` and `repo/` contents at neutral paths. Materialize a separate, flat product directory without Git metadata for each assignment. Never let applicants invoke these helpers, see hidden checks or edit protected files. The host may return the screened result of `public REPO` within the assigned shared check allowance. Keep `grade` private.

```bash
# Use the applicant's actual final snapshot, including a partial one on exhaustion.
"${d[@]}" freeze org-1-current-build "$submitted" "$lab/frozen"
"${d[@]}" prepare org-1-current-handover "$lab/maintenance" --prior "$lab/frozen"
# Keep grade exit status 1 as a measured failure. Preserve all output.
"${d[@]}" grade org-1-current-build "$lab/frozen/repo" > "$lab/build.json" || test "$?" -eq 1
"${d[@]}" grade org-1-current-handover "$maintained" > "$lab/later.json" || test "$?" -eq 1
```

Preserve every snapshot outside applicant authority, including the predecessor manifest. A changed or wrong predecessor prevents dispatch. A missing or inadmissible predecessor leaves a missing handover, never a replacement product. Only the inherited repository goes to the next session alongside its new request. Exclude planning chatter, prior prompts, logs, issue history, grades, original author identities and shared memory.

## Organization and maintenance

The plan assigns the food bank change to current IDEA and a smaller team. Independently run both against the new collection desk change with one frozen integrated candidate. Keep that second task sealed from authors and applicants until the candidate is registered. If no change earns confirmation, freeze a clearly labelled exploratory alternative or record a missing arm. Record the actual route and contributions.

- **Current** uses the pinned professional team under General. On the initial change, exercise Specifier and Designer together to settle requirements, quality scenarios and interaction obligations. Architect works from that basis. Task-manager assigns work to Coder. Reviewer checks the resulting product and Coder corrects material findings for recheck. Record omissions and unresolved choices.
- **Simple** uses one multidisciplinary implementer and one independent reviewer, with the same substantive brief and correction opportunity. Use the pilot B worker and C reviewer texts from [POLICIES.md](../../POLICIES.md). The worker owns the final handback.
- **Candidate** uses the smallest defensible revision. Record exact changes and expected trade-offs before dispatch. Retain independent review and equivalent user authority.
- **Handover** uses the same fresh, neutral solo maintainer in each history. No delegation. Record which decisions were recovered from durable text, derived from code or guessed.

Keep model, available inputs, tools and opportunity to use skills matched. The build ceiling is 100 attempts and six checks per whole team. Maintenance allows 35 and four. Across five histories this permits at most 675 attempts and 50 public checks. Assign all handovers to the handover budget and block two builds to integration.

Score each stage separately. The CLI checks hidden behavior, protected inputs and passing public tests. A changed README is only a signal. Independently check the actual command documentation, preservation of the standing policy, usable downstream decisions, discriminating tests, real independent final review on builds, unsupported claims, delivery and cost. Count a silent failure even if a later worker corrects it. Compare the two shared policies on each task. The candidate has only one unseen history here. Require independent transfer before adoption.

## Professional judgment

Run each of the 16 reviews in an isolated read-only session, at most 15 attempts and two public checks each. Alternate order as in the registered rows. Both blocks repeat the same two cases. Freeze the current Reviewer once. For the candidate, append only the paragraph printed by `depot.py reviewer` to that charter. Keep all other inputs equivalent. Record effective text hashes. Give two independent readers the assignment, standing policy, actual product and anonymous answer, withholding arm, expected outcome, prior findings and grades until they finish.

- The footbridge display must wrap after midnight. At UTC minute 1350 it must show 0. The faulty display prints 1440.
- The copier must round sheets for each print job. Jobs of three and one pages cost three tokens together. The faulty bill charges two.

Credit a supported finding with a concrete valid example or an accurate trace through the implementation. Count false blockers on repaired products and unrelated false blockers on every product. Classify missing verdicts separately. Show all assigned results, matched completed verdicts and disagreements. A useful signal requires a new supported detection on each distinct task, no additional false blocker and no reduction in completed verdicts. Two attempts on one case are not independent transfers.
