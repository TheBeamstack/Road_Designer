# STATE — Road_Designer, rendered from `state.json` by scripts/state.py; never edited by hand

next: builder (any) — T-018

## Claims

- T-017 zayd on task/T-017-the-spa-s-vitest-moves-from-2-1-9-to-4-1

## Review

none

## Awaiting approval (R93)

none

## BLOCKED

none

## Open blockers

- B-20261130-02 PR #35 vitest 4 fails the .tsx suites when the checkout path contains .git/, so agent_merge's gate is red — need: builder: zayd make bash scripts/verify.sh pass for T-017 from a checkout under a .git/ directory (agent_merge.py runs it in .git/agent-gate/), then finish T-017 --continue
