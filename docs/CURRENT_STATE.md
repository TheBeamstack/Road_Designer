# Current state

Claims and `## BLOCKED` are the STATE.md view on this lane's `diwan-state` branch (`state.py show`).

## Phase

Every row of R-roaddesigner-01 (V1.0.0), R-roaddesigner-02 (V1.0.1), R-roaddesigner-03 (V1.1.0) and M-roaddesigner-07 (V1.2.0 part 1) is done; their `owner:` checks and the `v1.0.0`/`v1.0.1`/`v1.1.0` tags remain (`docs/MILESTONES.toml`). M-roaddesigner-08 (V1.2.0 part 2) is specified in docs/INVARIANTS.md §21.

## What works

- The engine builds DXF, XLSX and both PDFs from an axe file and a terrain CSV (`build_design`, docs/INVARIANTS.md §4).
- Three surfaces run on it: the CLI, the Streamlit app, and the React SPA with its FastAPI backend (§15).
- CI runs `scripts/verify.sh` (engine and backend tests, vitest, then the React build) on every PR and on main.
- The backend allows CORS only for `https://rd.beam-stack.com` while `ALLOWED_ORIGIN` is unset (T-001).
- Every doc names `rd.beam-stack.com` as the SPA's origin; `*.pages.dev` appears only as the Cloudflare fallback (T-002).
- The Streamlit app is declared frozen and shows a notice pointing to `rd.beam-stack.com` (T-003).
- A job reports its stage and PDF page counter, and the SPA shows them (T-004, T-005).
- `build_design` on the samples is faster: vectorised terrain queries and ligne-rouge objective (T-006, T-007).
- A box-1 systemd timer pings `/health` every 20-120 min; the GitHub keep-alive workflow is gone (T-008).
- The SPA speaks English or French, asks consent before storing anything, counts runs in the browser, asks repeat users about the newsletter, serves `/privacy`, and self-hosts its fonts (§16, T-009–T-018).
- REFT figures cite their edition (`TO-CONFIRM` until the owner confirms), plan radii are checked, and custom values are flagged on every output (§17).
- The tracé carries clothoïdes, read from the axe file or computed, and every section its dévers, with a diagram (§18).
- The tracé can be read from LandXML, and the ligne rouge is checked for stopping sight distance (§19).
- ICTAAL and ARP presets sit beside the REFT ones, and every label names the preset's own standard (§20).

## What is broken or absent

- No chaussée structure is designed from traffic and plateforme class (§21).

## What is next

M-roaddesigner-08's rows against §21, once its spec PR merges: the catalogue tables and `chaussee.py`, the outputs, then the CLI, backend and SPA.
