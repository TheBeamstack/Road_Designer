# INVARIANTS.md — what is true of *this* repository

The turn protocol is org-wide and lives in `$DIWAN/AGENTS.md`. This file is the product reference that
used to be the root `AGENTS.md`, moved here when the repo adopted that protocol (only its own paths updated; diwan
`docs/STUB-TEMPLATE.md`, "move it first"): what Road Designer is, the rules its code keeps (§ 4–§ 11),
and its history. `CLAUDE.md` at the root holds the same text for Claude Code sessions. Paths, the gate
command and the git identity are in `.agent.toml`.

---

# Road-Designer V 1.0

A Python application (with a react frontend) that produces BET-grade civil-engineering road-design deliverables (tracé en plan, profil en long, profils en travers, tableau, cubatures, diagramme de Bruckner, cartouches A1) from a terrain database and a horizontal alignment file.

Target user: a road-design civil engineer working in a Bureau d'Études Techniques (BET), Maghreb context, following Moroccan REFT standards (or equivalent ARP/ICTAAL). All on-drawing labels are in French.

Deployment: three independent surfaces share the one `road_designer/` engine — a Streamlit Community
Cloud app (`frontends/streamlit/`), a React SPA on Cloudflare Pages (`frontends/react/`) backed by a
FastAPI service on Hugging Face Spaces (`backend/`), and the local CLI (`python main.py`). See
[§ 15](#15-deployment-architecture--three-surfaces).

---

## Table of contents

1. [What the tool does](#1-what-the-tool-does)
2. [Vocabulary](#2-vocabulary)
3. [Repository layout](#3-repository-layout)
4. [Data flow](#4-data-flow)
5. [Module breakdown](#5-module-breakdown)
6. [DesignConfig — the configuration contract](#6-designconfig--the-configuration-contract)
7. [Core algorithms](#7-core-algorithms)
8. [DXF layer convention](#8-dxf-layer-convention)
9. [PDF rendering contract](#9-pdf-rendering-contract)
10. [Streamlit Cloud non-negotiables](#10-streamlit-cloud-non-negotiables)
11. [Conventions for future sessions](#11-conventions-for-future-sessions)
12. [Bug history (C1–C8 + Issues)](#12-bug-history-c1c8--issues)
13. [Roadmap status](#13-roadmap-status)
14. [Version](#14-version)
15. [Deployment architecture — three surfaces](#15-deployment-architecture--three-surfaces)
16. [V 1.0.1 — interface language, consent, newsletter ask](#16-v-101--interface-language-consent-newsletter-ask)
17. [V 1.1.0 (part 1) — cited REFT figures, plan radii, custom values](#17-v-110-part-1--cited-reft-figures-plan-radii-custom-values)
18. [V 1.1.0 (part 2) — clothoïdes and dévers](#18-v-110-part-2--clothoïdes-and-dévers)
19. [V 1.1.0 (part 3) — LandXML import and stopping sight distance](#19-v-110-part-3--landxml-import-and-stopping-sight-distance)
20. [V 1.2.0 (part 1) — ICTAAL and ARP presets](#20-v-120-part-1--ictaal-and-arp-presets)
21. [V 1.2.0 (part 2) — dimensionnement de chaussée](#21-v-120-part-2--dimensionnement-de-chaussée)
22. [V 1.2.0 (part 3) — export IFC 4.3](#22-v-120-part-3--export-ifc-43)
23. [V 1.3.0 (part 1) — ouvrages hydrauliques (buses, dalots)](#23-v-130-part-1--ouvrages-hydrauliques-buses-dalots)

---

## 1. What the tool does

```
Inputs                                                       Outputs
─────────────────────────────────────────────────────        ─────────────────────────
terrain CSV  (X, Y, Z points)                                road_design.dxf
axe file     (segments droits D + courbes C: XC, YC, R)       • Tracé en plan
DesignConfig (REFT category, road width, talus, scales, …)    • Profil en long
cartouche    (company_name [mandatory], projet, BET, …)       • Tableau (7 rows)
                                                              • Pentes & rampes
       │                                                      • Curvature diagram
       ▼                                                      • Diagramme de Bruckner
                                                              • Paperspace layouts:
  RoadDesign ──► VerticalAlignment ──► cross_section.py         PLAN_xx (A1), PT_xx
       │                ↓                       ↓                with cartouche block
       │           SLSQP-optim                 polygon
       │           PVIs                        cut/fill        tableau_profil_en_long.xlsx
       │                                       areas             • 14 columns
       ▼                                                          • TOTAUX footer
  TerrainModel  (TIN + KDTree fallback)                           • REFT-warnings sheet
       │
       ▼                                                       plan_par_sections.pdf
  cubature.py    (average end-area + Bruckner)                  • A1 landscape, one
       │                                                          page per sheet_length_pk
       ▼                                                       profils_en_travers.pdf
  dxf_export.py + pdf_direct.py + excel_export.py               • A4 portrait, one
                                                                  page per cross-section
                                                                Both PDFs prepend a
                                                                **BET-cartouche-style
                                                                cover page** and carry a
                                                                **company-name header**
                                                                on every page.
```

The vertical alignment (ligne rouge) is **optimised** — not hand-traced. PVIs are placed where the smoothed TN curvature changes by more than `max_grade_change`, then SLSQP minimises `Σ |Z_projet − Z_TN|` over the dense PK grid, subject to three engineering constraints:

1. `|grade| ≤ max_pente` between every consecutive pair of PVIs.
2. Each parabolic curve must fit inside the available tangent: `L = R·|Δg|` ≤ `safety_factor × min(prev, next tangent)`.
3. The **straight portion** between the end of one curve (PVT) and the start of the next (PVC) must be at least `min_straight_tangent` metres.

Vertical curves are symmetric parabolas with a per-PVI radius (K-value): the **maximum feasible radius**, capped by `max_radius`, floored by REFT minimum for the curve type (`r_summit` for crest, `r_sag` for sag).

---

## 2. Vocabulary

| Term | Meaning |
|---|---|
| **PK** | Point Kilométrique — chainage along the axis, in metres. The primary independent variable for everything that isn't the plan view. |
| **Tracé en plan** | Plan view of the alignment (straights + arcs, sometimes clothoids). |
| **Profil en long** | Longitudinal profile — TN (ground) and projet (designed road) elevation vs PK. |
| **Profil en travers** | Cross-section — perpendicular slice at a given PK showing TN, chaussée, accotements, fossés, talus. |
| **Ligne rouge** | The vertical alignment of the projet (red line on the profile drawing). |
| **PVI** | Point of Vertical Intersection — where two tangent grades meet. Apex of each parabolic vertical curve. |
| **PVC / PVT** | Point of Vertical Curvature / Tangency — start and end of a vertical curve. |
| **K-value** | `K = L / |Δg|` (m per %). The code names this `R_SUMMIT` / `R_SAG`, treating R and K interchangeably. |
| **Sommet / Cuvette** | Summit (crest, Δg < 0) / sag (Δg > 0) vertical curve. |
| **Déblai / Remblai** | Cut / fill. Code abbreviates `Déb` / `Remb`. |
| **Cubature** | Earthwork volume (m³) between two consecutive cross-sections. |
| **Diagramme de Bruckner** | Mass-haul diagram: `M(PK) = Σ (V_remblai − V_déblai)` from origin to PK. |
| **Cartouche** | Title block on a paper sheet (project, BET, designer, échelle, n° de plan, indice, date). |
| **Dévers** | Superelevation — transverse slope of the chaussée in curves. |
| **REFT** | Recueil d'Études Techniques Fondamentales — Moroccan road design standard catalogue. |
| **BET** | Bureau d'Études Techniques — engineering consultancy that issues the deliverable. |
| **TN** | Terrain Naturel — existing ground surface. |
| **Tangente droite** | The straight portion of the ligne rouge between two vertical curves (between PVT_i and PVC_{i+1}). |

---

## 3. Repository layout

Current layout (everything below is committed). See [§ 15](#15-deployment-architecture--three-surfaces)
for how `backend/` and `frontends/` fit into the three-surface deployment story.

```
Road_designe/
├── CLAUDE.md                      ← this reference, for Claude Code sessions (copy: docs/INVARIANTS.md)
├── AGENTS.md                      ← stub: the turn protocol is diwan's (`.agent.toml`)
├── README.md / README.fr.md       ← user-facing intro (English default + French, language nav at top)
├── DEPLOYMENT.md                  ← beginner-oriented step-by-step deploy guide (see § 15)
├── LICENSE NOTICE THIRD-PARTY-NOTICES.md LICENSING.md CONTRIBUTING.md
│                                  ← Beamstack Community License 1.1 + attribution / contributor terms (see § 11)
├── brand/                         ← Beamstack logo + usage rules for the attribution mark
├── Dockerfile                    ← backend image; build context = repo root; listens on ${PORT:-7860}
├── .dockerignore / .gcloudignore  ← keep the backend build context small (Docker / Cloud Build); .gcloudignore
│                                    only matters if the backend is later promoted to Cloud Run (§ 15 Part G)
├── requirements.txt               ← pinned, Python 3.12 target (engine + CLI + Streamlit)
├── .streamlit/config.toml         ← MUST live here at repo root, not under frontends/streamlit/ — Streamlit
│                                    Community Cloud only reads a config file from the repo root (§ 15)
├── .gitignore                     ← *.dxf, *.xlsx, *.pdf, Road_venv/, .venv/, output/
├── .github/
│   └── workflows/
│       └── ci.yml                 ← runs scripts/verify.sh on every PR and on main
├── deploy/
│   └── keep-alive/                ← user-level systemd .service + .timer pinging the backend's /health every
│                                    20-120 min at random, run on box 1; NOT for Cloud Run with
│                                    --no-cpu-throttling (§ 15 Keep-alive, Part E vs G)
│
├── main.py                        ← CLI entry point (unchanged)
│
├── road_designer/                 ← installable package (the engine — see constraints in § 15)
│   ├── __init__.py                ← public API exports
│   ├── config.py                  ← @dataclass DesignConfig + REFT_CAT_1/2/3
│   ├── mnt_engine.py              ← TerrainModel (TIN + KDTree fallback)
│   ├── axe_parser.py              ← LineSegment, ArcSegment, AlignmentParser
│   ├── geometry_engine.py         ← normal, offset, rotation primitives
│   ├── design_logic.py            ← VerticalAlignment (parabolic curves)
│   ├── road_design.py             ← RoadDesign orchestrator + build_design()
│   ├── cubature.py                ← per-segment volumes + Bruckner curve
│   ├── cross_section.py           ← TypicalSection + per-PK section + cut/fill polygons
│   ├── dxf_export.py              ← DXF assembly (modelspace + paperspace)
│   ├── pdf_direct.py              ← direct-matplotlib PDF (replaces pdf_export.py)
│   ├── pdf_export.py              ← legacy ezdxf-based PDF (kept for backward compat)
│   ├── excel_export.py            ← XLSX/CSV writers
│   ├── visibility.py              ← stopping sight distance on the ligne rouge (§ 19.2)
│   ├── chaussee.py                ← chaussée structure from traffic and plateforme (§ 21.2)
│   ├── ifc_export.py              ← IFC 4.3 file of the tracé, written as plain STEP text (§ 22)
│   └── samples_api.py             ← sample-file paths + synthetic-terrain wrapper
│
├── samples/                       ← shipped sample data (gitignored exceptions)
│   ├── sample_axe.txt
│   ├── sample_terrain.csv
│   └── synth_terrain.py           ← synthetic-terrain generator (CLI + lib)
│
├── docs/
│   ├── INPUT_FORMAT.md            ← axe + CSV grammar with annotated example
│   └── LINKEDIN_POST.md           ← marketing copy for the V 1.0 launch
│
├── tests/                         ← pytest suite (engine tests, unchanged by the frontend work)
│   ├── conftest.py                ← shared fixtures (axe_path, terrain_path, design)
│   ├── test_axe_parser.py         ← D+C grammar, station continuity, sampling
│   ├── test_vertical_alignment.py ← parabolic continuity, REFT floor, C6
│   ├── test_cubature.py           ← area sign, h=0 split, balance, Bruckner
│   ├── test_geometry.py           ← normal, offset, rotation round-trip
│   ├── test_layout.py             ← profile-below-plan, monotonic PK, V scale
│   └── test_pdf_contract.py       ← company_name required, PT scale picker, vertical grids
│
├── output/                        ← gitignored, local CLI dumps here
│
├── backend/                       ← FastAPI app (deploys to Hugging Face Spaces; Google Cloud Run is the
│                                    documented later-promotion path, see § 15 Part G)
│   ├── app/
│   │   ├── main.py                ← FastAPI() instance, CORS via ALLOWED_ORIGIN env var, lifespan cleanup
│   │   ├── schemas.py             ← Pydantic mirrors of DesignConfig/TypicalSection/CartoucheInfo
│   │   ├── jobs.py                ← in-memory job store + ThreadPoolExecutor runner, 30-min TTL sweep
│   │   └── routers/
│   │       ├── designs.py         ← POST /designs, GET /designs/{id}, GET /designs/{id}/files/{kind}
│   │       ├── preview.py         ← GET /designs/{id}/preview (plan/profile/Bruckner JSON for the SPA)
│   │       └── health.py          ← GET /health (also pinged by the deploy/keep-alive/ timer)
│   ├── requirements.txt           ← fastapi/uvicorn/pydantic + engine deps, pinned; no streamlit
│   └── tests/                     ← pytest + httpx, reuses tests/conftest.py's fixtures
│   (the backend Docker image is built from the repo-root Dockerfile above)
│
└── frontends/
    ├── streamlit/                 ← MOVED from repo root (git mv), behavior unchanged
    │   ├── app.py                 ← sys.path fixed up to resolve the repo root + docs/ path
    │   └── .streamlit/
    │       └── config.toml        ← maxUploadSize = 20 MB, light theme
    │
    └── react/                     ← NEW — Vite + React + TypeScript + Tailwind (deploys to Cloudflare Pages)
        ├── src/                    ← DesignForm, JobStatusPanel, PreviewPanel, from-scratch SVG chart
        ├── package.json
        ├── wrangler.toml           ← Cloudflare Pages config (optional CLI-deploy path)
        └── .env.example            ← VITE_API_BASE_URL placeholder (build-time only, see § 15)
```

---

## 4. Data flow

```
       ┌──────────────────┐   parse    ┌────────────────────┐
       │   axe.txt        │ ─────────► │  AlignmentParser   │──┐
       └──────────────────┘            └────────────────────┘  │
                                                                │ segments[]
                                                                │ station_points[]
       ┌──────────────────┐   load     ┌────────────────────┐  │
       │ terrain_db.csv   │ ─────────► │   TerrainModel     │  │
       └──────────────────┘            │  (TIN + KDTree)    │  │
                                       └────────────────────┘  │
                                                  ▲             │
                                                  │ query_z(x,y)│
                                                  │             ▼
                                       ┌─────────────────────────────────┐
                                       │           RoadDesign            │
                                       │                                 │
                                       │ 1. station_vertices (PK,X,Y)    │
                                       │ 2. plan rotation start→end      │
                                       │ 3. dense sampling of axis       │
                                       │ 4. TN at every dense PK         │
                                       │ 5. generate_optimized_pvis()    │
                                       │       └─SLSQP w/ constraints    │
                                       │ 6. VerticalAlignment(pvis,…)    │
                                       │ 7. Z_projet at every PK         │
                                       └────────────┬───────────┬────────┘
                                                    │           │
                                                    ▼           ▼
                                       ┌───────────────────┐  ┌────────────────┐
                                       │  cross_section.py │  │  cubature.py   │
                                       │   per-PK section  │  │  (consumes the │
                                       │   + cut/fill      │  │   per-PK cut & │
                                       │   polygons        │  │   fill areas)  │
                                       └────────┬──────────┘  └────────┬───────┘
                                                │                      │
                ┌───────────────────────────────┴──────┬───────────────┘
                ▼                                      ▼
      ┌──────────────────┐                ┌────────────────────────┐
      │   dxf_export.py  │                │     pdf_direct.py      │
      │ • modelspace     │                │ • cover (BET cartouche)│
      │ • PLAN_xx (A1)   │                │ • plan_par_sections.pdf│
      │ • PT_xx (A4)     │                │ • profils_en_travers.pdf│
      └──────────────────┘                └────────────────────────┘
                │
                ▼
      ┌──────────────────┐
      │ excel_export.py  │
      │ • 14 columns     │
      │ • TOTAUX footer  │
      │ • REFT warnings  │
      └──────────────────┘
```

Single entry point: `road_designer.road_design.build_design(cfg, axe_path, terrain_path, out_dir) → dict`. Used by both `main.py` (CLI) and `app.py` (Streamlit).

---

## 5. Module breakdown

### `road_designer/config.py` (≈ 200 lines)

Three dataclasses:

- **`TypicalSection`** — cross-section description: chaussée width, crown slope, accotement width/slope, ditch depth/width, talus H/V for cut and fill.
- **`CartoucheInfo`** — title-block fields. `company_name` is mandatory; the build refuses to start if it is empty (validated in `build_design`).
- **`DesignConfig`** — top-level config. Holds REFT category & speed, horizontal alignment params, vertical alignment minima + the new `min_straight_tangent` and the renamed `vertical_band_ratio` (the ex-`smothing_factor` typo), drawing scales, plan-view annotation sizes, cross-section settings (with `cross_section_extent: Optional[float] = None` resolving to `1.5 × road_width`), Bruckner row sizing, paperspace layout, embedded `CartoucheInfo`, and the four PDF scale knobs.

Three preset constants:

- **`REFT_CAT_1`** = `DesignConfig()` defaults — 80–100 km/h, R_summit ≥ 3000, R_sag ≥ 1500, max_pente = 6 %.
- **`REFT_CAT_2`** — 60–80 km/h, R_summit ≥ 1500, R_sag ≥ 1000, max_pente = 7 %.
- **`REFT_CAT_3`** — 40–60 km/h, R_summit ≥ 750, R_sag ≥ 500, max_pente = 8 %.

`get_preset(name)` returns a deep copy so callers can mutate freely.

### `road_designer/mnt_engine.py` (≈ 55 lines)

`TerrainModel(csv_path)`:
- Loads a CSV with `X, Y, Z` columns (raises `ValueError` if missing).
- Builds a Delaunay TIN with `scipy.interpolate.LinearNDInterpolator`.
- Builds a `scipy.spatial.cKDTree` for nearest-neighbour fallback.
- `query_z(x, y)` returns the TIN-interpolated Z, falling back to NN with a one-time warning per out-of-hull query.
- `query_z_many(xs, ys)` is the vectorised form, identical point by point; `RoadDesign` uses it for vertex and dense TN.
- `bounds` returns the point-cloud envelope.

### `road_designer/axe_parser.py` (≈ 230 lines)

Two segment classes and a parser:

- **`LineSegment(start, end, start_pk, end_pk)`** — straight; `point_at_distance(d)`, `direction_at_distance(d)`, `normal_at_distance(d)`.
- **`ArcSegment(start, end, center, radius, start_pk, end_pk, length)`** — circular arc; signed radius (positive = left turn, negative = right turn). The sweep angle is recovered from cross/dot of the start/end radial vectors; a warning is emitted if the computed arc length disagrees with the given length by more than 0.1 m.
- **`AlignmentParser(filename).parse()`** — reads a Moroccan-style axe file. First line is `PK0 X0 Y0`. Then repeating `D{n}` (straight) or `C{n}` (curve with `XC`, `YC`, `R` lines) blocks, each terminated by the end station.
- **`sample_points(step)`** — dense PK-uniform sampling along all segments. The last sample of each segment is **anchored to `seg.end_pk`** to prevent sub-mm non-monotonicities at segment boundaries (regression test pins this).

### `road_designer/geometry_engine.py` (≈ 55 lines)

Pure NumPy helpers used by plan rendering and cross-section sampling:
- `compute_normal(dx, dy)` — unit left-hand normal.
- `offset_points(axis, road_width)` — left/right edge polylines.
- `cutting_line_points(axis_point, normal, length)` — endpoints of a cross-section indicator.
- `rotate_points(points, angle)` / `rotate_vector(v, angle)` — 2D rotations.

### `road_designer/design_logic.py` (≈ 155 lines)

`VerticalAlignment(pvi_list, min_summit, min_sag, safety_factor=0.95, target_mode="max", max_radius=None)`:
- `_compute_curves()` walks consecutive grade pairs, picks per-PVI radius:
  - `R_max = safety_factor × min(prev_tangent, next_tangent) / |Δg|`
  - `R = max(R_max, REFT_minimum)` — floored, with a warning when REFT min wins.
- `get_z(pk)` returns the projet elevation. Inside a curve it evaluates the parabola `y = y_PVC + g1·x + (g2−g1)/(2L) · x²`; on a tangent it does linear interpolation between PVIs; outside the alignment it clamps to the endpoints. `get_z_array(pks)` is the same evaluation over an array, used by the SLSQP objective.
- `check_curve_overlap(min_straight_tangent)` — returns a list of human-readable warnings when adjacent curves leave less than `min_straight_tangent` of actual straight between them. Used by the build to surface C6 violations in the XLSX REFT-warnings sheet.

### `road_designer/road_design.py` (≈ 470 lines)

The orchestrator. `RoadDesign(terrain_csv, axe_txt, cfg)`:
1. Parses axe + loads terrain.
2. Computes the plan rotation (`road_angle = atan2(dy, dx)` from start to end) — drawing-only; never propagates to PK math.
3. Builds the **PK-based axis X** (`pk_axis_x = (vert_pks − pk0) × h_scale`) — the C1/C2 fix.
4. Samples TN at every dense PK.
5. Runs `generate_optimized_pvis()` — picks PVI candidates from a smoothed TN (UnivariateSpline) where curvature exceeds `max_grade_change`, then SLSQP-optimises their elevations under the three constraints.
6. Builds the `VerticalAlignment`, surfaces C6 warnings via `check_curve_overlap`.
7. Computes `vert_proj_z` via `v_align.get_z(pk)` at every station (C2 fix — never interpolate the rotated-X profile line).
8. Provides public APIs: `get_plan_axis`, `get_plan_edges`, `get_arc_annotations`, `get_line_annotations`, `get_profile_data`, `get_rappel_segments`, `get_table_data`. The table's `col_x` is the PK-based X (C1), `cote_proj` is recomputed from `v_align.get_z` (C2).

`build_design(cfg, axe_path, terrain_path, out_dir)`:
- Validates `cfg.cartouche.company_name` is non-empty (raises `ValueError` otherwise).
- Builds the design.
- Computes cross-sections with `all_sections(design)` (Step 7), once: `write_dxf` and the PT PDF reuse `design.sections`.
- Computes cubatures with `compute_cubatures(design)` — automatically uses the polygon-true areas (Step 7b) because `design.section_areas` is now populated.
- Writes DXF, XLSX, IFC, plan PDF, PT PDF.
- Returns `{dxf, xlsx, pdf_plan, pdf_pt, ifc, warnings}`.

### `road_designer/cubature.py` (≈ 190 lines)

Three exports:

- **`area_plateforme(h, road_width, m_deb, m_rem)`** — fallback signed area `h × (W + |h|×m)`, used when no polygon area is available.
- **`_segment_volume(h1, h2, a1, a2, dpk)`** — returns `(V_deb, V_rem)` for one segment using the **moyenne des aires** method. **Critically:** when `h1` and `h2` have opposite signs, the segment is **split at the h = 0 crossing** so cut and fill are not mixed in the same average — without this, Bruckner extrema are smeared.
- **`compute_cubatures(design)`** — returns a `CubatureResult` (h per vertex, signed area per vertex, V_deb/V_rem per segment + cumulative, `bruckner = V_rem_cum − V_deb_cum`, totals, balance). When `design.section_areas` is populated by `cross_section.py`, the **signed polygon area** `fill_area − cut_area` from the actual cross-section polygon replaces the plateforme approximation per PK (the Step 7b swap).

### `road_designer/cross_section.py` (≈ 330 lines)

Two dataclasses and three helpers:

- **`CrossSectionResult`** — `pk`, `tn_polyline [(t, z)]`, `proj_polyline [(t, z)]`, `cut_polygons`, `fill_polygons`, `cut_area`, `fill_area`, `z_axis_proj`, `z_axis_tn`, `projet_break_points [(t, z, label)]`.
- **`build_projet_polyline(ts, z_axis)`** — full projet polyline from the `TypicalSection`: axis → chaussée (with crown slope) → accotement → ditch (triangular: berge → fond → berge) symmetrically left/right.
- **`_extend_talus(t_start, z_start, side, hv_ratio, going_down, tn_t, tn_z, max_extent)`** — extends the talus outward from the outer ditch berge until it meets TN. Uses a sign-change scan on the parametric `(t, z)` of the talus minus TN-interpolated at `t`. Falls back to the extent endpoint when no crossing is found in `max_extent` metres.
- **`_cut_fill_polygons(tn_t, tn_z, proj_t, proj_z)`** — merges the t-grids of TN and projet, walks groups of same-sign `h = z_pj − z_tn`, **inserts zero-crossings** at boundaries, returns ordered polygons (projet → TN reversed) for each group. Areas computed via shoelace.
- **`section_at_pk(design, pk)`** — assembles the whole thing: finds the axis point and tangent at `pk`, samples TN perpendicularly on `±extent` (where `extent = cfg.cross_section_extent or 1.5 × cfg.road_width`), builds projet, closes talus, computes polygons + areas.
- **`all_sections(design)`** — one section per station vertex (filtered by `cfg.cross_section_step_pk`).

### `road_designer/dxf_export.py` (≈ 1050 lines)

`write_dxf(design, out_path)` builds the DXF in this order:
1. **Modelspace plan** — axis, edges, arc + straight annotations with ticks, cutting lines, profile-number bubbles.
2. **Modelspace profile** — TN polyline (dense), projet polyline (dense), cut/fill labels (`Remb=…m`, `Déb=…m`) rotated 45°, vertical guides linking each profile vertex down to the top of the table (perfectly vertical because `pk_axis_x` is shared — the Issue 1 fix).
3. **Modelspace table** — 7 rows (Profil n° / Distance Partielle / Distance Cumulée / Cote TN / Cote Projet / Pente / Cubatures Déb/Remb), title column on the left, totals box on the right. Rows 2/3/4 have a height of 21.0 drawing units (the user-requested ×1.4 over the original 15) so rotated-90° text fits.
4. **Modelspace curvature diagram** — bumps for each parabolic curve + slope-and-length labels for straights.
5. **Modelspace Bruckner** — mass-haul curve below the curvature diagram, baseline at M=0, dashed leaders at local extrema, balance verdict ("Excédent → évacuer" / "Déficit → emprunter").
6. **Paperspace `PT_001..PT_M`** — one A4 portrait layout per cross-section (Step 7).
7. **Paperspace `PLAN_01..PLAN_N`** — one A1 landscape layout per `cfg.sheet_length_pk` window with a CARTOUCHE block (Step 8).

The 24-entry `LAYERS` dict at the top of the module is the single source of truth for layer names + colour indices.

### `road_designer/pdf_direct.py` (≈ 1050 lines)

The current PDF renderer. **Does not round-trip through `ezdxf.addons.drawing`** — that backend was slow and dropped labels. Instead, it draws every page directly from `RoadDesign` data using matplotlib primitives. Vector output, infinite zoom, true text fidelity.

Key entry points:
- `write_plan_pdf(_, out_path, design)` and `to_plan_pdf_bytes(_, design)` — A1 landscape, one page per `cfg.sheet_length_pk` window. Each page has: company header band → plan view (top half, rotated coords) → profile + 7-row table + grade diagram band + Bruckner band (bottom half, PK coords with perfectly-vertical guides).
- `write_pt_pdf(_, out_path, design)` and `to_pt_pdf_bytes(_, design)` — A4 portrait, one page per cross-section. Each page has: company header → "Profil en travers PK …" title + axis cotes stats → drawing area (centred horizontally, anchored near the top) → footer with cut/fill areas + scales label.
- `_cover_page(pdf, design, title, page_size_in, n_pages)` — **the professional BET-cartouche-style cover**: large company name at top with red accent line → "DOSSIER DE PROJET" pill badge → project-title box → INFORMATIONS PROJET grid → CUBATURES box with horizontal bar chart → 4-cell footer strip (N° plan / Indice / Date / Pages) → footer line. Sizing adapts to A4 vs A1.
- `_draw_company_header(fig, design, page_title, page_n, page_total)` — top-of-page band on every non-cover page: company name (bold left), project + indice (centered), document title + page n/N + date (right), thin red separator.

PT scale resolution — `_pick_pt_scales(t_range, z_range, user_scale_h, user_scale_v)`:
- If user provides `user_scale_h`, use it verbatim; else pick the smallest scale from `[20, 25, 50, 100, 125, 150, 200, 250, 300, 400, 500, 750, 1000, 1500, 2000]` whose data span fits `_PT_DRAW_W_MM`.
- If user provides `user_scale_v`, use it verbatim; else `scale_v = scale_h` (1:1 ratio — default for the picker mode).
- Returns `(scale_h, scale_v, width_mm, height_mm)`.

Auto-cap (in `_render_pt_page`): if the user-forced scales produce a drawing bigger than the A4 useable body (`_PT_DRAW_W_MM = 200` × `_PT_DRAW_H_MM = 235` mm), the renderer ratchets the affected axis to fit and prepends `(échelle ajustée pour A4)` to the footer scales label.

### `road_designer/excel_export.py` (≈ 150 lines)

- `to_dataframe(design)` — 14 columns: Profil, PK, Distance Partielle, Cote TN, Cote Projet, h, Pente entrante, Dévers gauche, Dévers droit, V Déblai segment, V Remblai segment, V Déblai cumulé, V Remblai cumulé, Bruckner M(PK).
- `write_xlsx(design, path)` — openpyxl writer, frozen header, auto-widened columns, TOTAUX footer (Σ Déblai, Σ Remblai, Bilan), platform-mode note. Second sheet "Avertissements REFT" lists every `tangent_warning` from the design.
- `write_csv(design, path)` — UTF-8-BOM, semicolon-separated, Excel-FR-friendly.
- `to_xlsx_bytes(design)` — in-memory variant for the Streamlit downloader.

### `road_designer/visibility.py` (≈ 80 lines)

- `sight_distance_at_pk(design, pk, direction)` and `sight_distance_warnings(design)` — § 19.2.

### `road_designer/chaussee.py` (≈ 80 lines)

- `pavement_structure(cfg)` → `PavementStructure` or `None`, and `chaussee_warnings(cfg)` — § 21.2.

### `road_designer/ifc_export.py` (≈ 300 lines)

- `write_ifc(design, path)` and `to_ifc_bytes(design)` — § 22.

### `road_designer/samples_api.py` (≈ 80 lines)

- `sample_axe_path()` / `sample_terrain_path()` — `Path` objects to the bundled samples.
- `sample_axe_bytes()` / `sample_terrain_bytes()` — for the Streamlit UI when streaming to a tempdir.
- `generate_synthetic_terrain(axe_path, out_path, **synth_kwargs)` — wraps `samples/synth_terrain.generate`.
- `synthetic_terrain_bytes(axe_path, **kwargs)` — in-memory CSV bytes for download.

### Top-level entry points

- **`main.py`** — `argparse` CLI: `--axe`, `--terrain`, `--out`, `--category`, `--company` (required), `--projet`, `--designer`, `--pl-jour`, `--classe-trafic`, `--classe-plateforme` (§ 21.3). Defaults to bundled samples.
- **`app.py`** — Streamlit UI. Sidebar groups: 1. Données d'entrée (sample / upload / synthetic) → 2. Catégorie REFT → 3. Paramètres de conception (Géométrie horizontale, Ligne rouge, Section type, Mise en page / PDF, Cartouche). Tabs: Calcul + téléchargements (4 download buttons), Tableau (st.dataframe of the XLSX), Aperçus (matplotlib previews of profile + Bruckner), Aide (rendered `docs/INPUT_FORMAT.md`). Generate button is **disabled until `company_name` is filled**.

---

## 6. DesignConfig — the configuration contract

```python
@dataclass
class TypicalSection:
    chaussee_width:   float = 7.0
    crown_slope:      float = 0.025
    accotement_width: float = 1.5
    accotement_slope: float = 0.04
    ditch_depth:      float = 0.5
    ditch_width:      float = 1.0
    talus_deblai_h_v: float = 2/3
    talus_remblai_h_v:float = 3/2

@dataclass
class CartoucheInfo:
    company_name:    str = ""        # MANDATORY — refused if empty
    projet:          str = ""
    maitre_ouvrage:  str = ""
    bet:             str = ""
    designer:        str = ""
    plan_n:          str = ""
    indice:          str = "A"
    date:            str = ""
    echelle_h:       str = "1/1000"
    echelle_v:       str = "1/100"

@dataclass
class OuvrageIn:                     # a given culvert, § 23.2
    pk:              float
    bassin_km2:      float
    talweg_m:        float
    pente_talweg:    float
    c:               Optional[float] = None   # None → HYDRO_TABLE c_ruissellement

@dataclass
class DesignConfig:
    # REFT category & speed
    design_speed:           float = 90.0
    road_category:          str   = "CAT_1"  # any of the nine presets, § 20.1

    # Horizontal
    road_width:             float = 7.0
    profile_sampling:       float = 1.0

    # Vertical (REFT minima)
    r_summit:               float = 3000.0
    r_sag:                  float = 1500.0
    max_radius:             float = 6000.0
    max_pente:              float = 6.0
    r_plan_min:             float = 425.0    # min horizontal radius, § 17.2 (TO-CONFIRM)
    clothoid_mode:          str   = "file"   # "file" | "compute", § 18.2
    clothoid_l_min:         float = 68.0     # min clothoïde length, § 18.2 (TO-CONFIRM)
    devers_max:             float = 0.07     # § 18.3 (TO-CONFIRM)
    r_devers_min:           float = 900.0    # § 18.3 (TO-CONFIRM)
    r_non_deverse:          float = 1300.0   # § 18.3 (TO-CONFIRM)
    d_arret:                float = 130.0    # stopping sight distance, § 19.2 (TO-CONFIRM)
    h_oeil:                 float = 1.00     # § 19.2 (TO-CONFIRM)
    h_obstacle:             float = 0.15     # § 19.2 (TO-CONFIRM)
    min_tangent_length:     float = 120.0    # min distance between PVIs
    min_straight_tangent:   float = 50.0     # min STRAIGHT between curve ends (C6)
    max_grade_change:       float = 0.005
    vertical_band_ratio:    float = 0.13     # (was the typo'd smothing_factor)
    safety_factor:          float = 0.95

    # Chaussée (§ 21.2)
    pl_jour:                Optional[float] = None  # PL/j, loaded direction, § 21.2
    taux_croissance:        float = 0.04     # § 21.2 (TO-CONFIRM)
    duree_vie:              int   = 20       # years, § 21.2 (TO-CONFIRM)
    classe_trafic:          Optional[str] = None  # TC1..TC6, overrides pl_jour, § 21.2
    classe_plateforme:      Optional[str] = None  # P1..P4, § 21.2

    # Drawing scales (DXF modelspace)
    h_scale:                float = 1.0
    v_scale:                float = 10.0
    profile_gap_d:          float = 100.0

    # Plan-view annotation sizes
    cutting_line_length:    float = 10.0
    annotation_offset:      float = 15.0
    tick_length:            float = 30.0
    tick_offset:            float = 2.0
    arc_arrow_steps:        int   = 20
    arc_arrow_offset:       float = 15.0
    straight_arrow_offset:  float = 15.0

    # Cross-section
    typical_section:        TypicalSection = field(default_factory=TypicalSection)
    cross_section_step_pk:  int             = 1
    cross_section_extent:   Optional[float] = None   # None → 1.5 × road_width
    cross_section_scale_h:  float           = 100.0
    cross_section_scale_v:  float           = 100.0

    # Layout / paper
    sheet_length_pk:        float = 500.0
    sheet_format:           str   = "A1"
    cartouche:              CartoucheInfo = field(default_factory=CartoucheInfo)

    # Bruckner band
    bruckner_row_height:    float = 18.0
    bruckner_v_scale:       float = 0.002   # m³ → drawing unit
    devers_row_height:      float = 12.0    # DXF dévers row (§ 18.4)

    # PDF scales (configurable per PDF, both fields per PDF)
    pdf_plan_h_scale:       Optional[int] = None   # None = auto-fit (current look)
    pdf_plan_v_scale:       Optional[int] = None
    pdf_pt_h_scale:         Optional[int] = 100    # default 1:100 (A4 portrait)
    pdf_pt_v_scale:         Optional[int] = 25     # default 1:25  (×4 exag)

    # Output filenames
    dxf_filename:           str = "road_design.dxf"
    xlsx_filename:          str = "tableau_profil_en_long.xlsx"
    pdf_plan_filename:      str = "plan_par_sections.pdf"
    pdf_pt_filename:        str = "profils_en_travers.pdf"
    pdf_dpi:                int = 200

    # IFC (§ 22.1)
    ifc_filename:           str = "road_design.ifc"
    ifc_origin_round:       float = 1000.0   # local origin = PK0 rounded down, m
    ifc_crs:                Optional[str] = None  # IfcProjectedCRS name

    # Ouvrages hydrauliques (§ 23)
    ouvrages_mode:          str   = "auto"   # "auto" | "list" | "off", § 23.2
    ouvrages:               List[OuvrageIn] = field(default_factory=list)  # given culverts, § 23.2
    periode_retour:         int   = 10       # years, a MONTANA_TABLE key, § 23.3 (TO-CONFIRM)
    ouvrage_fenetre:        float = 50.0     # low-point window, m, § 23.2 (TO-CONFIRM)
    ouvrage_creux_min:      float = 0.5      # low-point depth, m, § 23.2 (TO-CONFIRM)
```

**Rule for future edits:** any new design constant goes here. **Never** introduce module-level constants in business modules; accept a `DesignConfig` instance instead. Subdictionaries that need different defaults per REFT category go in the category-specific preset.

---

## 7. Core algorithms

### 7.1 PVI optimisation (SLSQP)

In `RoadDesign.generate_optimized_pvis()`:

1. **PVI placement** — Smooth the TN samples with `UnivariateSpline(s = vertical_band_ratio × N)`. Walk station-by-station, pick a PVI at every station where the smoothed grade-in vs grade-out difference exceeds `max_grade_change`, subject to a minimum spacing of `min_tangent_length`.
2. **Initial elevations** — Each PVI's Z is initially the spline-smoothed TN at its PK.
3. **Bounds** — Each Z can move within `± vertical_band_ratio × (Z_max − Z_min)` (the user can widen this to escape local minima).
4. **Objective** — `Σ |v_align.get_z(pk) − z_tn(pk)|` summed over the dense PK grid. The temporary `VerticalAlignment` is rebuilt inside the objective (the cost SciPy pays per iteration).
5. **Constraints** — three inequality constraints (`'type': 'ineq'` means "must be ≥ 0"):
   - Grade per inter-PVI segment ≤ `max_pente`.
   - Curve length needed at PVI `i` ≤ available tangent (with `safety_factor`).
   - Straight tangent between curves `i` and `i+1` ≥ `min_straight_tangent` (C6).
6. **Solver** — SciPy SLSQP, `maxiter = 500`. The solver may report "Inequality constraints incompatible" on tight datasets; we still take its best result and surface a `tangent_warning` to the XLSX. The drawing stays usable.

### 7.2 Parabolic vertical curve

For each interior PVI `i`:
- `Δg = grades[i] − grades[i−1]` (positive ⇒ cuvette, negative ⇒ sommet).
- `R_max = safety_factor × min(dist_prev, dist_next) / |Δg|`.
- `R = min(R_max, max_radius)`. If `R < REFT_min` (where REFT min is `r_summit` or `r_sag` depending on sign), `R` is floored to the REFT minimum and a warning is emitted.
- `L = R × |Δg|`. Curve spans `[pvi_pk − L/2, pvi_pk + L/2]`.
- Inside the curve, `get_z(pk)`:
  ```
  x  = pk − PVC_pk
  y_PVC = pvi_z − (g1 × L/2)
  z(pk) = y_PVC + g1·x + ((g2 − g1) / (2L)) · x²
  ```
- Outside curves, linear interpolation between PVIs; outside the alignment, clamp to endpoint.

### 7.3 Cubature (average end-area with h = 0 split)

For each pair of consecutive station vertices `(pk_i, pk_{i+1})`:
- Resolve cross-section areas: if `design.section_areas[pk]` exists, use the **polygon signed area** `fill_area − cut_area`; otherwise use the **plateforme** approximation `h × (W + |h|·m)` where `m` is the talus ratio (déblai or remblai depending on sign of `h`).
- Volume = `½ × (a_i + a_{i+1}) × Δpk`.
- **Sign handling** — when `h_i` and `h_{i+1}` have opposite signs, find the zero-crossing fraction `t = h_i / (h_i − h_{i+1})` and split the segment at that point. The part before the zero is one category (cut or fill), the part after is the other. Without this split, every transition mixes cut and fill in a single segment and the Bruckner diagram loses its physical meaning.
- Build `V_deb_cum`, `V_rem_cum`, `bruckner = V_rem_cum − V_deb_cum`, totals and balance.

### 7.4 Cross-section assembly

For each PK in `all_sections`:
1. Axis point and tangent: walk `design.segments`, find the segment whose PK range contains `pk`, evaluate `seg.point_at_distance(d)` and `seg.direction_at_distance(d)` where `d = pk − seg.start_pk`.
2. TN sampling along the perpendicular: 60 + samples at `± extent` metres, calling `terrain.query_z` at each.
3. Projet polyline from `TypicalSection`: axis → bord chaussée (with crown slope) → bord accotement → fond fossé → berge fossé. Symmetric left/right.
4. Talus closure: extend a parametric line at slope `H/V` from each outer berge until it crosses TN (or until `max_extent` is reached).
5. Cut/fill polygons: merge the TN and projet t-grids, classify each interval by `sign(z_pj − z_tn)`, insert zero-crossings, build closed polygons (projet on top, TN reversed below), shoelace area.

### 7.5 PDF page sizing

**Plan PDF** (`_render_plan_page`, `_plan_h_geometry`):
- If `cfg.pdf_plan_h_scale` is set, the plan/profile axes are sized so that 1 m on the road = `1000 / pdf_plan_h_scale` mm on paper. Centred on the A1 sheet, capped to 95 % of page width.
- If `None`, fit-to-page (`left = 0.04`, `width = 0.92`) — the historical look.

**PT PDF** (`_render_pt_page` + `_pick_pt_scales`):
- Pick scales from user-forced or auto-picked.
- Compute `w_mm`, `h_mm` from data ranges and chosen scales.
- **Auto-cap**: if `w_mm > _PT_DRAW_W_MM` (200) or `h_mm > _PT_DRAW_H_MM` (235), ratchet the affected scale down to fit and mark the footer with `(échelle ajustée pour A4)`.
- Place the axes horizontally centred on the page, top-anchored just below the title block.

---

## 8. DXF layer convention

| Layer | Colour | Used for |
|---|---|---|
| `AXIS` | 5 (blue) | Centreline polyline |
| `EDGES` | 8 (grey) | Road edges in plan |
| `GROUND` | 3 (green) | TN polyline on profile |
| `PROJECT` | 1 (red) | Projet (ligne rouge) polyline on profile |
| `RAPPEL` | 2 (yellow, DASHED) | Vertical guides profile ↔ table (Issue 1) |
| `HAUTEURS_REM` | 3 | `Remb=…m` labels |
| `HAUTEURS_DEB` | 1 | `Déb=…m` labels |
| `TABLE` | 7 | Table frame lines |
| `TABLE_TEXT` | 7 | Table cell text |
| `TABLE_CUBATURE` | 6 | 7th-row cubature text (D / R per segment) |
| `BUBBLES` | 4 (cyan) | Profile-number bubbles |
| `CUTTING_LINES` | 6 | Cross-section indicators on plan |
| `TICKS` | 6 | Arc endpoint ticks |
| `ARC_ARROW` | 4 | Curved arrow + `R=… L=…` label |
| `STRAIGHT_ARROW` | 4 | Straight segment length arrow |
| `CURV_DIAG` | 7 | Curvature-diagram frame & text |
| `CURV_DIAG_PROJ` | 1 | Sloped tangent lines in curvature row |
| `CURV_DIAG_ARC` | 4 | Parabolic bumps in curvature row |
| `BRUCKNER` | 6 | Mass-haul curve |
| `BRUCKNER_BASE` | 7 | Baseline + frame |
| `BRUCKNER_TEXT` | 7 | Bruckner labels |
| `DEVERS` | 30 | Dévers diagram row (left/right falls + labels, § 18.4) |
| `PT_TN` | 3 | Cross-section TN line |
| `PT_PROJET` | 1 | Cross-section projet line |
| `PT_CUT_HATCH` | 1 | Cross-section déblai hatch |
| `PT_FILL_HATCH` | 3 | Cross-section remblai hatch |
| `PT_FRAME` | 7 | Cross-section frame + axes |
| `PT_TEXT` | 7 | Cross-section labels & cotation |
| `PT_AXIS` | 5 | Cross-section axis tick (t = 0) |
| `CARTOUCHE` | 7 | Title block (modelspace + paperspace) |

**Rule:** every entity passes `layer=` in `dxfattribs`. Never draw on layer 0.

---

## 9. PDF rendering contract

Two PDFs, both **fully vector**, rendered directly from `RoadDesign` data via matplotlib — no DXF round-trip. Each PDF starts with a **professional BET-cartouche-style cover page** and carries a **company-name header band** on every subsequent page.

| File | Page | Default H | Default V | Pages |
|---|---|---|---|---|
| `plan_par_sections.pdf` | A1 landscape | auto-fit | auto-fit | 1 cover + ⌈L / sheet_length_pk⌉ |
| `profils_en_travers.pdf` | A4 portrait | 1:100 | 1:25 | 1 cover + N profils |

**Cover page** structure (same for both PDFs, sized per format):
1. **Top band** — company name (28–44 pt, bold) + red accent line + small "ROAD DESIGNER V 1.0" subtitle.
2. **"DOSSIER DE PROJET"** dark pill badge.
3. **Project-title box** — project name (22–36 pt) inside a pink-tinted, red-bordered card; document title in italic below.
4. **INFORMATIONS PROJET box** — bordered, with a red header band: Maître d'ouvrage / BET / Concepteur / Catégorie REFT / Longueur du tracé / Échelle plan PDF / Échelle PT PDF. Subtle row dividers.
5. **CUBATURES box** — horizontal bar chart for Σ Déblai (red) and Σ Remblai (green), Bilan callout with verdict ("Excédent → évacuer" / "Déficit → emprunter").
6. **4-cell footer strip** — N° de plan, Indice, Date, Pages — each with a thin red accent bar on top.
7. **Footer line** + small generation note.

**Page header** structure (on every non-cover page):
- Left: company name (bold).
- Centre: project name + indice (italic).
- Right: page title + page n/N + date.
- Bottom of header: thin red separator.

**Rules:**
- Always use Matplotlib's `Agg` backend (Streamlit Cloud has no GUI).
- Always provide in-memory variants (`to_plan_pdf_bytes`, `to_pt_pdf_bytes`) for the Streamlit downloader.
- Auto-cap PT drawing to the A4 body and label the footer when scales were adjusted.

---

## 10. Streamlit Cloud non-negotiables

1. **No writes to the repo root** or inside the package. Everything goes through `tempfile.TemporaryDirectory()` or stays in `io.BytesIO`.
2. **No `os.getcwd()`-relative paths.** Sample assets resolved through `road_designer.samples_api.sample_*_path()`.
3. **`matplotlib.use("Agg")`** at the top of `pdf_direct.py`.
4. **`requirements.txt` pinned** (Python 3.12 target).
5. **Secret-free**. No API tokens, no Mapbox, no cloud storage. The cartouche fields are typed by the user every session.
6. **Upload size ≤ 20 MB** — set in `.streamlit/config.toml`.
7. **`company_name` is mandatory**. The Generate button stays disabled until it is filled.

---

## 11. Conventions for future sessions

- **Units:** metres and degrees. Grades are stored as fractions (`0.06 = 6 %`) and only converted to % at the UI / DXF boundary.
- **Coordinates:** the project CRS (Lambert-Maroc or local) is preserved exactly from input files — no reprojection. The plan-view rotation to start→end is **drawing only** and never propagates to PK, elevation, or cubature math.
- **PK is always the independent variable.** Profile, table, cubature, Bruckner, and table-column X are all functions of PK. The rotated X is for the plan view only.
- **French labels stay French.** Don't translate `Cotes TN`, `Pentes et Rampes`, `Remb`, `Déb`, `Cubatures`. Translate Python code and comments freely.
- **REFT minima** are visible as named constants on `DesignConfig`, traceable to the REFT category presets.
- **No global mutable state.** Pipeline is one-shot: `DesignConfig + paths → DXF / XLSX / PDF bytes`.
- **Output** outside Streamlit goes to `output/` (gitignored), never to the repo root.
- **Run order**: cross-sections must be computed before cubatures so polygon areas are available to the cubature calculation (Step 7b). `build_design` enforces this.
- **Licence**: Road-Designer is on the **Community tier** of the **Beamstack License Framework** (`github.com/TheBeamstack/beamstack-licensing` — the org-wide policy: 5 tiers, canonical licence texts, the Beamstack CLA, templates, decision log). Its instrument is the **Beamstack Community License 1.1** (`LICENSE`, `LicenseRef-BCL-1.1`) — a modified MPL 2.0 with a no-sale condition (§3.6) and a "Powered by Beamstack" attribution condition (§3.7). New source files carry the SPDX header `SPDX-License-Identifier: LicenseRef-BCL-1.1` + `SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>`. BCL-1.1 also has an **opt-in §3.8 "Network Use"** (AGPL-style source disclosure for network deployments) activated by an **Exhibit C** notice — Road-Designer does **not** attach Exhibit C, so §3.8 is inert here; sibling Beamstack projects (e.g. Bunyan) attach it and use `LicenseRef-BCL-1.1-Network`. Keep `LICENSE`, `NOTICE`, `THIRD-PARTY-NOTICES.md` intact and shipped with every surface. Any user-facing surface (Streamlit app, React SPA) must render a "Powered by Beamstack" credit linked to `https://beam-stack.com`; the FastAPI backend is UI-less and exempt from the badge. Adding a dependency under a copyleft or source-available licence needs a check against `LICENSE` §3 and an entry in `THIRD-PARTY-NOTICES.md`. Contributor terms + the commercial-relicensing grant are in `CONTRIBUTING.md`. See `LICENSING.md` for the plain-language version.

---

## 12. Bug history (C1–C8 + Issues)

| Code | Description | Closed |
|---|---|---|
| C1 | Profile/table X = rotated X instead of PK | Step 2 |
| C2 | `cote_proj` mismatch table-vs-drawing | Step 2 |
| C3 | `from config import *`, hard-coded paths | Step 1 |
| C4 | `smothing_factor` typo + misnomer | Step 1 |
| C5 | Duplicate `*_1.py` files | Step 0 |
| C6 | Missing `min_straight_tangent` constraint | Step 1 |
| C7 | Repo hygiene (stray DXFs, no .gitignore) | Step 0 |
| C8 | Profile lived in PK coordinates (0..L) while plan lived in rotated Lambert (~10⁵), pushing the profile away. **Fix**: `pk_axis_x = vert_x_rot[0] + (pk − pk₀) × h_scale`; `profile_base_y = max(vert_y_rot) + profile_gap_d`. | post-Step 11 |
| Issue 1 | Plan ↔ profile rappels appeared slanted (plan width ≠ road length by design). **Fix**: drop those rappels, replace with **perfectly-vertical** guides linking each profile vertex DOWN to the top of the table — they share the same X (`pk_axis_x`) by construction. | post-launch |
| Issue 3 | PDF text invisibly small + some labels dropped by `ezdxf.addons.drawing`. **Fix**: bypass the DXF round-trip entirely. New `pdf_direct.py` renders every page from `RoadDesign` data with matplotlib primitives; vector output, infinite zoom, full label fidelity. | post-launch |

---

## 13. Roadmap status

| Step | Scope | Done? |
|---|---|---|
| 0 | Repo cleanup: delete `*_1.py`, `.gitignore`, `output/`, git init | ✅ |
| 1 | Config refactor → `DesignConfig` + REFT presets; `min_straight_tangent`; rename `smothing_factor`; `build_design(cfg, axe, terrain, outdir)` | ✅ |
| 2 | Profile/table X axis = PK; `cote_proj` via `v_align.get_z(pk)` | ✅ |
| 3 | Cubatures (plateforme approx) + 7th table row | ✅ |
| 4 | Excel / CSV export | ✅ |
| 5 | Diagramme de Bruckner under the table | ✅ |
| 6 | `samples/` + `synth_terrain.py` + `docs/INPUT_FORMAT.md` | ✅ |
| 7 | Profils en travers (paperspace `PT_xx`) | ✅ |
| 7b | Replace plateforme area with polygon area from cross-sections | ✅ |
| 8 | Cartouches + multi-A1 paperspace `PLAN_xx` | ✅ |
| 9 | PDF export (direct matplotlib, professional cover, A1 plan + A4 PT, company header) | ✅ |
| 10 | Streamlit Cloud UI | ✅ |
| 11 | pytest suite (39 tests) | ✅ |
| post | Issue 1 (vertical guides profile ↔ table) | ✅ |
| post | Issue 3 (PDF DXF-fidelity via direct matplotlib) | ✅ |
| post | Configurable PDF scales (4 knobs, two per PDF) + professional cover | ✅ |
| post | PT defaults H 1:100 / V 1:25 on A4 with auto-cap to body | ✅ |
| post | Repo restructure into `backend/` + `frontends/{streamlit,react}/`; `build_design(return_design=...)`; FastAPI backend + React SPA (§ 15) | ✅ |

**Open for V 1.x:** clothoïdes, calcul dévers, vérification SSD, import LandXML, multi-tracé pour études comparatives.

---

## 14. Version

**`Road-Designer V 1.0`** — first integrated release.

Predecessor: a flat script that produced a single DXF with plan + profile + 6-row table + curvature diagram. Everything else (cubatures, Bruckner, profils en travers, paperspace layouts, PDFs, Streamlit UI, tests, professional cover, company header) is V 1.0.

---

## 15. Deployment architecture — three surfaces

Road-Designer ships as **three independent deployables that share one engine**
(`road_designer/`). None of them depends on another at runtime — each can be deployed,
redeployed, or taken down without affecting the others:

| Surface | Code | Hosting | URL |
|---|---|---|---|
| Streamlit app — **frozen** | `frontends/streamlit/app.py` | Streamlit Community Cloud (always-on fallback; shows a notice linking `rd.beam-stack.com` as the maintained app) | TODO(user): fill in after first real deploy |
| React SPA | `frontends/react/` | Cloudflare Pages (static build), custom domain `rd.beam-stack.com` | TODO(user): confirm after first real deploy |
| FastAPI service | `backend/` | **Hugging Face Spaces** (Docker SDK, `CPU Basic` hardware — needs a **PRO** account to create, hardware itself is $0/hour) — **current host**. Google Cloud Run is the documented later-promotion path (§ 15 Part G / `DEPLOYMENT.md` Part G) if usage ever outgrows a single flat-rate Space. | TODO(user): fill in after first real deploy |

```
                     ┌─────────────────────────┐
                     │   road_designer/         │   the engine — one copy, shared
                     │   (unchanged, see §§3-9) │   by import, never duplicated
                     └────────────┬─────────────┘
                                  │
                 ┌────────────────┼────────────────┐
                 │                                 │
                 ▼                                 ▼
   ┌───────────────────────────┐      ┌──────────────────────────────┐
   │ frontends/streamlit/app.py │      │  backend/app/  (FastAPI)      │
   │ Streamlit Community Cloud  │      │  Hugging Face Spaces (Docker) │
   │ — unchanged product,       │      │  POST /designs, GET .../{id}, │
   │   own URL, own users       │      │  GET .../files/{kind},        │
   └───────────────────────────┘      │  GET .../preview, GET /health │
                                       └──────────────┬────────────────┘
                                                       │ fetch (CORS)
                                                       ▼
                                       ┌──────────────────────────────┐
                                       │  frontends/react/ (Vite SPA)  │
                                       │  Cloudflare Pages (static)     │
                                       └──────────────────────────────┘
```

**Why two frontends for one engine:** the Streamlit app is the existing, working product —
it keeps its URL and its users untouched. The React + FastAPI pair is a second, more
"professional-looking" product (custom UI, SVG previews, async job polling) built for
a different deployment story (static SPA + serverless-ish API) without touching the first.

**The Streamlit app is frozen:** `frontends/streamlit/` takes no new features; a change there may
only keep it running against the engine (an engine API change, a dependency bump, a crash fix) or
keep the § 10 non-negotiables and the "Powered by Beamstack" credit. New features go to the React SPA.

### The engine changes

`road_designer/road_design.py`'s `build_design()` gained two additive kwargs.
The first is `return_design: bool = False`. When `True`, the returned dict also carries `"design"` — the
constructed `RoadDesign` instance — so `backend/app/routers/preview.py` can read plan/profile/
Bruckner data via the engine's existing public getters (`get_plan_axis`, `get_profile_data`,
etc.) without re-deriving them or adding new engine computation. The second is keyword-only
`progress=None`: a callable invoked as `progress(stage)` at each of `tracé et ligne rouge`,
`profils en travers`, `cubatures`, `DXF`, `XLSX`, `IFC`, `PDF plan`, `PDF profils en travers`, and as
`progress(stage, page, pages)` after each PDF page (`pages` counts the cover), forwarded through
the `progress` kwarg of `write_plan_pdf` / `write_pt_pdf`; `backend/app/jobs.py` stores it for
`GET /designs/{id}`. Default behavior and the
existing positional/keyword order for the CLI and Streamlit callers is unchanged. These are the
**only** changes under `road_designer/` — every other constraint in this file (no module-level
constants, `DesignConfig` as the sole configuration contract, French on-drawing labels, PK as
the independent variable, etc.) still applies untouched to any future engine work.

### backend/ — FastAPI service

- **No persistence beyond the process.** `backend/app/jobs.py` is an in-memory dict keyed by
  job id, run through a `ThreadPoolExecutor` (no Celery/Redis/external broker — a small
  free-tier container has no room for one). A background sweep evicts jobs after a 30-minute
  TTL. This means **a restart or redeploy drops all in-flight and completed jobs** — acceptable
  for a synchronous design-generation tool where the client is expected to download its files
  promptly, but worth remembering if this ever needs to survive restarts.
- **Background-thread CPU.** `build_design()` runs in a worker thread *after* the `202` is sent.
  HF Spaces (the current host) allocates CPU for the instance lifetime by default, so this needs
  no special flag there. If the backend is ever promoted to Cloud Run (§ 15 Part G), that host
  requires deploying with `--no-cpu-throttling` (CPU always allocated) or the job stalls once
  the response returns.
- **Request lifecycle:** `POST /designs` (multipart: axe file + either a terrain CSV or
  synth-terrain params + the `DesignConfigIn`/`CartoucheInfoIn` JSON) returns `202` + a job id
  immediately; the actual `build_design()` call runs in a worker thread. `GET /designs/{id}`
  reports `queued|running|done|error`, the running job's `stage`/`page`/`pages` (null while
  queued), plus warnings once done. `GET /designs/{id}/files/{kind}`
  streams one of `dxf|xlsx|pdf_plan|pdf_pt|ifc`. `GET /designs/{id}/preview` returns the JSON the
  React SVG charts consume (built via `return_design=True`).
- **CORS** is controlled by the `ALLOWED_ORIGIN` env var (comma-separated); unset, it defaults to
  `https://rd.beam-stack.com`, so a missing variable fails closed; local dev sets it explicitly.
- **Company-name validation is not a new rule** — `CartoucheInfoIn.company_name` in
  `backend/app/schemas.py` mirrors the same non-empty check `build_design()` already enforces; it
  just surfaces earlier, as an HTTP 422, instead of a 500 from inside the engine.
- **Docker image**: the **repo-root `Dockerfile`** (moved there from `backend/Dockerfile` so it
  can also be built via `gcloud run deploy --source .` if the backend is later promoted to Cloud
  Run) builds from the **repo root** as build context — it `COPY`s `road_designer/`, `samples/`,
  `backend/`, and the Notice Files (`LICENSE`, `NOTICE`, `THIRD-PARTY-NOTICES.md`, required by
  the licence). Runs as non-root `appuser`, sets `MPLCONFIGDIR=/tmp/matplotlib` (matplotlib needs
  a writable config dir). Listens on `${PORT:-7860}`: Hugging Face Docker Spaces set no `PORT`,
  so it falls back to 7860 (HF's convention and current host); Cloud Run would inject `PORT`
  (8080) automatically if promoted later — the same image runs on both unchanged.
  `.dockerignore` (and `.gcloudignore`, relevant only for a future Cloud Run promotion) at the
  repo root keep the build context small (exclude `frontends/`, venvs, `node_modules/`,
  outputs). The image itself isn't pushed to the Hugging Face Space's own git repo directly —
  see `DEPLOYMENT.md` Part A for why a small assembled subset (`road_designer/`, `samples/`,
  `backend/`, Notice Files, `Dockerfile`) is pushed there instead of the whole monorepo. Verified
  end-to-end with `docker build -t road-designer-api .` + `docker run -p 18000:7860 ...`:
  `/health`, a real `POST /designs` against `samples/`, polling to `done`, all 4
  `/files/{kind}` downloads, and `/preview` all returned correctly from inside the built image.
- **`backend/__init__.py` is required**, not boilerplate: without it, pytest resolves
  `backend/tests/` as the top-level `tests` package (since `backend/` itself has no
  `__init__.py` to stop pytest's package-root walk), which collides with the repo-root
  `tests/` package that `backend/tests/conftest.py` imports fixtures from — a circular-import
  `ImportError` at collection time. Keep this file even though it's empty.
- **`backend/tests/` is verified green** (`pytest backend/tests/ -q` inside the built Docker
  image, with the repo-root `tests/` mounted in for its shared fixtures — see § "Local dev
  quick reference" below for the mount syntax on Windows/Docker Desktop): 7 passed. This run
  caught and fixed a real bug: `routers/designs.py`'s 422 handler forwarded pydantic's raw
  `ValidationError.errors()` list straight into `HTTPException(detail=...)`; for the
  `company_name` field validator (a `ValueError`-raising `@field_validator`), pydantic v2
  embeds the *original exception object* under each error's `ctx["error"]`, which
  `JSONResponse`'s plain `json.dumps` can't serialize — the missing-`company_name` request
  crashed with a 500 instead of returning the intended 422. Fixed by projecting each error down
  to its plain-data fields (`type`/`loc`/`msg`) before raising. Watch for this same pattern
  (`exc.errors()` forwarded verbatim) in any future custom validator added to `schemas.py`.
- **Keep-alive**: `deploy/keep-alive/` holds a user-level systemd service that curls
  `BACKEND_HEALTH_URL` (read from `~/.config/road-designer/keep-alive.env`, `--max-time 20`) and a
  timer that re-runs it after 20 min plus a fresh random 0–100 min, so every interval is 20–120 min.
  It runs on box 1, installed with:
  ```bash
  mkdir -p ~/.config/systemd/user ~/.config/road-designer
  cp deploy/keep-alive/road-designer-keep-alive.{service,timer} ~/.config/systemd/user/
  cp deploy/keep-alive/keep-alive.env.example ~/.config/road-designer/keep-alive.env  # set the URL
  systemctl --user daemon-reload
  systemctl --user enable --now road-designer-keep-alive.timer
  loginctl enable-linger "$USER"     # keep the user timer running without a login session
  ```
  **Recommended for the current HF Spaces host**: `CPU Basic` hardware sleeps after a fixed,
  unconfigurable 48 h of inactivity, and pinging it costs nothing extra (PRO is a flat monthly fee;
  `CPU Basic` hours are $0/hour regardless of how continuously they're used). **Do not point it at
  a Cloud Run deployment** if the backend is ever promoted there (§ 15 Part G) — with
  `--no-cpu-throttling` a kept-warm instance is billed continuously and blows the free monthly
  allotment; stop it with `systemctl --user disable --now road-designer-keep-alive.timer`.

### frontends/react/ — Vite + React + TypeScript + Tailwind

- Hand-written UI primitives in a shadcn-like style (Button, Field, Select, Card, Section) —
  no shadcn CLI run, so the app has zero extra network dependency at build time. `npx shadcn@latest
  add <component>` can swap any of these in later if desired; see `frontends/react/README.md`.
- `src/lib/api.ts` is the only place that knows the backend's URL — it reads
  `VITE_API_BASE_URL`, a **Vite build-time** env var (baked into the JS bundle at `npm run build`,
  not read at runtime). On Cloudflare Pages this must be set in the dashboard under
  **Settings → Environment variables** (Production and Preview), not in `wrangler.toml`.
- `src/hooks/useDesignJob.ts` polls `GET /designs/{id}` every 2 s until `done`/`error` — mirrors
  the backend's own job-lifecycle contract, no websockets. `JobStatusPanel` titles a running job
  with its reported `stage` (plus `page k / N` during PDF rendering), or the fixed label while
  `stage` is null.
- The plan/profile/Bruckner charts (`src/components/chart/InteractiveLineChart.tsx`) are a
  from-scratch SVG component (wheel-zoom, drag-pan, nearest-point hover) — no charting library
  dependency, kept deliberately small for a static-hosting bundle-size budget.
- Deploys as a static build (`npm run build` → `dist/`) to Cloudflare Pages; `wrangler.toml` exists
  for CLI-based deploys as an alternative to the dashboard's Git-integration path.

### Local dev quick reference

```bash
# FastAPI backend (repo root)
pip install -r backend/requirements.txt
ALLOWED_ORIGIN=http://localhost:5173 uvicorn backend.app.main:app --reload
# → http://localhost:8000; unset, ALLOWED_ORIGIN defaults to https://rd.beam-stack.com

# React frontend (frontends/react/)
cp .env.example .env.local        # VITE_API_BASE_URL=http://localhost:8000
npm install
npm run dev

# Streamlit app (unchanged) — from repo root
streamlit run frontends/streamlit/app.py

# backend/tests/ inside the built Docker image, without installing anything on the host
# (the image already has every pinned dependency; mount the repo-root tests/ dir in for
# backend/tests/conftest.py's shared axe_path/terrain_path fixtures). On Windows + Docker
# Desktop, the //c/... double-slash form avoids Git-Bash path mangling of -v:
docker build -t road-designer-api .
docker run --rm -v "//c/path/to/Road_designe/tests:/app/tests:ro" \
    --entrypoint pytest road-designer-api backend/tests/ -q
```

### Env vars / secrets to fill in after first real deploy

| Where | Name | Set to |
|---|---|---|
| HF Space Variables (Settings → Variables and secrets) | `ALLOWED_ORIGIN` | The SPA's origin `https://rd.beam-stack.com` (the default when unset); comma-add `https://road-designer.pages.dev` only to also allow the Cloudflare fallback |
| Cloudflare Pages dashboard | `VITE_API_BASE_URL` | The deployed backend URL — an HF Space `https://<user>-<space>.hf.space` (current), or a Cloud Run URL `https://…run.app` if later promoted (§ 15 Part G) |
| Box 1, `~/.config/road-designer/keep-alive.env` (optional, recommended) | `BACKEND_HEALTH_URL` | `https://<space>.hf.space/health` — read by the `deploy/keep-alive/` timer to keep the HF Space from sleeping, free to run there; **not** for a Cloud Run deployment with `--no-cpu-throttling` |
| Streamlit Cloud dashboard | "Main file path" setting | `frontends/streamlit/app.py` (must be updated manually post-move — cannot be set from the repo; this is the fix if the Streamlit app currently doesn't load) |

**[`DEPLOYMENT.md`](../DEPLOYMENT.md)** (repo root) is the full step-by-step, beginner-oriented
walkthrough — backend to **Hugging Face Spaces** (Part A, from-scratch: PRO subscription,
creating the Space, the assembled-subset `git push`, declaring the licence, testing), React SPA
to Cloudflare Pages (Part B), Streamlit path fix (Part D), keeping the HF Space awake for free
(Part E), and **Part G** for promoting the backend to Google Cloud Run later if usage ever
outgrows HF PRO's flat cost (the `Dockerfile` is host-neutral so the image itself needs no
change). It also covers the licence obligations that touch deployment (Notice Files in the
image, "Powered by Beamstack" on the two UIs) and the HF-PRO-vs-Cloud-Run cost trade-off. Point
the user there for the actual deploy; keep this section as the technical reference for what each
piece does.

---

## 16. V 1.0.1 — interface language, consent, newsletter ask

Scope: the React SPA only (`frontends/react/`). The engine, the backend, the Streamlit app (frozen, § 15)
and every deliverable (DXF, XLSX, both PDFs) are untouched: **drawings and files stay French** (§ 11).

### 16.1 Interface language

- The SPA's UI is **English by default**, with a FR/EN toggle in the header. The initial language is `fr`
  when `navigator.language` starts with `fr`, else `en`; `<html lang>` follows the active language.
- Every user-visible string lives in `src/i18n/en.ts` and `src/i18n/fr.ts`, read through one `useT()` hook;
  a test asserts both tables have the same keys. No component carries a literal UI string.
- The backend's French `stage` names (§ 15, `progress(stage)`) are mapped to English in the SPA, keyed by
  the exact French string; an unknown stage is shown as received.
- "Powered by Beamstack" is not translated (§ 11, licence).
- The chosen language is persisted only under consent (§ 16.2).

### 16.2 Consent

- On a visit with no recorded choice, a FR/EN consent banner shows **before anything is stored**, with
  two equal buttons, Accept and Refuse, and a link to the privacy notice (§ 16.5).
- Refuse stores only the refusal itself (`rd.consent`), which is strictly necessary; nothing else is ever
  written. Accept stores `rd.consent` and enables § 16.3.
- `rd.consent` is `{choice, version, at}` in `localStorage`. The banner shows again when `at` is older than
  `CONSENT_MAX_AGE_DAYS` or `version` differs from `CONSENT_VERSION`.
- No cookie is set, no third-party script is loaded, and nothing in § 16 is sent to any server.

### 16.3 Anonymous run count

- Under consent only, `rd.usage` in `localStorage` holds `{visits, generations, last_seen, asked}`. A visit
  is counted on page load when `last_seen` is older than `VISIT_GAP_MINUTES`; `generations` counts jobs
  that reach `done`. These counts are the browser's own: no identifier, no server-side counter.

### 16.4 Newsletter ask

- Shown on a download click when consent is `accepted`, `visits ≥ 2`, `generations ≥ 2` and `asked` is
  below `NEWSLETTER_ASK_MAX_SHOWS`; showing it increments `asked`.
- A FR/EN modal with two buttons: Subscribe opens `NEWSLETTER_SIGNUP_URL` in a new tab
  (`rel="noopener noreferrer"`) **and** downloads; No thanks downloads. Closing the modal downloads.
  **Both buttons always download.**

### 16.5 Privacy notice

- `/privacy` on the SPA (served by the Worker's SPA fallback, `wrangler.toml` `[assets] not_found_handling`; no `_redirects`), FR/EN, linked from the site
  footer and the consent banner. It names each `localStorage` key of § 16.2–§ 16.3, says nothing leaves the
  browser, and says uploaded files are processed by the backend and dropped with their job after 30 minutes
  (§ 15). Its wording, the banner's and the ask's are approved by the owner before release.

### 16.6 Configuration

The values below live in `frontends/react/src/config.ts`, each marked `TO-CONFIRM`, never in a component:

| Name | Value |
|---|---|
| `CONSENT_VERSION` | `1` |
| `CONSENT_MAX_AGE_DAYS` | `395` (13 months) |
| `VISIT_GAP_MINUTES` | `30` |
| `NEWSLETTER_ASK_MAX_SHOWS` | `1` |
| `NEWSLETTER_SIGNUP_URL` | `https://beam-stack.com/#subscribe-form` (today's `ContactFooter.tsx` link) |

The SPA's logic in § 16.2–§ 16.4 is unit-tested with `vitest`, run by `scripts/verify.sh`.

---

## 17. V 1.1.0 (part 1) — cited REFT figures, plan radii, custom values

Scope: M-roaddesigner-04. The engine's REFT figures become a cited table, the tracé en plan is checked against
a per-category minimum radius, and every value that departs from its preset is flagged on every output. Labels
stay French (§ 11); figures go in `config.py` (§ 6), never in a business module.

### 17.1 The cited REFT table

- `config.py` holds `REFT_EDITION` (the cited edition, a string) and `REFT_TABLE`: per category, each REFT figure
  with its value and its `source` (the edition's table or article). The figures are `design_speed`, `r_summit`,
  `r_sag`, `max_pente`, `min_tangent_length`, `min_straight_tangent`, `r_plan_min` (§ 17.2), `clothoid_l_min`
  (§ 18.2), `devers_max`, `r_devers_min`, `r_non_deverse` (§ 18.3), `d_arret`, `h_oeil` and `h_obstacle` (§ 19.2).
- `REFT_CAT_1/2/3` and `get_preset()` are built from `REFT_TABLE`; their values are unchanged by this section.
- An unconfirmed edition or source is the string `TO-CONFIRM`; the outputs then print
  `REFT — édition non confirmée`, never the marker itself. The owner or a named engineer confirms each one
  (the milestone's `owner:` check).

### 17.2 Plan radius check

- `DesignConfig.r_plan_min` (m) is the minimum horizontal radius of the category: `TO-CONFIRM` placeholders
  CAT_1 `425`, CAT_2 `240`, CAT_3 `120` (the ARP minimum absolu at each band's top speed, not a REFT citation).
- Every `ArcSegment` with `|radius| < r_plan_min` adds one warning naming its PK range, its radius and the
  minimum, e.g. `Rayon en plan R=200 m < Rmin 425 m (REFT CAT_1), PK 1+200 à 1+350`.

### 17.3 Custom values

- A value is custom when a `REFT_TABLE` figure on the `DesignConfig` differs from its category's preset.
- Each custom value adds one warning naming the field, the value used and the REFT value, e.g.
  `Valeur personnalisée : r_summit = 2500 (REFT CAT_1 : 3000)`.

### 17.4 Where they show

- § 17.2 and § 17.3 warnings join `design.tangent_warnings`, so the XLSX `Avertissements REFT` sheet, the PDF
  cover's warning count, the API's `warnings` and the SPA's job panel carry them with no new path.
- The XLSX, both PDF covers and the DXF cartouche name the cited edition (§ 17.1) and, when any value is
  custom, `Valeurs hors REFT : n` with n the count.
- The backend's `DesignConfigIn` and the SPA's form expose `r_plan_min`; the frozen Streamlit app takes the
  preset value unchanged (§ 15).

---

## 18. V 1.1.0 (part 2) — clothoïdes and dévers

Scope: M-roaddesigner-05. The tracé en plan gains clothoïdes, read from the axe file or computed from the
category's figures, and every section carries its dévers, shown on a diagram. Labels stay French (§ 11); figures
go in `REFT_TABLE` (§ 17.1), and a placeholder is `TO-CONFIRM` and ships marked (owner, P-20261202-03).

### 18.1 Clothoïdes in the axe file

- A `K{n}    A = a    length` line, followed by its end station `PK X Y`, is a clothoïde; `docs/INPUT_FORMAT.md`
  documents it beside `D` and `C`.
- `ClothoidSegment` (`axe_parser.py`) has the segment interface of § 5 (`point_at_distance`,
  `direction_at_distance`, `normal_at_distance`, `start_pk`, `end_pk`, `length`). Its curvature varies linearly
  in PK from the curvature of the element before it to that of the element after it (0 on a `D`, `1/R` signed on a
  `C`); it starts at the previous station, tangent to the previous element, and is integrated numerically.
- A `K` first or last in the file, or next to another `K`, is a parse error naming its line.
- As for arcs, a computed end point more than 0.1 m from the given station, or an `A` more than 1 % from
  `√(L / |Δκ|)`, adds a warning.

### 18.2 Clothoïdes computed from the category

- `DesignConfig.clothoid_mode` is `"file"` (default: the axe file is used as read) or `"compute"`.
- The minimum length is `L = max(clothoid_l_min, R / 9)` (the second term is `A ≥ R / 3`). `clothoid_l_min` (m) is a
  `REFT_TABLE` figure: `TO-CONFIRM` placeholders CAT_1 `68`, CAT_2 `54`, CAT_3 `41` (`6 · r_plan_min^0.4`, the
  ICTAAL rule, not a REFT citation).
- In `"file"` mode, each clothoïde shorter than its `L` (the larger `L` of its neighbouring arcs), and each `D`–`C` or
  `C`–`D` junction with no `K` whose `|R| < r_non_deverse` (§ 18.3), adds one warning naming its PK, e.g.
  `Clothoïde trop courte : PK 0+580, L=60 m, R=400 m (Lmin 68 m)` and
  `Raccordement sans clothoïde : PK 1+200, R=300 m (Lmin 68 m)`.
- In `"compute"` mode, each `D`–`C`–`D` with no `K` gets two symmetric clothoïdes of length `L`: both straights'
  lines, their intersection and `R` are kept, the arc's centre moves inward along the bisector by `p / cos(Δ/2)`
  (`p` the clothoïde's shift, `Δ` the deflection) so the arc stays tangent to both, and every later station's PK
  is re-chained from the new lengths. An insertion the deflection or either straight
  cannot fit is skipped with a warning, e.g. `Clothoïdes non insérées : PK 1+030, R=500 m (L 68 m) — déviation ou
  alignement droit trop court`; every other junction is handled as in `"file"` mode.

### 18.3 Dévers

- `devers_at_pk(design, pk)` returns `(d_left, d_right)`: the fall of each half of the chaussée away from the axis,
  as a fraction (the crown is `(crown_slope, crown_slope)`; a negative value rises away from the axis).
- On an arc of radius `R`: `R ≥ r_non_deverse` keeps the crown; `r_devers_min ≤ R < r_non_deverse` is one plane
  falling `crown_slope` towards the inside of the curve; below `r_devers_min` the inside falls `d` and the outside
  rises `d`, with `d` linear in `1/R` from `crown_slope` at `r_devers_min` to `devers_max` at `r_plan_min`, capped
  at `devers_max`.
- `devers_max`, `r_devers_min` and `r_non_deverse` are `REFT_TABLE` figures: `TO-CONFIRM` placeholders `0.07` for
  every category, and CAT_1 `900` / `1300`, CAT_2 `650` / `900`, CAT_3 `450` / `600` m (the ARP `R_dm` and `R_nd` at
  each band's top speed, not a REFT citation).
- Each side's fall varies linearly in PK along a clothoïde, from the state of the element before to that of the
  element after; an end with no element beyond it, or another clothoïde (a LandXML `<Spiral>`, § 19.1), takes the
  state of its own end curvature (the crown at 0), which also sets its § 18.2 `L`. At a junction with no clothoïde the change runs over the length `L` of § 18.2 on the straight,
  ending at the arc, shortened to half the straight when its other end also has one; a change that cannot fit
  (an arc–arc junction has no straight) adds a warning, e.g.
  `Transition de dévers trop courte : PK 1+450, R=600 m, L=50 m (Lmin 68 m)`.
- `section_at_pk` builds the chaussée from `devers_at_pk` (`t < 0` on the left looking up-PK), rotating about the
  axis (`z_axis` unchanged); each accotement falls outward at `max(accotement_slope, that side's fall)`. Cut/fill
  areas and cubatures follow from the section (§ 7.3, § 7.4).

### 18.4 Where they show

- Plan (PDF and DXF): each clothoïde is drawn as part of the axis and annotated `A=… L=…` with ticks at both ends,
  on the arc layers (§ 8).
- A dévers diagram, `Dévers (%)` with the left and right falls against PK and each value labelled where it
  changes, is a band of the plan PDF between the grade diagram and the Bruckner, and a modelspace row of the DXF
  on a new `DEVERS` layer (colour 30).
- Each profil en travers (PDF and DXF) shows `Dévers G x,x % — D y,y %`.
- The XLSX gains `Dévers gauche (%)` and `Dévers droit (%)` after `Pente entrante`; § 1, § 4 and § 5 then say 14
  columns.
- § 18.1–§ 18.3 warnings join `design.tangent_warnings` (§ 17.4); the four new figures are flagged when custom
  (§ 17.3).
- The backend's `DesignConfigIn` and the SPA's form expose `clothoid_mode` and the four figures; the frozen
  Streamlit app takes the presets and `"file"` (§ 15).
- `samples/` gains an axe file with at least one `K` between a `D` and a `C`.

---

## 19. V 1.1.0 (part 3) — LandXML import and stopping sight distance

Scope: M-roaddesigner-06. The tracé en plan can be read from a LandXML alignment, and the ligne rouge is checked
for stopping sight distance at every PK. Labels stay French (§ 11); figures go in `REFT_TABLE` (§ 17.1), and a
placeholder is `TO-CONFIRM` and ships marked (owner, P-20261202-03).

### 19.1 LandXML alignment

- `AlignmentParser.parse()` reads a file whose first non-blank character is `<` as LandXML 1.2, any other as the
  axe grammar (§ 5, § 18.1); the CLI, `build_design` and the backend (its temp file stays `axe.txt`) need no new path.
- The first `<Alignment>` under `<Alignments>` is read; more than one adds a warning naming the count and the one read.
  Its `staStart` is PK0 (0 when absent), and each child of its `<CoordGeom>`, in order, is one segment: `<Line>` a
  `LineSegment`, `<Curve>` an `ArcSegment` (radius positive for `rot="ccw"`, negative for `rot="cw"`), `<Spiral>`
  with `spiType="clothoid"` or none a `ClothoidSegment` whose curvature runs from `1/radiusStart` to `1/radiusEnd`
  (`INF` is 0), signed by `rot`.
- A LandXML point is `northing easting`; the parser swaps it to `(X, Y)` and keeps the coordinates as read (§ 11).
- PKs chain from `staStart` by each element's `length` (a `<Line>` with none: its start–end distance). An element
  whose `<Start>` is more than 0.1 m from the previous `<End>`, or a `<Spiral>` whose end curvature differs by more
  than 1 % from the neighbouring element's, adds a warning naming its PK.
- No `<Alignment>`, an empty `<CoordGeom>`, any other child (e.g. `<IrregularLine>`, `<Chain>`) or another
  `spiType` is a parse error naming the element. `<Profile>`, `<Surfaces>` and every other element are ignored: the
  ligne rouge stays optimised (§ 7.1) and the terrain stays the CSV.
- The segments then follow § 17 and § 18 unchanged (plan radius, clothoïde checks, `"compute"` mode, dévers).
- `docs/INPUT_FORMAT.md` documents the accepted subset beside `D`, `C` and `K`; `samples/` gains
  `sample_axe_clothoide.xml`, the tracé of `sample_axe_clothoide.txt`, and a test pins that both give the same
  `station_points` within 1 mm.

### 19.2 Stopping sight distance

- `REFT_TABLE` gains `d_arret`, `h_oeil` and `h_obstacle` (m): `TO-CONFIRM` placeholders CAT_1 `130`, CAT_2 `85`,
  CAT_3 `50` for `d_arret` (the ARP distance d'arrêt en alignement droit at each preset's `design_speed`, not a REFT
  citation), and `1.00` and `0.15` for every category (the ARP eye and obstacle heights).
- `sight_distance_at_pk(design, pk, direction)` (`road_designer/visibility.py`, `direction` `+1` up-PK or `-1`) is the
  largest `s ≤ d_arret` such that for every `u ≤ s` on the `profile_sampling` grid, the line from `h_oeil` above the
  projet at `pk` to `h_obstacle` above the projet at `pk + direction·u` stays above the projet at every grid PK
  between them. Distances are horizontal, in PK.
- A grid PK whose `pk + direction·d_arret` lies inside the alignment and whose distance is below `d_arret` is a
  shortfall; each run of consecutive shortfalls in one direction adds one warning naming its PK range, direction,
  smallest distance and minimum, e.g. `Distance de visibilité insuffisante : PK 0+420 à 0+510, sens croissant,
  96 m < 130 m (REFT CAT_1)`.
- Only the profile is checked: plan sight lines in curves and sag curves at night need roadside and headlight data
  neither input carries.

### 19.3 Where they show

- § 19.1 and § 19.2 warnings join `design.tangent_warnings` (§ 17.4); the three new figures are flagged when custom
  (§ 17.3).
- The backend's `DesignConfigIn` and the SPA's form expose the three figures, prefilled per category, and the SPA's
  axe upload accepts `.xml` beside `.txt`; the frozen Streamlit app takes the presets (§ 15).

---

## 20. V 1.2.0 (part 1) — ICTAAL and ARP presets

Scope: M-roaddesigner-07. Beside the three REFT categories, the engine offers ICTAAL and ARP presets, each figure
citing its edition the way § 17 does for REFT. Labels stay French (§ 11); figures go in `config.py` (§ 6), and a
placeholder is `TO-CONFIRM` and ships marked (owner, P-20261202-03).

### 20.1 The cited tables

- `config.py` gains `ICTAAL_EDITION`, `ARP_EDITION`, `ICTAAL_TABLE` and `ARP_TABLE`, each table the shape of
  `REFT_TABLE` (§ 17.1): per preset, the fourteen figures with a value and a `source`. `REFT_TABLE` keeps its three
  categories and its values unchanged.
- The preset names are `ICTAAL_L1`, `ICTAAL_L2`, `ARP_R60`, `ARP_R80`, `ARP_T80` and `ARP_T100`; `CAT_1`, `CAT_2` and
  `CAT_3` stay the REFT ones. `DesignConfig.road_category` holds any of the nine, and `get_preset()` returns each.
- `standard_of(category)` returns `REFT`, `ICTAAL` or `ARP`; `preset_label(category)` returns `REFT CAT_1`, `ICTAAL L1`,
  `ARP R80`, …. An unknown name raises `ValueError` listing the nine.
- Every edition and source is `TO-CONFIRM`; the editions to confirm are the ICTAAL (Cerema, 2015) and the ARP (SETRA,
  1994). Every value below is a `TO-CONFIRM` placeholder recalled from those documents, not a checked citation;
  `clothoid_l_min` is `6 · r_plan_min^0.4` rounded (§ 18.2), and `min_tangent_length` and `min_straight_tangent`, which
  neither document sets, are the REFT category's of the nearest `design_speed`.

| Figure | `ICTAAL_L1` | `ICTAAL_L2` | `ARP_R60` | `ARP_R80` | `ARP_T80` | `ARP_T100` |
|---|---|---|---|---|---|---|
| `design_speed` (km/h) | 130 | 110 | 60 | 80 | 80 | 100 |
| `r_summit` (m) | 12500 | 6000 | 1500 | 3000 | 4500 | 10000 |
| `r_sag` (m) | 4200 | 3000 | 1500 | 2200 | 2200 | 3000 |
| `max_pente` (%) | 5 | 6 | 7 | 6 | 6 | 5 |
| `min_tangent_length` (m) | 120 | 120 | 80 | 100 | 100 | 120 |
| `min_straight_tangent` (m) | 50 | 50 | 30 | 50 | 50 | 50 |
| `r_plan_min` (m) | 600 | 400 | 120 | 240 | 240 | 425 |
| `clothoid_l_min` (m) | 78 | 66 | 41 | 54 | 54 | 68 |
| `devers_max` | 0.07 | 0.07 | 0.07 | 0.07 | 0.07 | 0.07 |
| `r_devers_min` (m) | 1000 | 650 | 450 | 650 | 650 | 900 |
| `r_non_deverse` (m) | 1500 | 1000 | 600 | 900 | 900 | 1300 |
| `d_arret` (m) | 260 | 190 | 70 | 105 | 105 | 160 |
| `h_oeil` (m) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| `h_obstacle` (m) | 0.15 | 0.15 | 0.15 | 0.15 | 0.15 | 0.15 |

### 20.2 What names the standard

- Every warning that names its category (§ 17.2, § 19.2; the § 18 ones name none) names `preset_label(cfg.road_category)` instead, e.g.
  `Rayon en plan R=300 m < Rmin 400 m (ICTAAL L2), PK 1+200 à 1+350`; the REFT presets read as today.
- § 17.3 compares each figure with the preset of `cfg.road_category`, whatever its standard, and its warning names
  that preset: `Valeur personnalisée : r_summit = 2500 (ARP R80 : 3000)`.
- The outputs of § 17.4 name the edition of the preset's own standard, and `Valeurs hors <standard> : n`; an
  unconfirmed one prints `<standard> — édition non confirmée` (e.g. `ARP — édition non confirmée`), never the marker.
- The PDF cover's category row reads `Catégorie` with `preset_label` and the speed, e.g. `ICTAAL L1  (130 km/h)`.

### 20.3 Where they show

- The CLI's `--category`, the backend's `DesignConfigIn.road_category` and the SPA's category select accept the nine
  presets; the SPA groups them by standard and prefills every figure from the chosen preset, its preset table
  mirroring the engine's with a test that they agree.
- The frozen Streamlit app keeps the three REFT categories (§ 15).

---

## 21. V 1.2.0 (part 2) — dimensionnement de chaussée

Scope: M-roaddesigner-08. From the project's heavy traffic and its plateforme class, the engine picks the structure
of the cited catalogue and names its layers on the outputs. Labels stay French (§ 11); figures go in `config.py`
(§ 6), and a placeholder is `TO-CONFIRM` and ships marked (owner, P-20261202-03).

### 21.1 The cited catalogue

- `config.py` gains `CHAUSSEE_EDITION`, the edition of the Moroccan *Catalogue des structures types de chaussées
  neuves* (DRCR, 1995), and `TRAFFIC_CLASSES` and `CHAUSSEE_TABLE`, each entry a value and a `source` (the
  catalogue's table or fiche), the shape of `REFT_TABLE` (§ 17.1).
- `TRAFFIC_CLASSES` gives each class `TC1` … `TC6` its lower bound in cumulated PL: `0`, `0.3`, `1`, `3`, `6` and `12`
  million.
- `CHAUSSEE_TABLE[classe_trafic][classe_plateforme]` is a structure, its layers top-down as `(matériau, épaisseur
  en cm)`, for the plateforme classes `P1` (the weakest) to `P4`. The materials are `EB` (enrobé bitumineux), `GBB`
  (grave bitume), `GNA` (grave non traitée de base) and `GNB` (grave non traitée de fondation).
- The edition, every source and every value are `TO-CONFIRM` placeholders recalled from that catalogue, not checked
  citations; outputs print `Catalogue chaussées — édition non confirmée`, never the marker.

| Classe | `P1` | `P2` | `P3` | `P4` |
|---|---|---|---|---|
| `TC1` | 4 EB + 15 GNA + 30 GNB | 4 EB + 15 GNA + 20 GNB | 4 EB + 15 GNA + 15 GNB | 4 EB + 15 GNA |
| `TC2` | 5 EB + 20 GNA + 30 GNB | 5 EB + 20 GNA + 20 GNB | 5 EB + 20 GNA + 15 GNB | 5 EB + 20 GNA |
| `TC3` | 6 EB + 20 GNA + 35 GNB | 6 EB + 20 GNA + 25 GNB | 6 EB + 20 GNA + 20 GNB | 6 EB + 25 GNA |
| `TC4` | 6 EB + 12 GBB + 30 GNB | 6 EB + 12 GBB + 25 GNB | 6 EB + 12 GBB + 20 GNB | 6 EB + 12 GBB + 15 GNB |
| `TC5` | 6 EB + 16 GBB + 30 GNB | 6 EB + 14 GBB + 25 GNB | 6 EB + 14 GBB + 20 GNB | 6 EB + 14 GBB + 15 GNB |
| `TC6` | 8 EB + 18 GBB + 30 GNB | 8 EB + 16 GBB + 25 GNB | 8 EB + 16 GBB + 20 GNB | 8 EB + 16 GBB + 15 GNB |

### 21.2 Traffic and plateforme

- `DesignConfig` gains the project's data: `pl_jour` (PL/j of the loaded direction at the opening year),
  `taux_croissance` (fraction, `0.04`), `duree_vie` (years, `20`), `classe_trafic` and `classe_plateforme`; `pl_jour`
  and both classes default to `None`, and `0.04` and `20` are `TO-CONFIRM` placeholders (the catalogue's reference
  growth and service life).
- The cumulated traffic is `N = 365 · pl_jour · ((1 + τ)^n − 1) / τ` with `τ = taux_croissance` and `n = duree_vie`
  (`365 · pl_jour · n` at `τ = 0`); the computed class is the highest whose lower bound `N` reaches.
- A given `classe_trafic` is used as is; with `pl_jour` also given and a different computed class it adds one
  warning, e.g. `Classe de trafic imposée TC3, calculée TC4 (300 PL/j, 4 %, 20 ans)`.
- The structure is designed only when `pl_jour` or `classe_trafic` is set, and then a missing or unknown
  `classe_plateforme`, or an unknown `classe_trafic`, is a `ValueError` from `build_design` naming the field and
  its accepted values. With neither set, no output changes.
- When the structure is designed, a `pl_jour` below 0, a `duree_vie` not an integer ≥ 1 or a `taux_croissance`
  ≤ −1 is a `ValueError` from `build_design` naming the field and its accepted range, a 422 from the backend; the
  SPA sends a cleared number field as unset, never `0`.
- `pavement_structure(cfg)` (`road_designer/chaussee.py`) returns `None` or a `PavementStructure`: `classe_trafic`,
  `classe_plateforme`, `trafic_cumule` (`None` without `pl_jour`), `layers` and `total_cm`; `build_design` sets it
  as `design.chaussee`.
- The plateforme class is given: the couche de forme that makes it from the soil is not designed. The projet line
  stays the chaussée's surface, so sections, cut/fill areas and cubatures (§ 7.3, § 7.4) are unchanged.

### 21.3 Where it shows

- The label is `Chaussée TC4 / P2 : 6 EB + 12 GBB + 25 GNB (43 cm)`.
- The XLSX gains a sheet `Structure de chaussée`: one row per layer (`Couche`, `Matériau`, `Épaisseur (cm)`), the
  total, both classes, `pl_jour`, `taux_croissance`, `duree_vie`, `N` and the edition (§ 21.1).
- Both PDF covers' INFORMATIONS PROJET box gains a `Chaussée` row with the label and the edition; each profil en
  travers (PDF page and DXF `PT_xx` layout, `PT_TEXT`) shows the label.
- § 21.2's warning joins `design.tangent_warnings` (§ 17.4).
- The CLI gains `--pl-jour`, `--classe-trafic` and `--classe-plateforme`; the backend's `DesignConfigIn` and the SPA's
  form expose the five fields, the classes as selects with an empty choice; the frozen Streamlit app designs no
  chaussée (§ 15).
- A test pins `pl_jour = 300`, `P2` with the defaults to `TC4` and `6 EB + 12 GBB + 25 GNB`.

---

## 22. V 1.2.0 (part 3) — export IFC 4.3

Scope: M-roaddesigner-09. The engine writes the tracé, the ligne rouge and the chaussée as an IFC 4.3 file that a
free viewer opens. Labels stay French (§ 11); settings go in `config.py` (§ 6).

### 22.1 The file

- `road_designer/ifc_export.py` has `write_ifc(design, path)` and `to_ifc_bytes(design)`: ISO 10303-21 text with
  `FILE_SCHEMA(('IFC4X3_ADD2'))` and non-ASCII text encoded `\X2\…\X0\`, written from Python with no new
  dependency (`ifcopenshell` is LGPL, and `THIRD-PARTY-NOTICES.md` records no copyleft dependency in any surface,
  § 11).
- `IfcProject` (Name `cartouche.projet`, metre and radian units) aggregates `IfcSite` `Site`, which aggregates
  `IfcRoad` `Route`; `IfcAlignment` `Axe` is aggregated to the project and referenced in the road.
- Coordinates are written relative to `(E0, N0)`, the PK0 station rounded down to `ifc_origin_round` m, so a
  viewer's single-precision geometry keeps about a millimetre; an `IfcMapConversion` to `IfcProjectedCRS` carries
  `E0` and `N0`, no rotation and scale 1, and nothing is reprojected (§ 11).
- `DesignConfig` gains `ifc_filename` (`road_design.ifc`), `ifc_origin_round` (`1000.0`) and `ifc_crs` (`None`: the
  CRS name is then `Système de coordonnées du projet`).

### 22.2 Alignment and chaussée

- `IfcAlignmentHorizontal` nests one `IfcAlignmentSegment` per segment (§ 5, § 18.1, § 19.1), then one of length 0:
  `LINE` with both radii 0, `CIRCULARARC` with both radii `|R|` signed by the sweep, `CLOTHOID` with `1/κ` at each
  end (0 where `κ = 0`); a radius is positive to the left and 0 is infinite. `StartPoint`, `StartDirection` (rad)
  and `SegmentLength` come from the segment, and an `IfcReferent` `PK0` carries the start station.
- `IfcAlignmentVertical` nests the ligne rouge (§ 7.2), then a segment of length 0: `CONSTANTGRADIENT` between
  curves and `PARABOLICARC` over each, with `RadiusOfCurvature = L / (g2 − g1)`; `StartDistAlong` is `pk − pk0` and
  `StartHeight` is `v_align.get_z`. Where two curves overlap (C6), the earlier runs to its end and the later starts
  there, as `get_z` evaluates them, its `StartHeight` and `StartGradient` taken from its own parabola at that PK; each
  overlap adds a warning, e.g. `Ligne rouge IFC : raccordements chevauchants, PK 0+420`.
- The alignment's `Axis` representation is an `IfcGradientCurve` on an `IfcCompositeCurve` of `IfcCurveSegment`
  (`IfcLine`, `IfcCircle`, `IfcClothoid`), its vertical segments `IfcCurveSegment` on `IfcLine` and
  `IfcPolynomialCurve`, and its `FootPrint` the composite curve.
- `IfcCourse` `Chaussée` (`PAVEMENT`; Description the § 21.3 label when `design.chaussee` is set) is contained in the
  road; its `Body` is one open `IfcTriangulatedFaceSet` through bord chaussée gauche, axe and bord chaussée droit of
  the projet (§ 18.3 dévers) at every dense PK: 3 points per PK, 4 triangles between two PKs.

### 22.3 Where it shows

- `build_design` writes it after the XLSX under the stage `IFC` and returns `ifc`; the CLI prints its path; the
  backend serves `GET /designs/{id}/files/ifc` (`application/x-step`); the SPA adds a download and maps the stage.
  The frozen Streamlit app is unchanged (§ 15).
- § 22.2's warning joins `design.tangent_warnings` (§ 17.4).
- A test reads the file back with a regular-expression STEP reader and pins, on `samples/` and on
  `sample_axe_clothoide.txt`: every `#n` reference resolves; every written X and Y is below `10⁴` in absolute value;
  the horizontal `SegmentLength`s sum to `end_pk − pk0` within 1 mm; each vertical `StartHeight` is
  `v_align.get_z(pk0 + StartDistAlong)` within 1 mm, except at an overlap's cut, where `get_z` gives the earlier
  curve and `StartHeight` the later parabola (§ 22.2), and so is the height each vertical segment gives at its
  midpoint, on a fixture whose REFT floor makes two curves overlap.
- Which free viewers draw an `IfcAlignment` is the owner's check (`docs/MILESTONES.toml`): the chaussée's face set
  shows in any viewer that reads IFC 4.3.

---

## 23. V 1.3.0 (part 1) — ouvrages hydrauliques (buses, dalots)

Scope: M-roaddesigner-10. Culverts are placed on the profil en long, at the TN low points and at PKs the user gives,
and each is sized by the cited method. Labels stay French (§ 11); figures go in `config.py` (§ 6), and a placeholder
is `TO-CONFIRM` and ships marked (owner, P-20261202-03).

### 23.1 The cited method

- `config.py` gains `OUVRAGES_EDITION` (the road-drainage guide the method is cited from), `HYDRO_TABLE`,
  `MONTANA_TABLE` and `OUVRAGES_CATALOGUE`, each entry a value and a `source`, the shape of `REFT_TABLE` (§ 17.1).
- The edition, every source and every value are `TO-CONFIRM` placeholders recalled from the rational method, the
  Montana law, Kirpich's formula and Manning–Strickler, not checked citations; outputs print
  `Méthode ouvrages — édition non confirmée`, never the marker.
- `HYDRO_TABLE`: `c_ruissellement` `0.5`, `kirpich_k` `0.0195`, `kirpich_a` `0.77`, `kirpich_b` `0.385`, `tc_min`
  `5` min, `strickler` `70` (béton), `remplissage` `0.8`, `pente_min` `0.01`, `couverture_min` `0.5` m.
- `MONTANA_TABLE[T]` gives `(a, b)` for the return periods `10`, `25`, `50` and `100` years: `a` `360`, `420`, `470`,
  `520` and `b` `0.55` for each (`i` in mm/h, `t` in min).
- `OUVRAGES_CATALOGUE` lists the sections, each a type (`buse` of diameter `Ø`, `dalot` of opening `B × H`) and a
  number of cells: buses Ø `0.8`, `1.0`, `1.2`, `1.5` m; dalots `1×1`, `1.5×1.5`, `2×1.5`, `2×2`, `3×2`, `3×3` m;
  then `2` and `3` dalots `3×3`. Labels read `Buse Ø1000`, `Dalot 2×1,5`, `2 Dalots 3×3`.

### 23.2 Where culverts go

- `DesignConfig.ouvrages_mode` is `"auto"` (default: TN low points plus the given culverts), `"list"` (the given
  ones only) or `"off"` (none: no output changes).
- `DesignConfig.ouvrages` is a list of `OuvrageIn` (`config.py`): `pk`, `bassin_km2` (catchment, km²), `talweg_m`
  (length of the longest flow path, m), `pente_talweg` (its mean slope, fraction) and an optional `c` overriding
  `c_ruissellement`.
- A TN low point is a dense PK (§ 4) whose TN is the lowest within `± ouvrage_fenetre` m, the window inside the
  alignment, and at least `ouvrage_creux_min` m below the highest TN on each side of it within that window; one
  within `ouvrage_fenetre` of a given culvert is dropped for it. `ouvrage_fenetre` (`50.0` m) and
  `ouvrage_creux_min` (`0.5` m) are `TO-CONFIRM` placeholders.
- An unknown `ouvrages_mode`, a `periode_retour` not in `MONTANA_TABLE`, a given `pk` outside the alignment, or a
  `bassin_km2`, `talweg_m`, `pente_talweg` or `c` ≤ 0 is a `ValueError` from `build_design` naming the field and
  its accepted values, a 422 from the backend.

### 23.3 Sizing

- `t_c = max(tc_min, kirpich_k · talweg_m^kirpich_a · pente_talweg^(−kirpich_b))` min;
  `i = a · t_c^(−b)` mm/h, `(a, b)` from `MONTANA_TABLE[periode_retour]`; `Q = c · i · bassin_km2 / 3.6` m³/s.
  `DesignConfig.periode_retour` is `10` (`TO-CONFIRM`).
- A section's capacity is its Manning–Strickler normal flow, times its cells, at depth `remplissage × H` (`H = Ø` for
  a buse), with `strickler` and slope `I = max(pente_min, pente_talweg)`; the culvert is the catalogue section of
  least capacity ≥ `Q`. A `Q` above the largest keeps the largest and adds a warning, e.g.
  `Débit hors catalogue : PK 0+420, Q=230,0 m³/s > 202,7 m³/s (3 Dalots 3×3) — ouvrage d'art à étudier`.
- A low point with no given culvert has no catchment: it gets the catalogue's first section and slope `pente_min`,
  and a warning, e.g. `Ouvrage au point bas sans bassin versant : PK 0+420, Buse Ø800 (section minimale)`.
- The culvert crosses the road square to the axis: its invert `z_fe` is the TN at its PK, its length the span of
  `section_at_pk` between its two talus ends (§ 7.4), and its cover `z_projet − (z_fe + H)`; a cover below
  `couverture_min` adds a warning, e.g. `Couverture insuffisante : PK 0+420, Buse Ø1000, 0,30 m < 0,50 m`.
- Only the barrel's normal flow is checked: inlet control, headwater and the outlet need entrance and downstream data
  neither input carries.
- `design_ouvrages(design)` (`road_designer/ouvrages.py`) returns the list of `OuvrageResult` in PK order: `pk`,
  `origine` (`donné` or `point bas`), `bassin_km2`, `t_c`, `i`, `Q`, `section` (its label), `capacite`, `pente`,
  `longueur`, `z_fe` and `couverture`; `build_design` sets it as `design.ouvrages` after the profils en travers, with
  no new progress stage.

### 23.4 Where they show

- Profil en long (plan PDF and DXF modelspace): each culvert is drawn at its PK at the profile's scales (a buse an
  ellipse, a dalot a rectangle per cell), its invert at `z_fe`, labelled `OH n — <section> — PK 0+420`; plan (PDF and
  DXF): a line across the emprise at its PK, labelled `OH n`. The DXF draws both on a new `OUVRAGES` layer
  (colour 140, § 8).
- The XLSX gains a sheet `Ouvrages hydrauliques`: one row per culvert with every `OuvrageResult` field, then
  `periode_retour` and the edition (§ 23.1).
- Both PDF covers' INFORMATIONS PROJET box gains an `Ouvrages hydrauliques` row: the count and `T = 10 ans`.
- § 23.2 and § 23.3 warnings join `design.tangent_warnings` (§ 17.4). The profils en travers and the IFC file are
  unchanged.
- The CLI gains `--ouvrages-mode`, `--periode-retour` and a repeatable `--ouvrage PK,A,L,I[,C]`; the backend's
  `DesignConfigIn` and the SPA's form expose the mode, the return period (a select) and the culvert list (an
  editable table); the frozen Streamlit app takes the defaults (§ 15).
- Tests pin: `A = 0.5` km², `L = 1200` m, `I = 0.02`, `T = 10` with the defaults to `t_c` 20.66 min, `i` 68.08 mm/h,
  `Q` 4.73 m³/s and `Buse Ø1200` within 0.5 %; a synthetic TN with one V gives one low point at its PK within one
  `profile_sampling` step, and a given culvert inside the window replaces it; one fixture each for the three
  warnings; the sheet's rows and the DXF `OUVRAGES` entities on `samples/`.
