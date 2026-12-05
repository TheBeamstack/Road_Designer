# Third-party notices

Road-Designer (Beamstack Community License 1.1) is built on the third-party
packages listed below. Each is distributed by its own authors under its own
license; none is owned by Beamstack. All but one test-only package are
**permissive** licenses (MIT, BSD-3-Clause, Apache-2.0, the BSD-style
Matplotlib License, or OFL-1.1 for the bundled font files), which is what allows the combined work to be offered under the Beamstack Community
License. The full license text of each package ships inside that package's
distribution (e.g. its `*.dist-info/` or `node_modules/<pkg>/LICENSE`).

This file is one of the **Notice Files** referenced by Section 1.18 of the
`LICENSE`. Keep it, `LICENSE`, and `NOTICE` together in every redistribution.

Versions below are the lower bounds pinned in the project's requirement files;
the license of each project applies to whatever compatible version is installed.

## Engine + CLI + Streamlit frontend (`requirements.txt`)

| Package | Pin | License | SPDX |
|---|---|---|---|
| streamlit | `>=1.39,<2.0` | Apache License 2.0 | `Apache-2.0` |
| ezdxf | `>=1.3.4,<2.0` | MIT License | `MIT` |
| numpy | `>=1.26,<3.0` | BSD 3-Clause | `BSD-3-Clause` |
| scipy | `>=1.13,<2.0` | BSD 3-Clause | `BSD-3-Clause` |
| pandas | `>=2.2,<3.0` | BSD 3-Clause | `BSD-3-Clause` |
| openpyxl | `>=3.1,<4.0` | MIT License | `MIT` |
| matplotlib | `>=3.9,<4.0` | Matplotlib License (BSD-style, PSF-derived) | `matplotlib` / `PSF-2.0` |
| pytest | `>=8.0` | MIT License (test only) | `MIT` |
| pypdf | `>=4.0,<7.0` | BSD 3-Clause (test only) | `BSD-3-Clause` |

## FastAPI backend (`backend/requirements.txt`) — adds

| Package | Pin | License | SPDX |
|---|---|---|---|
| fastapi | `>=0.115,<1.0` | MIT License | `MIT` |
| uvicorn | `>=0.30,<1.0` | BSD 3-Clause | `BSD-3-Clause` |
| python-multipart | `>=0.0.9,<1.0` | Apache License 2.0 | `Apache-2.0` |
| pydantic | `>=2.7,<3.0` | MIT License | `MIT` |
| httpx | `>=0.27,<1.0` | BSD 3-Clause (test only) | `BSD-3-Clause` |

(uvicorn's `[standard]` extra pulls in, among others, `uvloop` — MIT/Apache-2.0,
`httptools` — MIT, `websockets` — BSD-3-Clause, `watchfiles` — MIT,
`python-dotenv` — BSD-3-Clause. All permissive.)

## React frontend (`frontends/react/package.json`)

| Package | Range | License | SPDX |
|---|---|---|---|
| react | `^18.3.1` | MIT License | `MIT` |
| react-dom | `^18.3.1` | MIT License | `MIT` |
| clsx | `^2.1.1` | MIT License | `MIT` |
| tailwind-merge | `^2.5.4` | MIT License | `MIT` |
| @fontsource/archivo | `^5.3.0` | SIL Open Font License 1.1 (font files) | `OFL-1.1` |
| @fontsource/ibm-plex-sans | `^5.3.0` | SIL Open Font License 1.1 (font files) | `OFL-1.1` |
| @fontsource/ibm-plex-mono | `^5.3.0` | SIL Open Font License 1.1 (font files) | `OFL-1.1` |
| vite | `^5.4.10` | MIT License | `MIT` |
| @vitejs/plugin-react | `^4.3.3` | MIT License | `MIT` |
| tailwindcss | `^3.4.14` | MIT License | `MIT` |
| postcss | `^8.4.47` | MIT License | `MIT` |
| autoprefixer | `^10.4.20` | MIT License | `MIT` |
| typescript | `^5.6.3` | Apache License 2.0 | `Apache-2.0` |
| @types/node, @types/react, @types/react-dom | `^22 / ^18` | MIT License (DefinitelyTyped) | `MIT` |
| happy-dom | `^21.0.4` | MIT License (test only) | `MIT` |
| vitest | `^4.1.11` | MIT License (test only) | `MIT` |
| lightningcss (via vitest's own vite 8) | `1.33.0` | Mozilla Public License 2.0 (test only) | `MPL-2.0` |

## Notes on compatibility

- **No strong-copyleft dependency** (no GPL / LGPL / AGPL) is present in any of
  the three surfaces. The one weak-copyleft package, lightningcss (MPL-2.0,
  file-level), is unmodified test tooling and is not in the SPA's `dist/` build
  output, so relicensing the larger work under the Beamstack Community License
  is unobstructed.
- The **OFL-1.1 font files** (Archivo, IBM Plex Sans, IBM Plex Mono) ship
  unmodified in the SPA's `dist/`; OFL-1.1 keeps only the fonts themselves under
  its terms and lets them be bundled with software under any licence, so it does
  not reach the Beamstack-licensed code.
- **Apache-2.0 components** (streamlit, python-multipart, typescript) require
  their `NOTICE` (if any) and license to be preserved on redistribution — this
  file plus the packages' bundled license texts satisfy that.
- The **Matplotlib License** is a BSD-style permissive license; matplotlib must
  keep its copyright notice, which travels inside the installed package.
- If you add a dependency under a copyleft or source-available license, record
  it here and check it against Section 3 of the `LICENSE` before shipping.
