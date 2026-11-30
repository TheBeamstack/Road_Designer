# STATE — Road_Designer, rendered from `state.json` by scripts/state.py; never edited by hand

next: builder (any) — T-018

## Claims

none

## Review

- T-017 PR #35 by zayd — reviewer (any): PR #35

## Awaiting approval (R93)

none

## BLOCKED

none

## Open blockers

- B-20261130-02 PR #35 vitest 4 fails the .tsx suites when the checkout path contains .git/, so agent_merge's gate is red — need: builder: zayd make bash scripts/verify.sh pass for T-017 from a checkout under a .git/ directory (agent_merge.py runs it in .git/agent-gate/), then finish T-017 --continue
