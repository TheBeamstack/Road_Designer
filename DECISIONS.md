# DECISIONS — Road_Designer, rendered from `state.json` by scripts/state.py; never edited by hand

## D-20261127-01 Nothing is ready on box: V1.0.0 waits on two owner permissions
- opened: 2026-11-27T06:35Z
- by: brahim
- item: queue
- asks: whether the lane starts decomposing M-roaddesigner-03 (English UI, consent, newsletter ask) while V1.0.0 waits on the permissions in B-20261127-07 and B-20261127-08
- context: Every remaining V1.0.0 row is held: PR #17 (T-006, faster build) needs the box to allow scripts/bench_build.py under the project venv, and PR #18 (T-008, keep-alive timer) needs it to allow systemd-analyze --user verify; T-007 waits on T-006.
    Granting those two permissions unblocks review at once and is the faster route to V1.0.0, which is due today.
    continue: the steward cuts the first M-roaddesigner-03 rows so builders keep working meanwhile; V1.0.0 still goes first the moment a permission lands.
    hold: the lane builds nothing new until the two permissions are granted.
- options: continue | hold
- default-if-silent: hold
- expires: 2026-12-02
- directions-read: none in force
- ANSWER: hold
- free-text: both permissions (B-20261127-07, B-20261127-08) are granted by the owner 2026-11-27; V1.0.0 first
- answered: 2026-11-27T13:04Z

## D-20261127-02 V1.0.0's rows are done: start building V1.0.1 (M-roaddesigner-03)
- opened: 2026-11-27T21:39Z
- by: brahim
- item: M-roaddesigner-03
- asks: whether the lane starts building M-roaddesigner-03 (English UI, consent banner, privacy notice, newsletter ask) while V1.0.0 waits only on your checks and its tag
- context: Every V1.0.0 row (T-001 to T-008) is merged; what remains is your owner checks in M-roaddesigner-01 and -02 and the v1.0.0 tag, which no box seat can do.
    PR #22 writes the V1.0.1 spec (CLAUDE.md and docs/INVARIANTS.md section 16); two choices in it are mine: the run count stays in the visitor's browser and is never sent to a server, and the newsletter ask shows at most once per browser.
    continue: once PR #22 merges, the steward cuts about 8 rows from section 16 and builders start; all banner, ask and privacy wording ships marked TO-CONFIRM for your approval.
    hold: the lane builds nothing until you finish the V1.0.0 checks.
- options: continue | hold
- default-if-silent: continue
- expires: 2026-12-03
- directions-read: none in force
- ANSWER: continue
- answered: 2026-11-29T13:08Z

## D-20261130-01 V1.0.1's rows are done: start building V1.1.0 part 1 (M-roaddesigner-04)
- opened: 2026-11-30T10:33Z
- by: brahim
- item: M-roaddesigner-04
- asks: whether the lane starts building M-roaddesigner-04 (cited REFT figures, plan radius check, custom values flagged) while V1.0.0 and V1.0.1 wait only on your checks and their tags
- context: Every row of V1.0.0 (T-001 to T-008) and V1.0.1 (T-009 to T-018) is merged; what remains there is your owner checks and the v1.0.0 and v1.0.1 tags, which no box seat can do.
    PR #37 writes the V1.1.0 part 1 spec (CLAUDE.md and docs/INVARIANTS.md section 17). Two choices in it are mine: new warnings reuse the existing REFT-warnings list, so they reach the XLSX, the PDFs, the API and the SPA with no new path; and any value that differs from its REFT preset is flagged, stricter or not.
    The REFT edition, each value's source and the minimum plan radii (placeholders 425 / 240 / 120 m, taken from ARP, not from REFT) ship marked TO-CONFIRM; outputs print 'REFT — édition non confirmée' until you or a named engineer confirm them.
    continue: once PR #37 is reviewed and merged, the steward cuts M-roaddesigner-04's rows and builders start.
    hold: the lane builds nothing new until you say so.
- options: continue | hold
- default-if-silent: continue
- expires: 2026-12-07
- directions-read: none in force
- ANSWER: continue
- answered: 2026-12-04T15:04Z

## D-20261212-01 Culverts (M-roaddesigner-10): sizing method and automatic placement at TN low points
- opened: 2026-12-12T07:51Z
- by: brahim
- item: M-roaddesigner-10
- asks: whether culverts are sized by the rational method (Montana rainfall, Kirpich time of concentration, Manning-Strickler barrel capacity) and placed by default at every TN low point as well as at the PKs you give
- context: The spec PR for V1.3.0 part 1 (CLAUDE.md and docs/INVARIANTS.md section 23) makes two engineering choices your directions do not settle.
      Method: the flow is Q = C.i.A/3.6 with the Montana intensity of a 10-year return period and Kirpich's time of concentration; the culvert is the smallest bus or dalot of a catalogue whose Manning-Strickler capacity at 80 % filling carries Q. Every figure ships marked TO-CONFIRM (P-20261202-03) and outputs print that the method's edition is unconfirmed.
      Placement: by default (mode auto) the engine also places a culvert at every TN low point of the profile; one with no catchment you gave gets the smallest section and a warning. Mode list places only your culverts; mode off places none.
      as-specified: builders start on section 23 as written.
      list-only: same method, but the default mode becomes list, so outputs change only when you give culverts.
      other: you name another method or rule in free-text (e.g. a DRCR guide formula); the steward rewrites section 23 before any row is cut.
- options: as-specified | list-only | other
- default-if-silent: as-specified
- expires: 2026-12-19
- directions-read: P-20261202-01, P-20261202-02, P-20261202-03 — none answers this
- ANSWER: as-specified
- answered: -

## P-20261202-01 The order of the approved milestones after V1.1.0 part 1
- opened: 2026-12-02T22:05Z
- by: brahim
- item: milestone-order
- asks: the order the lane builds its approved milestones once M-roaddesigner-04 is done
- context: docs/MILESTONES.toml lists, approved 2026-11-01: 05 clothoids and dévers, 06 LandXML import and sight distance (V1.1.0), then 07 ICTAAL/ARP presets, 08 pavement design, 09 IFC 4.3 (V1.2.0), then 10 culverts, 11 multi-tracé comparison (V1.3.0).
    as-listed: the lane builds them in that order, one milestone at a time, and never asks you which comes next.
    other: you name a different order in free-text, e.g. IFC before pavement design; the lane follows it.
- options: as-listed | other
- default-if-silent: as-listed
- expires: 2026-12-09
- ANSWER: as-listed
- answered: 2026-12-04T15:05Z

## P-20261202-02 Starting the next approved milestone without asking
- opened: 2026-12-02T22:05Z
- by: brahim
- item: next-milestone
- asks: whether the lane starts the next approved milestone on its own once every row of the current one is merged and only your checks and tags remain
- context: Twice now (D-20261127-02, D-20261130-01) the lane asked whether to start the next milestone while the previous one waited only on your owner checks and its tag; you answered continue once and the other is pending.
    start-next: the steward cuts the next approved milestone's rows as soon as the current one's are merged; your checks, tags and any TO-CONFIRM wording stay yours, and the lane no longer asks this question.
    ask-first: the lane keeps opening one question per milestone, as today.
- options: start-next | ask-first
- default-if-silent: start-next
- expires: 2026-12-09
- ANSWER: start-next
- free-text: owner 2026-12-04: start the next milestone on its own only when it is approved and in the approved order; ask only about milestones not yet approved or ordered
- answered: 2026-12-04T15:05Z

## P-20261202-03 Engineering figures without a confirmed source
- opened: 2026-12-02T22:05Z
- by: brahim
- item: unconfirmed-figures
- asks: whether the lane keeps building with an unconfirmed engineering figure marked TO-CONFIRM, or holds the milestone until you or a named engineer confirm it
- context: M-roaddesigner-04 cites the REFT edition and minimum plan radii (placeholders 425 / 240 / 120 m, taken from ARP); M-07, M-08 and M-10 will cite ICTAAL, ARP, a pavement catalogue and a culvert method the same way.
    ship-marked: the figure goes in config.py marked TO-CONFIRM, outputs print that it is unconfirmed (e.g. 'REFT — édition non confirmée'), and the milestone stays open until you confirm it; building never waits.
    hold: no row that uses an unconfirmed figure is cut until it is confirmed.
- options: ship-marked | hold
- default-if-silent: ship-marked
- expires: 2026-12-09
- ANSWER: ship-marked
- answered: 2026-12-04T15:05Z
