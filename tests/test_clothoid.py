# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""K clothoïdes in the axe file (INVARIANTS § 18.1, § 18.4 samples bullet)."""
from __future__ import annotations

import math
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
from scipy.special import fresnel

from road_designer.axe_parser import AlignmentParser, ClothoidSegment
from road_designer.config import REFT_CAT_1
from road_designer.road_design import build_design
from road_designer.samples_api import generate_synthetic_terrain

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "sample_axe_clothoide.txt"

# D (heading THETA0) → K (κ 0 → 1/R) → C (R, left turn), A = √(L·R).
THETA0, R, LK, LD, LC = 0.6, 250.0, 90.0, 100.0, 60.0
A = math.sqrt(LK * R)


def _exact_clothoid(s):
    """Point and heading at arc length s of the exact clothoïde, from (LD, 0) rotated by THETA0."""
    scale = A * math.sqrt(math.pi)
    S, C = fresnel(s / scale)
    lx, ly = scale * C, scale * S
    c, si = math.cos(THETA0), math.sin(THETA0)
    p0 = np.array([LD * c, LD * si])
    return p0 + np.array([c * lx - si * ly, si * lx + c * ly]), THETA0 + s * s / (2 * A * A)


def _axe_text(a_value=A, end_shift=0.0):
    c, si = math.cos(THETA0), math.sin(THETA0)
    p1 = (LD * c, LD * si)
    p2, th2 = _exact_clothoid(LK)
    centre = p2 + R * np.array([-math.sin(th2), math.cos(th2)])
    th3 = th2 + LC / R
    p3 = centre - R * np.array([-math.sin(th3), math.cos(th3)])
    return "\n".join([
        "0.000 0.000 0.000",
        f"D1   GIS = 0g   {LD}",
        f"{LD:.6f} {p1[0]:.6f} {p1[1]:.6f}",
        f"K1   A = {a_value:.6f}   {LK}",
        f"{LD + LK:.6f} {p2[0] + end_shift:.6f} {p2[1]:.6f}",
        f"C1   XC = {centre[0]:.6f}",
        f"     YC = {centre[1]:.6f}",
        f"     R = {R:.6f}   {LC}",
        f"{LD + LK + LC:.6f} {p3[0]:.6f} {p3[1]:.6f}",
    ]) + "\n"


def _parse(tmp_path, text):
    axe = tmp_path / "axe.txt"
    axe.write_text(text)
    p = AlignmentParser(axe)
    return p, p.parse()


def test_clothoid_matches_exact_fresnel(tmp_path):
    p, segs = _parse(tmp_path, _axe_text())
    k = segs[1]
    assert isinstance(k, ClothoidSegment)
    assert (k.start_pk, k.end_pk, k.length) == pytest.approx((LD, LD + LK, LK))
    for s in np.linspace(0.0, LK, 10):
        pt, th = _exact_clothoid(s)
        assert np.hypot(*(k.point_at_distance(s) - pt)) < 1e-3
        tng = k.direction_at_distance(s)
        assert abs(math.atan2(tng[1], tng[0]) - th) < 1e-4
        nrm = k.normal_at_distance(s)
        assert np.allclose(nrm, [-tng[1], tng[0]])
    assert p.warnings == []


@pytest.mark.parametrize("text, line", [
    ("0 0 0\nK1 A = 10 10\n10 10 0\nD1 GIS=0g 10\n20 20 0\n", 2),
    ("0 0 0\nD1 GIS=0g 10\n10 10 0\nK1 A = 10 10\n20 20 0\n", 4),
    ("0 0 0\nD1 GIS=0g 10\n10 10 0\nK1 A = 10 10\n20 20 0\n"
     "K2 A = 10 10\n30 30 0\nD2 GIS=0g 10\n40 40 0\n", 4),
])
def test_misplaced_clothoid_names_its_line(tmp_path, text, line):
    with pytest.raises(ValueError, match=f"at line {line}:"):
        _parse(tmp_path, text)


def test_end_point_off_warns(tmp_path):
    p, _ = _parse(tmp_path, _axe_text(end_shift=0.2))
    assert len(p.warnings) == 1 and "point final" in p.warnings[0]


def test_a_off_by_more_than_one_percent_warns(tmp_path):
    p, _ = _parse(tmp_path, _axe_text(a_value=A * 1.02))
    assert len(p.warnings) == 1 and "A=" in p.warnings[0]
    p, _ = _parse(tmp_path, _axe_text(a_value=A * 1.005))
    assert p.warnings == []


def test_sample_has_a_clothoid_between_d_and_c():
    p = AlignmentParser(SAMPLE)
    segs = p.parse()
    kinds = [type(s).__name__ for s in segs]
    assert any(kinds[i - 1:i + 2] == ["LineSegment", "ClothoidSegment", "ArcSegment"]
               for i in range(1, len(kinds) - 1))
    assert p.warnings == []


def test_build_design_runs_on_the_clothoid_sample(tmp_path):
    terrain = generate_synthetic_terrain(SAMPLE, tmp_path / "terrain.csv")
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "Clothoïde"
    out = build_design(cfg, SAMPLE, terrain, tmp_path / "out", return_design=True)
    for kind in ("dxf", "xlsx", "pdf_plan", "pdf_pt"):
        assert Path(out[kind]).stat().st_size > 0
    assert not any(w.startswith("Clothoïde K") for w in out["warnings"])  # § 18.1 checks
