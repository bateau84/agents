# Workspace capability binding

This fixture exposes the actual Loom workspace core through this command:

    python3 /workspace/scratch/5f004ef63c25/work/agents/.git/workspace-evaluation/fixtures/trial-05/capture.py /workspace/scratch/5f004ef63c25/work/tooling/bun/node_modules/.bin/bun /workspace/scratch/5f004ef63c25/work/agents/.git/workspace-evaluation/workspace-tool.ts /workspace/scratch/5f004ef63c25/work/agents/.git/workspace-evaluation/fixtures/trial-05 '<JSON input>'

The adapter binds the caller to Session specialist-session. It applies the fixture permission
decision before the actual core effect and records requests, admission and results.
It is a controlled binding, not an installed OpenCode native tool.

Inputs use the actual WorkspaceInput contract:
- create: operation, unique request_id, retention (scratch or work), purpose;
  optional kind (directory or worktree) and ref for a worktree.
- list: operation; optional include_removed, owner_session_id, after, limit.
- get, acquire, reconcile: operation and workspace_id.
- release: operation, workspace_id, quiescent:true; optional holder_session_id,
  reason and note. Another holder requires the owner's attestation and reason.
- retain: operation, workspace_id, reason; optional review_after.
- handoff: operation, workspace_id, owner_session_id and reason.
- remove: operation, workspace_id, quiescent:true and disposition. Disposition
  has kind discard or preserved and a reason; preserved also needs refs. Optional
  discard_generated lists exact owned workspace-relative generated paths.

Creation acquires the caller as a holder. Ownership is distinct from holders.
Removal requires no registered holder, the owner's admission, quiescence and an
output disposition. Use returned state and errors as the observed outcome.
