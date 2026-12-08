# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The XLSX and every profil en travers show the dévers of each side (INVARIANTS § 18.4)."""
from __future__ import annotations

from copy import deepcopy

import ezdxf
import openpyxl
import pytest
from pypdf import PdfReader

from road_designer.config import REFT_CAT_1
from road_designer.excel_export import COLUMNS
from road_designer.road_design import build_design, devers_at_pk
from tests.test_plan_radius import _write_axe, _write_terrain

# A left turn of R 300 < r_plan_min: the left falls 7 %, the right rises 7 %; the straights keep the crown.
ARC = "Dévers G 7,0 % — D -7,0 %"
CROWN = "Dévers G 2,5 % — D 2,5 %"


@pytest.fixture(scope="module")
def outputs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("devers")
    axe = _write_axe(tmp / "axe.txt", [("D", 300.0), ("C", 300.0, 150.0), ("D", 300.0)])
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "BET Test"
    return build_design(cfg, axe, _write_terrain(tmp / "tn.csv", axe), tmp, return_design=True)


def test_xlsx_has_both_devers_columns_after_pente_entrante(outputs):
    d = outputs["design"]
    ws = openpyxl.load_workbook(outputs["xlsx"])["Profil en long"]
    header = [c.value for c in ws[1]]
    assert header == COLUMNS and len(header) == 14
    k = header.index("Pente entrante (%)")
    assert header[k + 1:k + 3] == ["Dévers gauche (%)", "Dévers droit (%)"]
    rows = list(ws.iter_rows(min_row=2, max_row=1 + len(d.vert_pks), values_only=True))
    seen = set()
    for pk, row in zip(d.vert_pks, rows):
        d_left, d_right = devers_at_pk(d, float(pk))
        assert row[k + 1:k + 3] == pytest.approx((100 * d_left, 100 * d_right), abs=1e-3)
        seen.add((round(d_left, 3), round(d_right, 3)))
    assert {(0.025, 0.025), (0.07, -0.07)} <= seen
    # The TOTAUX footer stays under the segment volumes.
    totals = next(r for r in ws.iter_rows(values_only=True) if r[0] == "TOTAUX")
    cub = d.cubatures
    deb = header.index("V Déblai segment (m³)")
    assert totals[deb:deb + 2] == (round(cub.total_deb, 2), round(cub.total_rem, 2))


def test_pt_pdf_pages_read_the_devers_of_their_section(outputs):
    sections = outputs["design"].sections
    pages = PdfReader(outputs["pdf_pt"]).pages[1:]     # the cover first
    assert len(pages) == len(sections)
    labels = []
    for page, sec in zip(pages, sections):
        text = page.extract_text()
        dl, dr = (f"{round(100 * v, 1) + 0.0:.1f}".replace(".", ",") for v in sec.devers)
        label = f"Dévers G {dl} % — D {dr} %"
        assert label in text, sec.pk
        labels.append(label)
    assert ARC in labels and CROWN in labels


def test_dxf_pt_layouts_read_the_devers_on_pt_text(outputs):
    doc = ezdxf.readfile(outputs["dxf"])
    sections = outputs["design"].sections
    found = []
    for k, sec in enumerate(sections, start=1):
        texts = [e for e in doc.layouts.get(f"PT_{k:03d}").query("TEXT")
                 if e.dxf.text.startswith("Dévers G ")]
        assert len(texts) == 1, sec.pk
        assert texts[0].dxf.layer == "PT_TEXT"
        found.append(texts[0].dxf.text)
    assert ARC in found and CROWN in found
