# Accepted Specifier baseline

R1. Under the anchor and reader contract, publish only a validated complete edition. After success new reads see it. Earlier reads may finish on the old edition. Never expose partial contents.
R2. On validation or publication failure keep the previous edition current. Identify it, explain failure and allow correction and explicit retry with the same draft.
R3. Under the owner's decision discard unpublished material on close without a prompt. No automatic retry.

QS1. With a 1 MiB local report and a concurrent read on the supported workstation, time from Publish to visible progress or a terminal outcome must be at most one second. This measures feedback.

OC1. Given published A and valid draft B, hold a read of A across publication. After success a fresh read returns B. The held read returns a complete allowed edition.
OC2. With A current, inject validation failure and separately an inability to replace A. In each case a new read still returns A. Correct or retry without retyping. Close and reopen after failure and verify no draft appears.
