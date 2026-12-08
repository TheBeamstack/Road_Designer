# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""A dévers diagram runs under the profile in the plan PDF and the DXF (INVARIANTS § 18.4, § 8)."""
from __future__ import annotations

from copy import deepcopy

import ezdxf
import numpy as np
import pytest
from pypdf import PdfReader

from road_designer import pdf_direct
from road_designer.config import REFT_CAT_1
from road_designer.cross_section import devers_diagram
from road_designer.road_design import build_design, devers_at_pk
from tests.test_plan_radius import _write_axe, _write_terrain

# D 300 (PK 1000–1300), left turn R 300 (1300–1450), D 300 (1450–1750): the crown ramps over the
# straights' last/first 68 m to G 7 % / D −7 % on the arc. sheet_length_pk 500 gives two pages.
ARC = (1300.0, 1450.0)


@pytest.fixture(scope="module")
def outputs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("devers_diagram")
    axe = _write_axe(tmp / "axe.txt", [("D", 300.0), ("C", 300.0, 150.0), ("D", 300.0)])
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "BET Test"
    return build_design(cfg, axe, _write_terrain(tmp / "tn.csv", axe), tmp, return_design=True)


def test_devers_diagram_vertices_follow_devers_at_pk(outputs):
    d = outputs["design"]
    left, right = devers_diagram(d, float(d.vert_pks[0]), float(d.vert_pks[-1]))
    for k, pts in enumerate((left, right)):
        pks = [pk for pk, _ in pts]
        for pk in np.linspace(pks[0] + 0.5, pks[-1] - 0.5, 97):
            assert np.interp(pk, pks, [v for _, v in pts]) == pytest.approx(
                devers_at_pk(d, float(pk))[k], abs=1e-6)
    # Vertices only where the slope changes: crown → ramp → arc → ramp → crown.
    assert [v for _, v in left] == [0.025, 0.025, 0.07, 0.07, 0.025, 0.025]
    assert [v for _, v in right] == [0.025, 0.025, -0.07, -0.07, 0.025, 0.025]
    assert [pk for pk, _ in left][2:4] == pytest.approx(ARC)


class _Capture:
    def __init__(self):
        self.figs = []

    def savefig(self, fig):
        self.figs.append(fig)


def _texts(ax, prefix):
    return [t for t in ax.texts if t.get_text().startswith(prefix)]


def test_each_plan_pdf_page_has_the_devers_band_between_grade_and_bruckner(outputs):
    d = outputs["design"]
    windows = pdf_direct._plan_windows(d)
    assert len(windows) >= 2
    for page, (pk_a, pk_b) in enumerate(windows, start=1):
        cap = _Capture()
        pdf_direct._render_plan_page(cap, d, pk_a, pk_b, page, len(windows))
        ax = next(a for a in cap.figs[0].axes if _texts(a, "Bruckner"))
        (title,) = _texts(ax, "Dévers (%)")
        y_band = title.get_position()[1]
        y_grade = min(t.get_position()[1] for t in _texts(ax, "L="))
        y_bruck = _texts(ax, "Bruckner")[0].get_position()[1]
        assert y_bruck < y_band < y_grade
        lines = {ln.get_gid(): ln for ln in ax.lines if ln.get_gid()}
        assert {"devers_left", "devers_right"} <= set(lines)
        # PK-aligned: the same axes as the profile, x = pk_to_x(pk) of each vertex.
        assert any(ln.get_label() == "Projet" for ln in ax.lines)
        for k, gid in enumerate(("devers_left", "devers_right")):
            pts = devers_diagram(d, pk_a, pk_b)[k]
            assert list(lines[gid].get_xdata()) == pytest.approx([d.pk_to_x(pk) for pk, _ in pts])
            ys = np.asarray(lines[gid].get_ydata())
            assert ys.max() < y_grade and ys.min() > y_bruck


def test_plan_pdf_text_carries_the_band_title_on_every_page(outputs):
    pages = PdfReader(outputs["pdf_plan"]).pages[1:]
    assert pages and all("Dévers (%)" in p.extract_text() for p in pages)


def test_dxf_devers_row_on_layer_devers_above_the_bruckner(outputs):
    d = outputs["design"]
    doc = ezdxf.readfile(outputs["dxf"])
    assert doc.layers.get("DEVERS").color == 30
    msp = doc.modelspace()
    polys = msp.query('LWPOLYLINE[layer=="DEVERS"]')
    assert len(polys) == 2
    left, right = devers_diagram(d, float(d.vert_pks[0]), float(d.vert_pks[-1]))
    texts = [t.dxf.text for t in msp.query('TEXT[layer=="DEVERS"]')]
    assert "Dévers (%)" in texts
    assert {"G 2,5", "G 7,0", "D 2,5", "D -7,0"} <= set(texts)
    assert len(texts) == 1 + len(left) + len(right)
    y_zero = None
    for poly, pts in zip(polys, (left, right)):
        xy = np.array([(p[0], p[1]) for p in poly.get_points()])
        assert xy[:, 0] == pytest.approx([d.pk_to_x(pk) for pk, _ in pts])
        # Linear in the dévers, one zero and one scale for both sides.
        a, b = np.polyfit([v for _, v in pts], xy[:, 1], 1)
        assert xy[:, 1] == pytest.approx(a * np.array([v for _, v in pts]) + b)
        assert a > 0 and (y_zero is None or b == pytest.approx(y_zero))
        y_zero = b

    def line_y(layer):
        return [y for e in msp.query(f'LINE[layer=="{layer}"]') for y in (e.dxf.start.y, e.dxf.end.y)]

    devers_y = line_y("DEVERS")
    bruck_y = [p[1] for e in msp.query('LWPOLYLINE[layer=="BRUCKNER"]') for p in e.get_points()]
    bruck_y += line_y("BRUCKNER_BASE")
    assert bruck_y and max(bruck_y) < min(devers_y)
    # …and the row sits under the table's curvature diagram.
    table_y = line_y("TABLE") + line_y("CURV_DIAG")
    assert max(devers_y) < min(table_y)
