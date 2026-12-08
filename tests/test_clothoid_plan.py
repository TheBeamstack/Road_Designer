# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The plan (PDF and DXF) annotates each clothoïde A=… L=… with ticks at both ends (INVARIANTS § 18.4, § 8)."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import ezdxf
import numpy as np
import pytest
from pypdf import PdfReader

from road_designer.config import REFT_CAT_1
from road_designer.road_design import build_design
from road_designer.samples_api import generate_synthetic_terrain

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "sample_axe_clothoide.txt"
# K1–K4 of the sample: (A, L).
LABELS = ["A=200.000  L=80.000", "A=200.000  L=80.000",
          "A=154.919  L=60.000", "A=154.919  L=60.000"]


@pytest.fixture(scope="module")
def outputs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("clothoid_plan")
    terrain = generate_synthetic_terrain(SAMPLE, tmp / "terrain.csv")
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "BET Test"
    return build_design(cfg, SAMPLE, terrain, tmp / "out", return_design=True)


def test_a_clothoid_is_neither_an_arc_nor_a_straight(outputs):
    d = outputs["design"]
    assert len(list(d.get_arc_annotations())) == 2
    assert len(list(d.get_line_annotations())) == 3
    assert [a["label"] for a in d.get_clothoid_annotations()] == LABELS


def test_dxf_labels_and_ticks_each_clothoid(outputs):
    d = outputs["design"]
    msp = ezdxf.readfile(outputs["dxf"]).modelspace()
    texts = [t.dxf.text for t in msp.query('TEXT[layer=="ARC_ARROW"]')]
    assert sorted(t for t in texts if t.startswith("A=")) == sorted(LABELS)
    ticks = [(np.array(l.dxf.start)[:2] + np.array(l.dxf.end)[:2]) / 2
             for l in msp.query('LINE[layer=="TICKS"]')]
    for ann in d.get_clothoid_annotations():
        for end, tangent in ((ann["start_xy_rot"], ann["start_tangent_rot"]),
                             (ann["end_xy_rot"], ann["end_tangent_rot"])):
            assert end is not None
            at_end = [l for l in msp.query('LINE[layer=="TICKS"]')
                      if np.allclose((np.array(l.dxf.start)[:2] + np.array(l.dxf.end)[:2]) / 2,
                                     end, atol=1e-6)]
            # Shared with the neighbouring arc's tick at the same station; ours is
            # perpendicular to the clothoïde's own tangent there.
            assert any(abs(np.dot(np.array(l.dxf.end)[:2] - np.array(l.dxf.start)[:2],
                                  tangent)) < 1e-6 for l in at_end)
    # One tick per end of each arc and each clothoïde, nothing else.
    assert len(ticks) == 2 * (2 + 4)


def test_plan_pdf_text_labels_each_clothoid(outputs):
    text = "".join(p.extract_text() for p in PdfReader(outputs["pdf_plan"]).pages[1:])
    for label in set(LABELS):
        assert label.replace("  ", " ") in " ".join(text.split())
