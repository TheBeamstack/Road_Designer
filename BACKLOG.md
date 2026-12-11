# BACKLOG — Road_Designer, rendered from `state.json` by scripts/state.py; never edited by hand

## Tasks

| Task | Status | Title | Area | Machine | Risk | Depends on |
|---|---|---|---|---|---|---|
| T-001 | done | The backend answers CORS only for https://rd.beam-stack.com unless ALLOWED_ORIGIN says otherwise | backend | any | normal | — |
| T-002 | done | Every doc names rd.beam-stack.com as the SPA's origin, and DEPLOYMENT.md Part F proves CORS is locked | spec | any | normal | T-001 |
| T-003 | done | The Streamlit surface is declared frozen and points its users at rd.beam-stack.com | frontend | any | normal | T-002 |
| T-004 | done | A running design job reports its current stage and, while PDFs render, its page counter | backend | any | normal | — |
| T-005 | done | The SPA shows the running job's stage and PDF page counter | frontend | any | normal | T-004 |
| T-006 | done | build_design on the samples runs faster with unchanged outputs: no second cross-section pass, vectorised TN queries | backend | any | normal | T-004 |
| T-007 | done | The ligne-rouge optimiser evaluates its objective vectorised, so SLSQP finishes faster | backend | any | normal | T-006 |
| T-008 | done | A systemd timer kept in deploy/keep-alive/ pings the backend at a random 20-120 min, and the GitHub keep-alive workflow is gone | infra | box | normal | T-004 |
| T-009 | done | The React SPA runs vitest unit tests inside scripts/verify.sh, and the §16.6 values live in src/config.ts | frontend | any | normal | — |
| T-010 | done | The SPA has an English/French string table read through useT(), a FR/EN toggle in the header, and its shell speaks English by default | frontend | any | normal | T-009 |
| T-011 | done | The design form speaks English or French through useT(), with the French drawing terms kept as the engine's labels | frontend | any | normal | T-010 |
| T-012 | done | The job status and preview panels speak English or French, and the backend's French stage names show in English | frontend | any | normal | T-010 |
| T-013 | done | A FR/EN consent banner shows before anything is stored, and only rd.consent is written until the visitor accepts | frontend | any | normal | T-010 |
| T-014 | done | Under consent only, the browser keeps its own anonymous count of visits and finished generations in rd.usage | frontend | any | normal | T-013 |
| T-015 | done | A repeat user's deliverable download first shows a FR/EN newsletter ask whose both buttons still download | frontend | any | normal | T-012, T-014 |
| T-016 | done | The SPA serves its own FR/EN privacy notice at /privacy, linked from the footer and the consent banner | frontend | any | normal | T-013 |
| T-017 | done | The SPA's vitest moves from 2.1.9 to 4.1.11 with a package-lock.json that npm ci accepts, while the app still builds on Vite 5 | frontend | any | normal | — |
| T-018 | done | The SPA self-hosts its fonts, so a first page load contacts no origin but its own and the API | frontend | any | normal | — |
| T-019 | done | config.py cites its REFT figures: REFT_EDITION and REFT_TABLE build the three presets, and DesignConfig gains r_plan_min | backend | any | normal | — |
| T-020 | done | Every arc of the tracé en plan below its category's r_plan_min adds one French warning naming its PK range, radius and minimum | backend | any | normal | T-019 |
| T-021 | done | Every REFT figure on the DesignConfig that differs from its category's preset adds one French custom-value warning | backend | any | normal | T-019 |
| T-022 | done | The XLSX, both PDF covers and the DXF cartouche name the cited REFT edition and, when any value is custom, Valeurs hors REFT : n | backend | any | normal | T-021 |
| T-023 | done | The backend's DesignConfigIn and the SPA's form expose r_plan_min, prefilled from the chosen REFT category | frontend | any | normal | T-020 |
| T-024 | done | backend/requirements.txt caps fastapi below the release whose telemetry breaks the backend tests, so CI verify is green on a fresh install | backend | box | normal | — |
| T-025 | done | The axe file reads K clothoïdes into a ClothoidSegment, documented, with a sample that uses one | backend | box | normal | — |
| T-026 | done | REFT_TABLE carries the clothoïde and dévers figures, and file-mode clothoïde shortfalls are warned | backend | box | normal | T-025 |
| T-027 | done | In compute mode the engine inserts symmetric clothoïdes into every D–C–D with none, re-chaining the PKs | backend | box | normal | T-026 |
| T-028 | done | Every cross-section carries its dévers from devers_at_pk, and cubatures follow | backend | box | normal | T-026 |
| T-029 | done | The XLSX and every profil en travers show the dévers of each side | backend | box | normal | T-028 |
| T-030 | done | A dévers diagram runs under the profile in the plan PDF and the DXF | backend | box | normal | T-028 |
| T-031 | done | The plan (PDF and DXF) annotates each clothoïde A=… L=… with ticks at both ends | backend | box | normal | T-025 |
| T-032 | done | The backend and the SPA form expose clothoid_mode and the four clothoïde and dévers figures | frontend | box | normal | T-027 |
| T-033 | done | AlignmentParser reads a LandXML 1.2 alignment into the same segments as the axe grammar | backend | box | normal | — |
| T-034 | done | A LandXML sample of the clothoïde tracé ships, documented, and gives the same stations as its axe file | backend | box | normal | T-033 |
| T-035 | done | REFT_TABLE carries d_arret, h_oeil and h_obstacle, flagged when custom | backend | box | normal | — |
| T-036 | done | The ligne rouge is checked for stopping sight distance, each shortfall run warned with its PK range | backend | box | normal | T-035 |
| T-037 | done | The backend and the SPA form expose the three sight-distance figures, and the axe upload accepts .xml | frontend | box | normal | T-035 |
| T-038 | done | A LandXML spiral first, last or next to another spiral builds, its dévers taken from its own end curvatures | backend | box | normal | — |
| T-039 | done | config.py carries the ICTAAL and ARP tables and their six presets beside REFT | backend | box | normal | — |
| T-040 | done | Warnings, custom values and edition labels name the preset's own standard | backend | box | normal | T-039 |
| T-041 | done | The CLI, the backend and the SPA form accept the nine presets | frontend | box | normal | T-039 |
| T-042 | done | config.py carries the chaussée catalogue and chaussee.py designs the structure from traffic and plateforme | backend | box | normal | — |
| T-043 | done | The XLSX, both PDF covers and every profil en travers name the chaussée structure | backend | box | normal | T-042 |
| T-044 | done | The CLI, the backend and the SPA form take the chaussée fields | frontend | box | normal | T-042 |
| T-045 | claimed | build_design rejects an out-of-range pl_jour, duree_vie or taux_croissance and the SPA sends a cleared number as unset | backend | box | normal | — |
| T-046 | ready | ifc_export.py writes an IFC 4.3 file with the project structure and the horizontal alignment | backend | box | normal | — |
| T-047 | blocked | The IFC file carries the ligne rouge as IfcAlignmentVertical and the Axis as an IfcGradientCurve | backend | box | normal | T-046 |
| T-048 | blocked | The IFC file carries the chaussée as an IfcCourse with a triangulated face set | backend | box | normal | T-046 |
| T-049 | blocked | build_design, the CLI, the backend and the SPA deliver the IFC file | frontend | box | normal | T-046 |

### T-001 — The backend answers CORS only for https://rd.beam-stack.com unless ALLOWED_ORIGIN says otherwise
- outcome: backend/app/main.py defaults ALLOWED_ORIGIN to https://rd.beam-stack.com instead of *, so an unset variable fails closed; local dev sets it explicitly
- implements: docs/INVARIANTS.md §15 backend/ — FastAPI service (the CORS bullet)
- done-when: with ALLOWED_ORIGIN unset, a GET /health carrying Origin: https://rd.beam-stack.com gets access-control-allow-origin: https://rd.beam-stack.com, pinned by a test in backend/tests/
- done-when: with ALLOWED_ORIGIN unset, a GET /health and an OPTIONS preflight carrying Origin: https://evil.example get no access-control-allow-origin header, pinned by a test in backend/tests/
- done-when: with ALLOWED_ORIGIN='https://a.example,https://b.example' both origins are allowed and a third is not, pinned by a test in backend/tests/
- done-when: the TODO(user) comment and module docstring in backend/app/main.py name the new default and no longer say the default is *
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-01

### T-002 — Every doc names rd.beam-stack.com as the SPA's origin, and DEPLOYMENT.md Part F proves CORS is locked
- outcome: README.md, README.fr.md, DEPLOYMENT.md, CLAUDE.md, docs/INVARIANTS.md, backend/README.md, frontends/react/README.md and frontends/react/.env.example name https://rd.beam-stack.com where they named road-designer.beam-stack.com or a pages.dev origin, and describe the T-001 CORS default
- implements: docs/INVARIANTS.md §15 (Env vars / secrets table, backend/ CORS bullet); DEPLOYMENT.md Part C and Part F (§8)
- done-when: git grep -n 'road-designer.beam-stack.com' -- . ':!docs/MILESTONES.toml' prints nothing
- done-when: every remaining pages.dev mention is described as the Cloudflare fallback, not as the SPA's origin or an ALLOWED_ORIGIN value
- done-when: DEPLOYMENT.md Part F opens https://rd.beam-stack.com and has a curl step showing a request with Origin: https://rd.beam-stack.com gets access-control-allow-origin and one with another Origin gets none
- done-when: the local-dev instructions in CLAUDE.md, docs/INVARIANTS.md and backend/README.md set ALLOWED_ORIGIN for localhost, since the default no longer allows it
- done-when: CLAUDE.md and docs/INVARIANTS.md carry the same text for every section this task edits
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-001 · area: spec · machine: any · risk: normal
- milestone: M-roaddesigner-01

### T-003 — The Streamlit surface is declared frozen and points its users at rd.beam-stack.com
- outcome: CLAUDE.md and docs/INVARIANTS.md §15 state that frontends/streamlit/ takes no new features, only fixes that keep it running against the engine, and the Streamlit app shows a one-line French notice linking https://rd.beam-stack.com as the maintained app
- implements: docs/INVARIANTS.md §10 (Streamlit Cloud non-negotiables) and §15 (the surfaces table and Why two frontends)
- done-when: §15 of CLAUDE.md and docs/INVARIANTS.md names the Streamlit app as frozen in the surfaces table and says what a change to frontends/streamlit/ may still be
- done-when: frontends/streamlit/app.py renders a French notice with a link to https://rd.beam-stack.com above the generate controls, and touches no other behaviour
- done-when: the Powered by Beamstack credit in frontends/streamlit/app.py is unchanged
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-002 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-01

### T-004 — A running design job reports its current stage and, while PDFs render, its page counter
- outcome: build_design takes an optional keyword-only progress callback called at each stage and once per PDF page, and GET /designs/{id} returns the running job's stage, page and pages
- implements: docs/INVARIANTS.md §5 (road_design.py build_design, pdf_direct.py entry points) and §15 (The one engine change; backend/ request lifecycle)
- done-when: build_design(..., progress=None) keeps its current positional and keyword order and its output unchanged when progress is omitted
- done-when: with a progress callback, build_design calls it with a stage name for each of: tracé et ligne rouge, profils en travers, cubatures, DXF, XLSX, PDF plan, PDF profils en travers, and with (page, pages) once per page of each PDF
- done-when: GET /designs/{id} returns optional stage, page and pages fields that are set while the job runs and null when queued
- done-when: a test in tests/ records the callback's calls on the samples and asserts the stage order and that the PT PDF's last call has page == pages; a test in backend/tests/ asserts the three fields exist in GET /designs/{id}
- done-when: §15 of CLAUDE.md and docs/INVARIANTS.md names progress as the second additive build_design kwarg, with the same text in each
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-02

### T-005 — The SPA shows the running job's stage and PDF page counter
- outcome: While a job runs, JobStatusPanel shows the stage GET /designs/{id} reports and, during PDF rendering, page k / N, instead of one fixed label
- implements: docs/INVARIANTS.md §15 (frontends/react/: useDesignJob polling, JobStatusPanel)
- done-when: frontends/react/src/lib/types.ts JobStatus carries optional stage, page and pages matching the backend schema
- done-when: JobStatusPanel renders the stage text while status is running and appends page k / N when page and pages are set, and falls back to the current label when stage is null
- done-when: the polling interval in useDesignJob.ts is unchanged at 2000 ms
- done-when: bash scripts/verify.sh is green, including the React build
- verify: bash scripts/verify.sh
- depends-on: T-004 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-02

### T-006 — build_design on the samples runs faster with unchanged outputs: no second cross-section pass, vectorised TN queries
- outcome: write_dxf reuses the sections build_design computed instead of calling all_sections again, and RoadDesign queries TN for its vertices and dense samples in one vectorised call each
- implements: docs/INVARIANTS.md §4 (data flow), §5 (mnt_engine.py, cross_section.py, dxf_export.py) and §7.3 (cubature run order)
- done-when: dxf_export.py no longer calls all_sections when the design already carries the sections build_design computed, and no longer overwrites design.section_areas
- done-when: TerrainModel offers a vectorised query that returns the same values as query_z point by point, with the same nearest-neighbour fallback and one-time warning outside the hull, pinned by a test comparing both on the samples
- done-when: a test pins Σ Déblai, Σ Remblai and the PVI elevations of build_design on the samples to the values main gives before this change, within 0.5 % relative for each Σ and 0.01 m for each PVI elevation, a tolerance that covers main's own x86_64-vs-aarch64 spread (B-20261127-10), and passes on box and on CI
- done-when: the PR body gives Σ Déblai and Σ Remblai from main and from the branch, measured on the same machine, equal within 1e-9 relative
- done-when: a committed script scripts/bench_build.py prints build_design's wall time on the samples, and the PR body gives its output on main and on the branch, measured on the same machine
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-004 · area: backend · machine: any · risk: normal
- note: done-when 3 corrected by the steward on B-20261127-10: a 1e-9 cross-platform pin is impossible because main itself differs by rel 5.0e-4 between platforms; same-machine exactness moved to done-when 4
- milestone: M-roaddesigner-02

### T-007 — The ligne-rouge optimiser evaluates its objective vectorised, so SLSQP finishes faster
- outcome: RoadDesign._objective evaluates the sum of |Z_projet - Z_TN| over the dense PK grid with a vectorised VerticalAlignment evaluation instead of a Python loop of get_z calls
- implements: docs/INVARIANTS.md §7.1 (PVI optimisation) and §7.2 (parabolic vertical curve)
- done-when: VerticalAlignment offers a vectorised z evaluation over an array of PKs that equals get_z point by point within 1e-9 m on the samples, pinned by a test
- done-when: _objective uses it, and the three SLSQP constraints and maxiter are unchanged
- done-when: on the samples every PVI elevation is within 0.01 m of the values T-006 pinned and Σ Déblai and Σ Remblai within 0.5 %, and the pinning test is updated only within those tolerances
- done-when: the PR body gives python3 scripts/bench_build.py's output on main and on the branch, measured on the same machine, and the branch's is lower
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-006 · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-02

### T-008 — A systemd timer kept in deploy/keep-alive/ pings the backend at a random 20-120 min, and the GitHub keep-alive workflow is gone
- outcome: Road_Designer ships a user-level systemd service and timer that curl the backend's /health with a fresh random delay of 20 to 120 minutes after each run, with install steps for box 1, and .github/workflows/keep-alive-backend.yml is deleted
- implements: docs/INVARIANTS.md §15 (backend/ Keep-alive bullet; Env vars / secrets table) and DEPLOYMENT.md Part E
- done-when: deploy/keep-alive/ holds a .service that curls a health URL read from an environment file with --max-time 20 and a .timer whose OnUnitActiveSec and RandomizedDelaySec give each interval a new random length between 20 and 120 minutes
- done-when: systemd-analyze --user verify passes on both unit files
- done-when: .github/workflows/keep-alive-backend.yml is deleted and git grep -n BACKEND_HEALTH_URL names no GitHub secret
- done-when: §15 of CLAUDE.md and docs/INVARIANTS.md, DEPLOYMENT.md Part E and backend/README.md describe the box timer and its install commands, with CLAUDE.md and docs/INVARIANTS.md carrying the same text
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh && systemd-analyze --user verify deploy/keep-alive/*.service deploy/keep-alive/*.timer
- depends-on: T-004 · area: infra · machine: box · risk: normal
- milestone: M-roaddesigner-02

### T-009 — The React SPA runs vitest unit tests inside scripts/verify.sh, and the §16.6 values live in src/config.ts
- outcome: frontends/react has a vitest setup whose tests scripts/verify.sh runs before the build, and frontends/react/src/config.ts exports the five §16.6 constants, each marked TO-CONFIRM, with ContactFooter.tsx reading NEWSLETTER_SIGNUP_URL from it
- implements: docs/INVARIANTS.md §16.6 (Configuration)
- done-when: frontends/react/package.json has a test script running vitest once (no watch), and scripts/verify.sh runs it before npm run build
- done-when: frontends/react/src/config.ts exports CONSENT_VERSION = 1, CONSENT_MAX_AGE_DAYS = 395, VISIT_GAP_MINUTES = 30, NEWSLETTER_ASK_MAX_SHOWS = 1 and NEWSLETTER_SIGNUP_URL = https://beam-stack.com/#subscribe-form, each on a line carrying TO-CONFIRM
- done-when: ContactFooter.tsx imports NEWSLETTER_SIGNUP_URL from src/config.ts and git grep -n subscribe-form frontends/react/src names only config.ts
- done-when: one vitest test pins the five config values, and a deliberately failing assertion makes bash scripts/verify.sh exit non-zero
- done-when: THIRD-PARTY-NOTICES.md lists every new devDependency whose licence is not MIT, BSD, ISC or Apache-2.0, or the PR body states there is none
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: — · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-010 — The SPA has an English/French string table read through useT(), a FR/EN toggle in the header, and its shell speaks English by default
- outcome: frontends/react/src/i18n/en.ts and fr.ts hold the UI strings, a useT() hook reads the active language, the header has a FR/EN toggle, the initial language follows navigator.language, html lang follows it, and App, Header, SiteFooter and ContactFooter carry no literal UI string
- implements: docs/INVARIANTS.md §16.1 (Interface language), first, second and fourth bullets
- done-when: src/i18n/en.ts and src/i18n/fr.ts exist and a vitest test asserts both tables have exactly the same keys
- done-when: a vitest test pins the initial language: fr when navigator.language starts with fr (fr, fr-FR, fr-MA), else en (en-US, ar-MA, empty)
- done-when: a vitest test pins that switching the language sets document.documentElement.lang to it
- done-when: App.tsx, Header.tsx, SiteFooter.tsx and ContactFooter.tsx render every user-visible string through useT(); Powered by Beamstack stays the same literal in both tables
- done-when: the language is held in memory only: git grep -n localStorage frontends/react/src finds nothing this row added (persisting it is the consent row's)
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-009 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-011 — The design form speaks English or French through useT(), with the French drawing terms kept as the engine's labels
- outcome: every user-visible string in DesignForm.tsx and the src/components/ui primitives it passes text to is read through useT() from en.ts and fr.ts, and the form posts the same request as before
- implements: docs/INVARIANTS.md §16.1 (Interface language), second bullet; §11 (French labels stay French, for on-drawing terms)
- done-when: DesignForm.tsx carries no literal user-visible string: every label, hint, placeholder, option text and error message comes from useT()
- done-when: the en.ts/fr.ts key-parity test still passes with the new keys
- done-when: a vitest test pins that the form's submitted DesignConfigIn/CartoucheInfoIn payload for the sample defaults is identical whichever language is active
- done-when: no field name, enum value or option value sent to the backend changed: git diff names no change to src/lib/api.ts or src/lib/types.ts beyond imports
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-010 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-012 — The job status and preview panels speak English or French, and the backend's French stage names show in English
- outcome: JobStatusPanel.tsx and PreviewPanel.tsx read every user-visible string through useT(), and a running job's French stage name is shown through a table keyed by the exact French string, an unknown stage shown as received
- implements: docs/INVARIANTS.md §16.1 (Interface language), second and third bullets; §15 (build_design progress stages)
- done-when: JobStatusPanel.tsx, PreviewPanel.tsx and src/components/chart carry no literal user-visible string; all come from useT()
- done-when: the stage table is keyed by the seven exact strings build_design reports through its report() calls in road_designer/road_design.py (tracé et ligne rouge, profils en travers, cubatures, DXF, XLSX, PDF plan, PDF profils en travers), and a vitest test pins those seven keys
- done-when: a vitest test pins that each known stage maps to its English text when en is active, to the French string when fr is active, and that an unknown stage is returned unchanged in both
- done-when: the page k / N counter keeps its format in both languages, pinned by a test
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-010 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-013 — A FR/EN consent banner shows before anything is stored, and only rd.consent is written until the visitor accepts
- outcome: a consent module reads and writes rd.consent as {choice, version, at} in localStorage, a banner with equal Accept and Refuse buttons and a /privacy link shows whenever no valid choice is recorded, and the chosen language is persisted only once consent is accepted
- implements: docs/INVARIANTS.md §16.2 (Consent); §16.1 last bullet (language persisted only under consent)
- done-when: a vitest test pins that with empty localStorage the banner shows and no localStorage key exists until a button is clicked
- done-when: a vitest test pins that Refuse writes only rd.consent with choice refused, and that a later language switch writes nothing
- done-when: a vitest test pins that Accept writes rd.consent with choice accepted and version CONSENT_VERSION, and that the chosen language is then persisted and restored on reload
- done-when: a vitest test pins that the banner shows again when at is older than CONSENT_MAX_AGE_DAYS or version differs from CONSENT_VERSION, both read from src/config.ts
- done-when: Accept and Refuse are the same component with the same classes, the banner text comes from useT() in both languages, and it links to /privacy
- done-when: git grep -n document.cookie frontends/react/src finds nothing, and index.html loads no third-party script
- done-when: the banner's EN and FR text is marked TO-CONFIRM in en.ts and fr.ts, pending the owner's wording approval
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-010 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-014 — Under consent only, the browser keeps its own anonymous count of visits and finished generations in rd.usage
- outcome: a usage module holds rd.usage as {visits, generations, last_seen, asked} in localStorage, written only while rd.consent is accepted, counting a visit on page load after VISIT_GAP_MINUTES and a generation when a job reaches done
- implements: docs/INVARIANTS.md §16.3 (Anonymous run count)
- done-when: a vitest test pins that with consent absent or refused, page load and a done job write no rd.usage key
- done-when: a vitest test pins that with consent accepted, a page load counts a visit only when last_seen is older than VISIT_GAP_MINUTES (read from src/config.ts) and always updates last_seen
- done-when: a vitest test pins that a job reaching done increments generations once, however many times the polling hook re-renders with status done
- done-when: rd.usage holds exactly the four fields, with no identifier, and nothing in the module calls fetch or src/lib/api.ts
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-013 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-015 — A repeat user's deliverable download first shows a FR/EN newsletter ask whose both buttons still download
- outcome: clicking one of the four deliverable downloads in JobStatusPanel shows a FR/EN modal when consent is accepted, visits >= 2, generations >= 2 and asked < NEWSLETTER_ASK_MAX_SHOWS; Subscribe opens NEWSLETTER_SIGNUP_URL in a new tab and downloads, No thanks downloads, closing downloads
- implements: docs/INVARIANTS.md §16.4 (Newsletter ask)
- done-when: a vitest test pins the show condition over its boundaries: consent refused or absent, visits 1, generations 1, and asked equal to NEWSLETTER_ASK_MAX_SHOWS each suppress the ask; all four met shows it
- done-when: a vitest test pins that showing the ask increments asked once, so with NEWSLETTER_ASK_MAX_SHOWS = 1 a second download click downloads with no modal
- done-when: a vitest test pins that Subscribe calls window.open with NEWSLETTER_SIGNUP_URL, _blank and noopener,noreferrer and then starts the download, and that No thanks, the close button and Escape each start the download
- done-when: the ask never shows on the sample-file links in DesignForm.tsx, only on the four deliverable downloads
- done-when: the modal's EN and FR text comes from useT() and is marked TO-CONFIRM in en.ts and fr.ts, pending the owner's wording approval
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-012, T-014 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-016 — The SPA serves its own FR/EN privacy notice at /privacy, linked from the footer and the consent banner
- outcome: a /privacy route renders a FR/EN notice naming rd.consent and rd.usage and their fields, stating that nothing in them leaves the browser and that uploaded files are processed by the backend and dropped with their job after 30 minutes, served by the Worker's SPA fallback in wrangler.toml
- implements: docs/INVARIANTS.md §16.5 (Privacy notice); §15 (30-minute job TTL)
- done-when: frontends/react/public/_redirects does not exist and frontends/react/wrangler.toml keeps [assets] not_found_handling = "single-page-application", pinned by a vitest test
- done-when: a vitest test pins that with window.location.pathname /privacy the app renders the notice and not the design form, and that / renders the form
- done-when: a vitest test pins that the rendered notice names rd.consent and rd.usage in both languages and states the 30-minute job lifetime, the figure matching backend/app/jobs.py's TTL
- done-when: SiteFooter.tsx and the consent banner each link to /privacy, pinned by a test
- done-when: the notice's EN and FR text is marked TO-CONFIRM in en.ts and fr.ts, pending the owner's wording approval
- done-when: no routing library is added: package.json dependencies are unchanged
- done-when: bash scripts/verify.sh is green
- done-when: the PR's Workers Builds: road-designer check is green
- verify: bash scripts/verify.sh
- depends-on: T-013 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-03

### T-017 — The SPA's vitest moves from 2.1.9 to 4.1.11 with a package-lock.json that npm ci accepts, while the app still builds on Vite 5
- outcome: frontends/react/package.json pins vitest ^4.1.11 and package-lock.json is regenerated so npm ci installs it, replacing Dependabot PR #26 whose lock omits esbuild@0.28.2
- implements: docs/INVARIANTS.md §16.6 (last line: the SPA's logic is unit-tested with vitest, run by scripts/verify.sh)
- done-when: frontends/react/package.json pins vitest ^4.1.11, and npm --prefix frontends/react ci exits 0 on a clean node_modules
- done-when: npm run build still reports vite v5.x: the app's own vite devDependency is unchanged
- done-when: a deliberately wrong value in tests/config.test.ts makes bash scripts/verify.sh exit non-zero, and restoring it makes it green
- done-when: THIRD-PARTY-NOTICES.md lists every newly added package whose licence is not MIT, BSD, ISC or Apache-2.0, or the PR body states there is none
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: — · area: frontend · machine: any · risk: normal
- note: from B-20261129-01 (hmdnah's review of PR #26)
- milestone: M-roaddesigner-03

### T-018 — The SPA self-hosts its fonts, so a first page load contacts no origin but its own and the API
- outcome: frontends/react bundles Archivo, IBM Plex Sans and IBM Plex Mono through @fontsource, index.html links no fonts.googleapis.com or fonts.gstatic.com, and THIRD-PARTY-NOTICES.md lists the three fonts under OFL-1.1
- implements: docs/INVARIANTS.md §16.2 (Consent), §11 (Licence: dependency check and THIRD-PARTY-NOTICES.md entry)
- done-when: grep -rn 'googleapis\|gstatic' frontends/react/index.html frontends/react/src returns nothing
- done-when: src/main.tsx imports only the weights in use: Archivo 600/700, IBM Plex Sans 400/500/600, IBM Plex Mono 400/500, and tailwind.config.js family names still resolve
- done-when: after npm run build, dist/assets lists the bundled .woff2 files and grep -rn 'googleapis\|gstatic' frontends/react/dist returns nothing
- done-when: THIRD-PARTY-NOTICES.md has a React-table row per @fontsource package with SPDX OFL-1.1, adds OFL-1.1 to its allowed-licence list, and qualifies its no-copyleft note for the font files
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: — · area: frontend · machine: any · risk: normal
- note: diagnosis 2026-11-29: index.html:12-17 is the only third-party load; package.json has no @fontsource dependency
- milestone: M-roaddesigner-03
- from: disc:4

### T-019 — config.py cites its REFT figures: REFT_EDITION and REFT_TABLE build the three presets, and DesignConfig gains r_plan_min
- outcome: road_designer/config.py holds REFT_EDITION and REFT_TABLE (per category: design_speed, r_summit, r_sag, max_pente, min_tangent_length, min_straight_tangent, r_plan_min, each with value and source), REFT_CAT_1/2/3 and get_preset() are built from it, and a helper returns the edition label printed on outputs
- implements: docs/INVARIANTS.md §17.1, §17.2 (first bullet: r_plan_min placeholders), §6 (DesignConfig is the sole configuration contract)
- done-when: REFT_TABLE has CAT_1, CAT_2 and CAT_3, each with the seven figures of §17.1 as {value, source}; an unconfirmed edition or source is the exact string TO-CONFIRM
- done-when: every field of REFT_CAT_1, REFT_CAT_2 and REFT_CAT_3 other than the new r_plan_min equals its value at main bccb669, asserted by a test
- done-when: DesignConfig.r_plan_min defaults to 425.0 and get_preset gives 425 / 240 / 120 for CAT_1 / CAT_2 / CAT_3, each marked TO-CONFIRM in config.py
- done-when: a config.py function returns 'REFT — édition non confirmée' while REFT_EDITION is TO-CONFIRM and the edition string otherwise, and no output can print the bare TO-CONFIRM marker through it, asserted by a test
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-04
- from: D-20261130-01

### T-020 — Every arc of the tracé en plan below its category's r_plan_min adds one French warning naming its PK range, radius and minimum
- outcome: the build appends to design.tangent_warnings one warning per ArcSegment with |radius| < cfg.r_plan_min, shaped 'Rayon en plan R=200 m < Rmin 425 m (REFT CAT_1), PK 1+200 à 1+350'
- implements: docs/INVARIANTS.md §17.2, §17.4 (first bullet: the warnings join design.tangent_warnings)
- done-when: a test with an axe holding one arc below r_plan_min and one above gets exactly one plan-radius warning, naming that arc's radius, the minimum, the category and its PK range in the k+mmm form
- done-when: a left-turn and a right-turn arc (positive and negative radius) below the minimum each warn, asserted by a test
- done-when: the bundled samples/ build with REFT_CAT_1 yields the same warnings count it did at main bccb669 plus exactly the plan-radius warnings its arcs trigger, asserted by a test
- done-when: the warning reaches the XLSX Avertissements REFT sheet, asserted by a test reading the written file
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-019 · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-04
- from: D-20261130-01

### T-021 — Every REFT figure on the DesignConfig that differs from its category's preset adds one French custom-value warning
- outcome: the build appends to design.tangent_warnings one warning per REFT_TABLE figure whose DesignConfig value differs from the preset of cfg.road_category, shaped 'Valeur personnalisée : r_summit = 2500 (REFT CAT_1 : 3000)', and exposes the count of custom values to the exporters
- implements: docs/INVARIANTS.md §17.3, §17.4 (first bullet)
- done-when: a preset left unchanged adds no custom-value warning, for each of CAT_1, CAT_2 and CAT_3, asserted by a test
- done-when: changing r_summit to 2500 on CAT_1 adds exactly one warning equal to 'Valeur personnalisée : r_summit = 2500 (REFT CAT_1 : 3000)', and a stricter value (r_summit = 3500) is flagged too, asserted by a test
- done-when: a field not in REFT_TABLE (e.g. road_width) never adds a custom-value warning, asserted by a test
- done-when: the custom-value count is readable from the RoadDesign by the exporters without recomputing it, asserted by a test
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-019 · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-04
- from: D-20261130-01

### T-022 — The XLSX, both PDF covers and the DXF cartouche name the cited REFT edition and, when any value is custom, Valeurs hors REFT : n
- outcome: excel_export.py, pdf_direct.py's cover and dxf_export.py's cartouche print the config.py edition label and, when the custom-value count n > 0, the line 'Valeurs hors REFT : n'
- implements: docs/INVARIANTS.md §17.4 (second bullet), §17.1 (third bullet: never the bare marker), §9 (cover page), §8 (every entity on a named layer)
- done-when: with the edition TO-CONFIRM, the XLSX, the text of both PDF covers and the DXF cartouche each contain 'REFT — édition non confirmée' and none contains 'TO-CONFIRM', asserted by tests reading the written files
- done-when: with one custom value, each of the four outputs contains 'Valeurs hors REFT : 1'; with none, none contains 'Valeurs hors REFT', asserted by tests
- done-when: the new DXF text sits on the CARTOUCHE layer, asserted by a test
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-021 · area: backend · machine: any · risk: normal
- milestone: M-roaddesigner-04

### T-023 — The backend's DesignConfigIn and the SPA's form expose r_plan_min, prefilled from the chosen REFT category
- outcome: backend/app/schemas.py DesignConfigIn carries r_plan_min into DesignConfig, and the React form has an r_plan_min field with FR/EN labels that follows the category preset; the frozen Streamlit app is untouched
- implements: docs/INVARIANTS.md §17.4 (third bullet), §16.1 (every UI string in src/i18n/en.ts and fr.ts), §15 (Streamlit frozen)
- done-when: a backend test POSTs r_plan_min = 1000 with the bundled samples and the job's warnings include a plan-radius warning naming Rmin 1000 m
- done-when: omitting r_plan_min in the POST gives the category preset value, asserted by a backend test
- done-when: the SPA form shows r_plan_min, its label exists in both src/i18n/en.ts and src/i18n/fr.ts, and switching category resets it to that category's preset, asserted by a vitest test
- done-when: git diff main -- frontends/streamlit/ is empty
- done-when: bash scripts/verify.sh is green
- verify: bash scripts/verify.sh
- depends-on: T-020 · area: frontend · machine: any · risk: normal
- milestone: M-roaddesigner-04

### T-024 — backend/requirements.txt caps fastapi below the release whose telemetry breaks the backend tests, so CI verify is green on a fresh install
- outcome: A fresh pip install of backend/requirements.txt resolves a fastapi without the fastapi/telemetry get_logger() TypeError seen in CI run 47411317033, and CI verify passes on PR #40 and main
- implements: CLAUDE.md § 15 (backend/requirements.txt pinned), § 10 rule 4 (requirements pinned)
- done-when: backend/requirements.txt's fastapi line has an upper bound that excludes the first fastapi release shipping fastapi/telemetry/_asgi.py with the get_logger() call that raises in CI run 47411317033, with a one-line comment naming why
- done-when: the CI verify job passes on this task's PR (a fresh install, not a cached venv)
- done-when: bash scripts/verify.sh passes locally
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- note: Unblocks PR #40 (T-021), B-20261204-01; after merge, PR #40's CI must re-run before agent_merge.py
- milestone: M-roaddesigner-04
- repair: ci 47413089014

### T-025 — The axe file reads K clothoïdes into a ClothoidSegment, documented, with a sample that uses one
- outcome: An axe file with K blocks parses into ClothoidSegment objects whose curvature runs linearly between the neighbouring elements, and samples/ ships one such file
- implements: docs/INVARIANTS.md §18.1, §18.4 (samples bullet)
- done-when: road_designer/axe_parser.py parses `K{n}    A = a    length` + its end station into a ClothoidSegment with point_at_distance, direction_at_distance, normal_at_distance, start_pk, end_pk, length
- done-when: a test pins a D→K→C clothoïde point and tangent against the exact clothoïde (scipy.special.fresnel) within 1 mm and 1e-4 rad
- done-when: a test pins that a K first, last, or next to another K raises ValueError naming its line, and that an end point > 0.1 m off or an A > 1 % off √(L/|Δκ|) adds a warning
- done-when: docs/INPUT_FORMAT.md documents the K block beside D and C
- done-when: samples/ holds an axe file with at least one K between a D and a C, and a test runs build_design on it with a synthetic terrain
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-026 — REFT_TABLE carries the clothoïde and dévers figures, and file-mode clothoïde shortfalls are warned
- outcome: clothoid_mode, clothoid_l_min, devers_max, r_devers_min and r_non_deverse are on DesignConfig with TO-CONFIRM placeholders in REFT_TABLE, and every short or missing clothoïde adds a warning
- implements: docs/INVARIANTS.md §18.2 (clothoid_mode, the L rule, file mode), §18.3 (the three figures), §18.4 (warnings and custom-value bullet), §17.1, §6
- done-when: road_designer/config.py: DesignConfig gains clothoid_mode = "file" and the four figures; REFT_FIGURES and REFT_TABLE gain clothoid_l_min 68/54/41, devers_max 0.07, r_devers_min 900/650/450, r_non_deverse 1300/900/600, each source TO-CONFIRM
- done-when: a test pins that each preset carries those values and that a changed one yields a Valeur personnalisée warning
- done-when: a test pins one warning per clothoïde shorter than max(clothoid_l_min, R/9) and per D–C or C–D junction with no K and |R| < r_non_deverse, in the form Raccordement sans clothoïde : PK k+mmm, R=… m (Lmin … m), joining design.tangent_warnings
- done-when: §17.1 of CLAUDE.md and docs/INVARIANTS.md lists the four new figures
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-025 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-027 — In compute mode the engine inserts symmetric clothoïdes into every D–C–D with none, re-chaining the PKs
- outcome: clothoid_mode = "compute" turns each D–C–D with no K into D–K–C–K–D of length L, keeping both straights lines, their intersection and R, and every later PK follows
- implements: docs/INVARIANTS.md §18.2 (compute mode)
- done-when: a test on a D–C–D with deflection Δ pins: both straights lines and R unchanged, the arc centre moved inward along the bisector by p / cos(Δ/2), each clothoïde of length max(clothoid_l_min, R/9), and position and tangent continuous at every new station within 1 mm and 1e-4 rad
- done-when: a test pins that every later station PK is re-chained from the new segment lengths
- done-when: a test pins that an insertion the deflection or either straight cannot fit is skipped with a warning naming its PK, and other junctions keep their file-mode warnings
- done-when: clothoid_mode = "file" leaves the bundled sample output unchanged (existing tests stay green)
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-026 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-028 — Every cross-section carries its dévers from devers_at_pk, and cubatures follow
- outcome: devers_at_pk returns each side fall per §18.3, and section_at_pk builds the chaussée and accotements from it, rotating about the axis
- implements: docs/INVARIANTS.md §18.3
- done-when: devers_at_pk(design, pk) returns (d_left, d_right); tests pin crown for R ≥ r_non_deverse, one plane at crown_slope for r_devers_min ≤ R < r_non_deverse, d linear in 1/R from crown_slope at r_devers_min to devers_max at r_plan_min, capped, with the inside falling for both turn signs
- done-when: tests pin the linear change along a clothoïde, and at a junction with no clothoïde over L on the straight ending at the arc, halved when the straight other end also has one, with a warning when it cannot fit
- done-when: a test pins section_at_pk: z_axis unchanged, each chaussée half falling d_left / d_right, each accotement falling max(accotement_slope, that side fall)
- done-when: a straight-only alignment gives the same sections and cubatures as before (existing tests stay green)
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-026 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-029 — The XLSX and every profil en travers show the dévers of each side
- outcome: The XLSX has Dévers gauche (%) and Dévers droit (%) after Pente entrante, and each PT page of the PDF and the DXF reads Dévers G x,x % — D y,y %
- implements: docs/INVARIANTS.md §18.4 (XLSX and profil en travers bullets), §5 excel_export
- done-when: a test pins the two XLSX columns, their place after Pente entrante, and their values from devers_at_pk at each station
- done-when: a test pins Dévers G x,x % — D y,y % (French decimal comma) in the PT PDF text and on the DXF PT_xx layout, on layer PT_TEXT
- done-when: §1, §4 and §5 of CLAUDE.md and docs/INVARIANTS.md say 14 columns
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-028 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-030 — A dévers diagram runs under the profile in the plan PDF and the DXF
- outcome: A Dévers (%) band with the left and right falls against PK, each value labelled where it changes, sits between the grade diagram and the Bruckner in the plan PDF and as a DXF modelspace row on layer DEVERS
- implements: docs/INVARIANTS.md §18.4 (dévers diagram bullet), §8
- done-when: a test pins that each plan PDF page draws a band titled Dévers (%) between the grade diagram band and the Bruckner band, PK-aligned with the profile
- done-when: a test pins that the DXF modelspace carries the left and right dévers polylines and their labels on layer DEVERS (colour 30), and that the Bruckner stays below it
- done-when: the §8 layer table of CLAUDE.md and docs/INVARIANTS.md lists DEVERS
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-028 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-031 — The plan (PDF and DXF) annotates each clothoïde A=… L=… with ticks at both ends
- outcome: Each ClothoidSegment is drawn as part of the axis and annotated A=… L=… with ticks at both ends on the arc layers, never labelled as a straight
- implements: docs/INVARIANTS.md §18.4 (plan bullet), §8
- done-when: road_design.py get_arc_annotations and get_line_annotations classify a ClothoidSegment as neither an arc nor a straight (today both test for a radius attribute), and a clothoïde annotation getter feeds both renderers
- done-when: a test on the K sample pins an A=… L=… label and two ticks per clothoïde in the DXF modelspace on layers ARC_ARROW and TICKS, and in the plan PDF text
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-025 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-032 — The backend and the SPA form expose clothoid_mode and the four clothoïde and dévers figures
- outcome: DesignConfigIn accepts clothoid_mode (file | compute), clothoid_l_min, devers_max, r_devers_min and r_non_deverse, and the SPA form sends them, prefilled from the selected category
- implements: docs/INVARIANTS.md §18.4 (backend and SPA bullet), §15, §16.1
- done-when: backend/app/schemas.py DesignConfigIn carries the five fields with the engine defaults; a backend test pins that clothoid_mode outside file | compute returns 422
- done-when: the SPA form shows the five fields with labels in src/i18n/en.ts and fr.ts, prefilled per category as r_plan_min is, and a vitest pins that they reach the request
- done-when: frontends/streamlit/ is unchanged
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-027 · area: frontend · machine: box · risk: normal
- milestone: M-roaddesigner-05

### T-033 — AlignmentParser reads a LandXML 1.2 alignment into the same segments as the axe grammar
- outcome: A file whose first non-blank character is < parses as LandXML: Line, Curve and clothoid Spiral become LineSegment, ArcSegment and ClothoidSegment, PKs chained from staStart, coordinates swapped from northing easting to (X, Y)
- implements: docs/INVARIANTS.md §19.1 (every bullet but the docs/samples one)
- done-when: road_designer/axe_parser.py: AlignmentParser.parse() dispatches on the first non-blank character, < to a LandXML reader, anything else to the axe grammar unchanged
- done-when: tests pin a Line, a ccw and a cw Curve, and a Spiral (INF to R and R to INF, spiType clothoid or absent) against their LineSegment, ArcSegment and ClothoidSegment, with the northing easting swap, staStart as PK0 (0 when absent) and a Line with no length chained by its start-end distance
- done-when: tests pin a warning naming the PK for a Start > 0.1 m from the previous End and for a Spiral end curvature > 1 % off its neighbour, and a warning naming the count and the one read when there is more than one Alignment
- done-when: tests pin a ValueError naming the element for no Alignment, an empty CoordGeom, an IrregularLine or Chain child, and another spiType; Profile and Surfaces are ignored
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-06

### T-034 — A LandXML sample of the clothoïde tracé ships, documented, and gives the same stations as its axe file
- outcome: samples/sample_axe_clothoide.xml is the tracé of sample_axe_clothoide.txt, docs/INPUT_FORMAT.md documents the accepted LandXML subset, and build_design runs on it
- implements: docs/INVARIANTS.md §19.1 (docs/samples bullet)
- done-when: samples/sample_axe_clothoide.xml exists and a test pins that its station_points equal those of samples/sample_axe_clothoide.txt within 1 mm
- done-when: a test runs build_design on the XML sample with a synthetic terrain and gets the four files
- done-when: docs/INPUT_FORMAT.md documents the accepted LandXML subset (elements read, northing easting order, what is ignored, what is refused) beside D, C and K
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-033 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-06

### T-035 — REFT_TABLE carries d_arret, h_oeil and h_obstacle, flagged when custom
- outcome: DesignConfig and every preset carry the three stopping-sight-distance figures, each source TO-CONFIRM, and a changed one is a Valeur personnalisée warning
- implements: docs/INVARIANTS.md §19.2 (REFT_TABLE bullet), §19.3 (custom-value bullet), §17.1, §6
- done-when: road_designer/config.py: DesignConfig gains d_arret, h_oeil, h_obstacle; REFT_FIGURES and REFT_TABLE gain d_arret 130/85/50 and h_oeil 1.00, h_obstacle 0.15 for every category, each source TO-CONFIRM
- done-when: a test pins that each preset carries those values and that a changed one yields a Valeur personnalisée warning
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-06

### T-036 — The ligne rouge is checked for stopping sight distance, each shortfall run warned with its PK range
- outcome: road_designer/visibility.py sight_distance_at_pk gives the profile sight distance each way, and each run of shortfalls joins design.tangent_warnings
- implements: docs/INVARIANTS.md §19.2 (sight_distance_at_pk, shortfall and profile-only bullets), §19.3 (warnings bullet)
- done-when: road_designer/visibility.py: sight_distance_at_pk(design, pk, direction) returns the largest s <= d_arret on the profile_sampling grid whose eye-to-obstacle line (h_oeil, h_obstacle above the projet) stays above the projet at every grid PK between
- done-when: tests pin d_arret on a straight grade, a shorter distance on a sharp summit curve matching the parabola within one grid step, and that direction -1 looks down-PK
- done-when: a test pins one warning per run of consecutive shortfalls per direction, in the form Distance de visibilité insuffisante : PK k+mmm à k+mmm, sens croissant|décroissant, n m < d_arret m (REFT CAT_n), and none for a grid PK whose pk + direction·d_arret leaves the alignment
- done-when: the warnings join design.tangent_warnings, so the XLSX Avertissements REFT sheet lists them
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-035 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-06

### T-037 — The backend and the SPA form expose the three sight-distance figures, and the axe upload accepts .xml
- outcome: DesignConfigIn and the SPA form carry d_arret, h_oeil and h_obstacle prefilled per category, and the SPA axe upload accepts .xml beside .txt
- implements: docs/INVARIANTS.md §19.3 (backend and SPA bullet), §15, §16.1
- done-when: backend/app/schemas.py DesignConfigIn carries the three fields with the engine defaults; a backend test pins that they reach the DesignConfig build_design receives
- done-when: the SPA form shows the three fields with labels in src/i18n/en.ts and fr.ts, prefilled per category as r_plan_min is, and a vitest pins that they reach the request
- done-when: the SPA axe file input accepts .xml beside .txt, pinned by a vitest
- done-when: frontends/streamlit/ is unchanged
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-035 · area: frontend · machine: box · risk: normal
- milestone: M-roaddesigner-06

### T-038 — A LandXML spiral first, last or next to another spiral builds, its dévers taken from its own end curvatures
- outcome: devers_at_pk and the §18 clothoïde checks no longer read a missing or spiral neighbour: a ClothoidSegment end with no element beyond it, or a spiral beyond it, takes the dévers state of its own end curvature, so build_design neither crashes nor returns a wrong dévers
- implements: docs/INVARIANTS.md §19.1 (segments follow §17 and §18 bullet), §18.3 (dévers along a clothoïde)
- done-when: tests on LandXML alignments pin that build_design runs with a Spiral last, a Spiral first, and two adjacent Spirals (a reverse S), with no exception
- done-when: a test pins that on a Spiral first or last the dévers at its open end is the state of its own end curvature (crown at curvature 0), and that across two adjacent Spirals the dévers is continuous at their common station
- done-when: the §18.2 file-mode clothoïde warnings and compute mode neither crash nor misread a neighbour on those alignments, pinned by a test
- done-when: §18.3 or §19.1 of CLAUDE.md and docs/INVARIANTS.md states the open-end and spiral-neighbour rule in one sentence
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- note: disc:7, hmdnah review of PR #54: a Line then a Spiral raises IndexError at road_designer/road_design.py:265; a Spiral first reads segs[-1] as its predecessor
- milestone: M-roaddesigner-06
- from: disc:7

### T-039 — config.py carries the ICTAAL and ARP tables and their six presets beside REFT
- outcome: get_preset returns each of the nine presets, the six new ones built from ICTAAL_TABLE and ARP_TABLE with the §20.1 values, every edition and source TO-CONFIRM
- implements: docs/INVARIANTS.md §20.1, §17.1, §6
- done-when: road_designer/config.py gains ICTAAL_EDITION, ARP_EDITION, ICTAAL_TABLE and ARP_TABLE in REFT_TABLE's shape, with the §20.1 table's values for ICTAAL_L1, ICTAAL_L2, ARP_R60, ARP_R80, ARP_T80 and ARP_T100, every edition and source TO-CONFIRM; REFT_TABLE is unchanged
- done-when: get_preset accepts the nine names, standard_of and preset_label return the standard and the label of §20.1, and an unknown name raises ValueError listing the nine
- done-when: a test pins every value of the §20.1 table, the REFT presets unchanged, and standard_of/preset_label for each of the nine
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-07

### T-040 — Warnings, custom values and edition labels name the preset's own standard
- outcome: every category-naming warning, the custom-value warnings, the edition and Valeurs hors lines and the PDF cover's Catégorie row name the standard of cfg.road_category, the REFT presets reading as today
- implements: docs/INVARIANTS.md §20.2, §17.3, §17.4
- done-when: the plan-radius and sight-distance warnings name preset_label(cfg.road_category), e.g. (ICTAAL L2); with a REFT preset each reads as before; the § 18 clothoïde and dévers warnings, which name no category, are unchanged and §20.2 says so
- done-when: custom_value_warnings compares against the preset of cfg.road_category and names it, e.g. Valeur personnalisée : r_summit = 2500 (ARP R80 : 3000)
- done-when: the XLSX, both PDF covers and the DXF cartouche print the edition of the preset's standard (ARP — édition non confirmée while TO-CONFIRM) and Valeurs hors <standard> : n; the PDF cover row reads Catégorie with preset_label and the speed
- done-when: tests pin each of these for one ICTAAL and one ARP preset, and the REFT strings unchanged
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-039 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-07

### T-041 — The CLI, the backend and the SPA form accept the nine presets
- outcome: main.py --category, DesignConfigIn.road_category and the SPA category select accept the nine presets, the SPA grouping them by standard and prefilling every figure from a preset table a test keeps equal to the engine's
- implements: docs/INVARIANTS.md §20.3, §15, §16.1
- done-when: main.py --category accepts the nine names
- done-when: backend/app/schemas.py RoadCategory admits the nine; a backend test pins that ARP_R80 reaches the DesignConfig build_design receives with its preset figures
- done-when: the SPA category select lists the nine grouped by standard, labels in src/i18n/en.ts and fr.ts, prefilling every figure from the chosen preset; a vitest pins one ICTAAL and one ARP prefill and that road_category reaches the request
- done-when: a test compares the SPA preset table with the engine's get_preset values for all nine and fails on any difference
- done-when: frontends/streamlit/ is unchanged
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-039 · area: frontend · machine: box · risk: normal
- milestone: M-roaddesigner-07

### T-042 — config.py carries the chaussée catalogue and chaussee.py designs the structure from traffic and plateforme
- outcome: pavement_structure(cfg) returns the §21.1 catalogue's structure for the §21.2 traffic and plateforme classes, build_design sets it as design.chaussee, and with neither pl_jour nor classe_trafic set no output changes
- implements: docs/INVARIANTS.md §21.1, §21.2, §21.3, §6, §3, §5
- done-when: road_designer/config.py gains CHAUSSEE_EDITION, TRAFFIC_CLASSES (TC1–TC6 from 0, 0.3, 1, 3, 6 and 12 million PL) and CHAUSSEE_TABLE with the 24 structures of the §21.1 table as (matériau, épaisseur en cm) layers top-down, each entry a value and a source in REFT_TABLE's shape, the edition and every source TO-CONFIRM
- done-when: DesignConfig gains pl_jour, taux_croissance (0.04), duree_vie (20), classe_trafic and classe_plateforme, pl_jour and both classes defaulting to None
- done-when: road_designer/chaussee.py pavement_structure(cfg) returns None with neither pl_jour nor classe_trafic set, else a PavementStructure (classe_trafic, classe_plateforme, trafic_cumule, layers, total_cm) with N and the computed class of §21.2, τ = 0 included; build_design sets it as design.chaussee
- done-when: once a structure is designed, a missing or unknown classe_plateforme or an unknown classe_trafic is a ValueError from build_design naming the field and its accepted values; a given classe_trafic differing from the class computed from pl_jour adds one warning to design.tangent_warnings, e.g. Classe de trafic imposée TC3, calculée TC4 (300 PL/j, 4 %, 20 ans)
- done-when: tests pin pl_jour = 300 and P2 with the defaults to TC4 and 6 EB + 12 GBB + 25 GNB (43 cm), every §21.1 table value, the τ = 0 case, the warning, each ValueError, and that with neither field set the samples' sections, cubatures and warnings are unchanged
- done-when: §3 and §5 of CLAUDE.md and docs/INVARIANTS.md list road_designer/chaussee.py
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-08

### T-043 — The XLSX, both PDF covers and every profil en travers name the chaussée structure
- outcome: with a structure designed, the XLSX carries a Structure de chaussée sheet, both PDF covers a Chaussée row, and every profil en travers in PDF and DXF the §21.3 label; with none designed no output changes
- implements: docs/INVARIANTS.md §21.3, §21.1, §9, §8
- done-when: one helper builds the §21.3 label from design.chaussee, e.g. Chaussée TC4 / P2 : 6 EB + 12 GBB + 25 GNB (43 cm)
- done-when: the XLSX gains a sheet Structure de chaussée: one row per layer (Couche, Matériau, Épaisseur (cm)), the total, both classes, pl_jour, taux_croissance, duree_vie, N and the edition, printed Catalogue chaussées — édition non confirmée while TO-CONFIRM
- done-when: both PDF covers' INFORMATIONS PROJET box gains a Chaussée row with the label and the edition
- done-when: each profil en travers PDF page and each DXF PT_xx layout shows the label, on layer PT_TEXT in the DXF
- done-when: tests pin the sheet's rows, the cover row, the PT page text and the PT_TEXT entity for pl_jour = 300 and P2, and that none of them appears with neither pl_jour nor classe_trafic set
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-042 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-08

### T-044 — The CLI, the backend and the SPA form take the chaussée fields
- outcome: main.py's three chaussée flags, DesignConfigIn's five fields and the SPA form's five inputs reach the DesignConfig build_design receives; the Streamlit app designs no chaussée
- implements: docs/INVARIANTS.md §21.3, §15, §16.1
- done-when: main.py gains --pl-jour, --classe-trafic and --classe-plateforme; a test pins that they reach the DesignConfig
- done-when: backend/app/schemas.py DesignConfigIn exposes pl_jour, taux_croissance, duree_vie, classe_trafic and classe_plateforme, the classes admitting TC1–TC6 and P1–P4 or none; a backend test pins that pl_jour = 300 and P2 reach the DesignConfig build_design receives
- done-when: the SPA form exposes the five fields, the two classes as selects with an empty choice, labels in src/i18n/en.ts and fr.ts; a vitest pins that the five reach the request and that the empty choice leaves its class unset
- done-when: frontends/streamlit/ is unchanged
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-042 · area: frontend · machine: box · risk: normal
- milestone: M-roaddesigner-08

### T-045 — build_design rejects an out-of-range pl_jour, duree_vie or taux_croissance and the SPA sends a cleared number as unset
- outcome: with a structure designed, pl_jour < 0, duree_vie not an integer ≥ 1 or taux_croissance ≤ −1 is a ValueError from build_design and a 422 from the backend, each naming the field and its range, and the SPA never posts 0 for a cleared field
- implements: docs/INVARIANTS.md §21.2, §15, §16.1
- done-when: road_designer/chaussee.py raises, through build_design, a ValueError naming the field and its accepted range for pl_jour < 0, duree_vie not an integer ≥ 1 and taux_croissance ≤ −1, only when the structure is designed (pl_jour or classe_trafic set); tests pin each case and that with neither set the same values raise nothing
- done-when: backend/app/schemas.py rejects the same values with a 422 when pl_jour or classe_trafic is set, its detail plain data (type/loc/msg, § 15); a backend test pins duree_vie = 0 with pl_jour = 300
- done-when: the SPA form sends a cleared pl_jour, taux_croissance or duree_vie field as unset, never 0; a vitest pins it
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-08
- from: disc:8

### T-046 — ifc_export.py writes an IFC 4.3 file with the project structure and the horizontal alignment
- outcome: write_ifc(design, path) and to_ifc_bytes(design) write an ISO 10303-21 IFC4X3_ADD2 file with IfcProject, IfcSite, IfcRoad and IfcAlignment Axe, whose IfcAlignmentHorizontal and FootPrint follow every segment, coordinates relative to (E0, N0)
- implements: docs/INVARIANTS.md §22.1, §22.2, §6, §3, §5, §11
- done-when: road_designer/ifc_export.py has write_ifc(design, path) and to_ifc_bytes(design), writing ISO 10303-21 text with FILE_SCHEMA((IFC4X3_ADD2)) and non-ASCII text encoded \X2\…\X0\, with no new dependency
- done-when: IfcProject (Name cartouche.projet, metre and radian units) aggregates IfcSite Site, which aggregates IfcRoad Route; IfcAlignment Axe is aggregated to the project and referenced in the road; an IfcMapConversion to IfcProjectedCRS carries E0 and N0 (PK0 rounded down to ifc_origin_round), no rotation, scale 1
- done-when: DesignConfig gains ifc_filename (road_design.ifc), ifc_origin_round (1000.0) and ifc_crs (None, the CRS name then Système de coordonnées du projet)
- done-when: IfcAlignmentHorizontal nests one IfcAlignmentSegment per segment then one of length 0 (LINE, CIRCULARARC, CLOTHOID with the §22.2 radii), an IfcReferent PK0 carries the start station, and the IfcCompositeCurve of IfcCurveSegment (IfcLine, IfcCircle, IfcClothoid) is the FootPrint representation
- done-when: a test reads the file back with a regular-expression STEP reader and pins, on samples/ and on sample_axe_clothoide.txt: every #n reference resolves, every written X and Y is below 10^4 in absolute value, and the horizontal SegmentLengths sum to end_pk − pk0 within 1 mm
- done-when: §3 and §5 of CLAUDE.md and docs/INVARIANTS.md list road_designer/ifc_export.py and §6 lists the three fields
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: — · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-09

### T-047 — The IFC file carries the ligne rouge as IfcAlignmentVertical and the Axis as an IfcGradientCurve
- outcome: IfcAlignmentVertical nests the ligne rouge as get_z evaluates it, overlapping curves cut and warned per §22.2, and the alignment Axis is an IfcGradientCurve on the horizontal composite curve
- implements: docs/INVARIANTS.md §22.2, §22.3, §7.2, §17.4
- done-when: IfcAlignmentVertical nests CONSTANTGRADIENT segments between curves and PARABOLICARC over each, RadiusOfCurvature = L / (g2 − g1), StartDistAlong = pk − pk0, StartHeight = v_align.get_z, then a segment of length 0
- done-when: where two curves overlap the earlier runs to its end and the later starts there, its StartHeight and StartGradient from its own parabola at that PK, and each overlap adds one warning to design.tangent_warnings, e.g. Ligne rouge IFC : raccordements chevauchants, PK 0+420
- done-when: the Axis representation is an IfcGradientCurve on the IfcCompositeCurve of T-046, its vertical segments IfcCurveSegment on IfcLine and IfcPolynomialCurve
- done-when: a test pins, on samples/ and on sample_axe_clothoide.txt, each vertical StartHeight equal to v_align.get_z(pk0 + StartDistAlong) within 1 mm except at an overlap cut, and the height each vertical segment gives at its midpoint likewise, on a fixture whose REFT floor makes two curves overlap; and the overlap warning on that fixture
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-046 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-09

### T-048 — The IFC file carries the chaussée as an IfcCourse with a triangulated face set
- outcome: IfcCourse Chaussée (PAVEMENT) is contained in the road, its Body one open IfcTriangulatedFaceSet through bord gauche, axe and bord droit of the projet at every dense PK
- implements: docs/INVARIANTS.md §22.2, §18.3, §21.3
- done-when: IfcCourse Chaussée with PredefinedType PAVEMENT is contained in IfcRoad Route, its Description the §21.3 label when design.chaussee is set and absent otherwise
- done-when: its Body is one open IfcTriangulatedFaceSet: 3 points per dense PK (bord chaussée gauche, axe, bord chaussée droit, the §18.3 dévers applied about z_axis), 4 triangles between two consecutive PKs
- done-when: a test pins on samples/ the point count 3·N and triangle count 4·(N−1) for N dense PKs, the axis point Z equal to v_align.get_z within 1 mm, each bord Z equal to the projet section edge within 1 mm on a curve with dévers, and the Description with and without a chaussée
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-046 · area: backend · machine: box · risk: normal
- milestone: M-roaddesigner-09

### T-049 — build_design, the CLI, the backend and the SPA deliver the IFC file
- outcome: build_design writes the IFC after the XLSX under the stage IFC and returns ifc, the CLI prints its path, the backend serves GET /designs/{id}/files/ifc and the SPA offers its download with the stage mapped
- implements: docs/INVARIANTS.md §22.3, §15, §16.1
- done-when: build_design calls progress(IFC) and writes cfg.ifc_filename after the XLSX, returning its path under ifc; a test pins the key, the file and the stage order
- done-when: main.py prints the IFC path beside the other outputs
- done-when: backend GET /designs/{id}/files/ifc streams it as application/x-step; a backend test pins the status, media type and the ISO-10303-21 header
- done-when: the SPA adds an IFC download and maps the stage IFC in both i18n tables; a vitest pins the download link and the stage label
- done-when: frontends/streamlit/ is unchanged
- done-when: bash scripts/verify.sh passes
- verify: bash scripts/verify.sh
- depends-on: T-046 · area: frontend · machine: box · risk: normal
- milestone: M-roaddesigner-09

## Discovered

- 2026-11-27 disc:1 parked backend/app/routers/preview.py:9 — preview.py docstring still calls return_design the one additive engine hook; T-004 added progress as a second (harm: none, by hmdnah)
- 2026-11-29 disc:2 closed PR #35 THIRD-PARTY-NOTICES.md — vitest ^2.1.9 (MIT, devDependency added by T-009) has no row in THIRD-PARTY-NOTICES.md; happy-dom has one, so the file is inconsistent about dev-only deps (harm: none, by brahim)
- 2026-11-29 disc:3 parked frontends/react/tests/jobStatus.test.ts:69 — The §16.1 literal-scan test drops any JSX text containing = ; ( ) & |, so a reintroduced literal like 'Molette = zoom · glisser = déplacer' passes (hmdnah review of PR #29). (harm: none, by brahim)
- 2026-11-29 disc:4 row T-018 frontends/react/index.html — index.html loads Google Fonts stylesheets, sending each visitor's IP to Google before any consent; §16.2 promises no third-party load (zayd, PR #30). (harm: legal, by brahim)
- 2026-11-30 disc:5 parked docs/INVARIANTS.md:204 — docs/INVARIANTS.md and CLAUDE.md §3/§15 still name Cloudflare Pages as the SPA host and call wrangler.toml a Cloudflare Pages config, while wrangler.toml configures a Worker with [assets] and §16.5 (PR #34) now names the Worker's SPA fallback (harm: none, by hmdnah)
- 2026-11-30 disc:6 parked THIRD-PARTY-NOTICES.md — frontends/react/package-lock.json carries caniuse-lite (CC-BY-4.0, dev-only via autoprefixer/browserslist), which THIRD-PARTY-NOTICES.md does not list, though CLAUDE.md §11 asks for an entry for each non-permissive dependency (harm: none, by hmdnah)
- 2026-12-10 disc:7 row T-038 road_designer/road_design.py:265 — devers_at_pk assumes a ClothoidSegment has a neighbour on both sides (true for the axe grammar, §18.1), but a LandXML alignment (§19.1, PR #54) may end or start with a <Spiral>: one ending with a Spiral raises IndexError at segs[i + 1] (build_design crashes at the last station), one starting with a Spiral silently reads segs[-1], the last element, as its predecessor; reproduced by a reviewer probe (Line+Spiral INF->200 ccw, devers_at_pk at PK 130) on PR #54 head 2220577; §19.1 does not say whether such a Spiral is a parse error, as §18.1 makes a first/last/adjacent K (harm: user, by hmdnah)
- 2026-12-11 disc:8 row T-045 road_designer/chaussee.py:50 — A non-positive duree_vie (the SPA posts 0 when the field is cleared) or pl_jour is not rejected: N = 0 picks TC1, the weakest structure, silently; §21.2 should make it a ValueError naming the field (found by hmdnah reading PR #68) (harm: user, by brahim)

## Parked

- 2026-11-27 The React app builds on tailwindcss 4 — frontends/react uses tailwindcss 4 with @tailwindcss/postcss, its postcss.config.js and tailwind config migrated, and the UI renders as before · implements: docs/INVARIANTS.md §15 frontends/react/ — Vite + React + TypeScript + Tailwind
- 2026-11-27 The React app builds on vite 8 with a vite-8-compatible @vitejs/plugin-react — frontends/react pins vite 8.x and an @vitejs/plugin-react whose peer range includes it, in one lockfile, and the build output is unchanged in shape · implements: docs/INVARIANTS.md §15 frontends/react/ — Vite + React + TypeScript + Tailwind
