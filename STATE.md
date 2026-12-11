# STATE — Road_Designer, rendered from `state.json` by scripts/state.py; never edited by hand

next: builder (box) — T-041

## Claims

- T-040 zayd on task/T-040-warnings-custom-values-and-edition-label

## Review

none

## Awaiting approval (R93)

none

## BLOCKED

none

## Open blockers

- B-20261211-01 PR #62 leaves T-040 done-when 1 unmet: the clothoïde and dévers warnings do not name preset_label(cfg.road_category), and the diff rewrites §20.2 to drop them — need: builder: zayd, on T-040 (PR #62), make the § 18 clothoïde and dévers warnings name preset_label(cfg.road_category) as done-when 1 states, REFT presets reading as before, and restore §20.2 in docs/INVARIANTS.md and CLAUDE.md
- B-20261211-02 T-040 done-when 1 corrected by the steward: the § 18 warnings name no category and stay unchanged, so PR #62's diff meets it as it stands — need: builder: zayd, on T-040 (PR #62), reclaim the row, re-finish PR #62 against the corrected done-when 1 keeping the § 18 warnings and the §20.2 edit, and clear B-20261211-01, whose need the steward's edit of done-when 1 superseded
