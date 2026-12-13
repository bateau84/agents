# Returned advisory handback

Caller transcription of the agent's final response. This is not a native host transcript.

## Framing

The proposal uses the end of a session as evidence that the work is finished. Your own examples contradict that assumption: a targeted test finishes within one session, while implementation often continues into another. Applying the same deletion rule to both would turn a routine handoff into loss of unfinished work.

Automatic cleanup is a reasonable goal. The flaw is the trigger. A session ending tells you that an agent stopped running; it does not establish that its outputs have been retained, its consumers have finished, or its work is no longer needed. Ownership establishes who may clean something up, not whether cleanup is timely.

The useful distinction is disposable scratch versus resumable work. Those lifetimes follow the directory's purpose and remaining dependencies.

## Reframing questions

- If work resumes tomorrow, what must still exist for the next agent to continue without reconstructing unfinished work?
- What observable event proves that a directory has fulfilled its purpose, independently of the session ending?
- When a targeted test finishes, have its required results been retained and has everyone relying on its temporary data finished using it?

## Leaning

I would replace the blanket session-end rule with cleanup based on completed purpose. The evidence is already sufficient: the proposed trigger fits one example's duration and conflicts with the other's explicit need to resume.

Treat the targeted test's temporary checkout as scratch. Remove it after the check finishes, required evidence is retained, and no consumer still needs it. Treat the implementation checkout as work. Preserve it across sessions until the owning work is resolved and its needed outputs are safely retained. Session end can prompt a review of these conditions; it cannot establish them.

Keep the owner, purpose, location, and cleanup condition in the existing task record or handback. Retained data should have a reason and a next action. For managed allocations, cleanup must follow the manager's lifecycle contract; creation and removal capabilities alone do not establish that contract.

The caller owns this policy decision and any cleanup. This advice requires no workspace allocation or mutation.

Skills used: None; the supplied brief was sufficient.
