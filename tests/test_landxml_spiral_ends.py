# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""A LandXML Spiral first, last or next to a Spiral (INVARIANTS § 18.3, § 19.1)."""
from __future__ import annotations

import math
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest

from road_designer.axe_parser import ArcSegment, ClothoidSegment, LineSegment
from road_designer.config import REFT_CAT_1
from road_designer.road_design import (RoadDesign, arc_devers, build_design,
                                       clothoid_warnings, devers_at_pk)
from tests.test_landxml import _doc, _el
from tests.test_plan_radius import _write_terrain

R, LS = 500.0, 70.0


def _xml(path, blocks):
    """LandXML from ('L', len) / ('C', signed R, len) / ('S', k0, k1, len) blocks,
    start (0, 0) heading east; a Spiral carries a <PI> on its start tangent."""
    p, h, els = np.array([0.0, 0.0]), 0.0, []
    for b in blocks:
        u = np.array([math.cos(h), math.sin(h)])
        if b[0] == "L":
            q = p + b[1] * u
            els.append(_el("Line", "", Start=p, End=q))
        elif b[0] == "C":
            r, length = b[1], b[2]
            c = p + r * np.array([-u[1], u[0]])
            a, v = length / r, p - c
            q = c + np.array([v[0] * math.cos(a) - v[1] * math.sin(a),
                              v[0] * math.sin(a) + v[1] * math.cos(a)])
            rot = "ccw" if r > 0 else "cw"
            els.append(_el("Curve", f'length="{length}" radius="{abs(r)}" rot="{rot}"',
                           Start=p, Center=c, End=q))
            h += a
        else:
            k0, k1, length = b[1], b[2], b[3]
            seg = ClothoidSegment(p, p, h, k0, k1, 1.0, 0.0, length)
            q = seg.computed_end
            sign = 1.0 if (k0 or k1) > 0 else -1.0
            rad = lambda k: "INF" if k == 0 else f"{1 / abs(k):.9f}"
            rot = "ccw" if sign > 0 else "cw"
            els.append(_el("Spiral", f'length="{length}" radiusStart="{rad(k0)}" '
                                     f'radiusEnd="{rad(k1)}" rot="{rot}"',
                           Start=p, PI=p + 10.0 * u, End=q))
            h += k0 * length + (k1 - k0) * length / 2.0
        p = q
    path.write_text(_doc(els), encoding="utf-8")
    return path


# The ligne rouge needs at least four stations (its spline is cubic).
PAD = [("L", 150.0), ("C", 2000.0, 100.0), ("L", 150.0)]
SPIRAL_LAST = PAD + [("S", 0.0, 1 / R, LS)]
SPIRAL_FIRST = [("S", -1 / R, 0.0, LS)] + PAD
REVERSE_S = [("L", 150.0), ("S", 0.0, 1 / R, LS), ("C", R, 100.0), ("S", 1 / R, 0.0, LS),
             ("S", 0.0, -1 / R, LS), ("C", -R, 100.0), ("S", -1 / R, 0.0, LS), ("L", 150.0)]
ALIGNMENTS = {"spiral_last": SPIRAL_LAST, "spiral_first": SPIRAL_FIRST,
              "reverse_s": REVERSE_S}


def _design(tmp_path, blocks, mode="file"):
    axe = _xml(tmp_path / "axe.xml", blocks)
    cfg = deepcopy(REFT_CAT_1)
    cfg.clothoid_mode = mode
    return RoadDesign(_write_terrain(tmp_path / "tn.csv", axe), axe, cfg)


@pytest.mark.parametrize("name", ALIGNMENTS)
@pytest.mark.parametrize("mode", ["file", "compute"])
def test_build_design_runs(tmp_path, name, mode):
    axe = _xml(tmp_path / "axe.xml", ALIGNMENTS[name])
    cfg = deepcopy(REFT_CAT_1)
    cfg.clothoid_mode = mode
    cfg.cartouche.company_name = "LandXML"
    out = build_design(cfg, axe, _write_terrain(tmp_path / "tn.csv", axe), tmp_path / "out")
    for kind in ("dxf", "xlsx", "pdf_plan", "pdf_pt"):
        assert Path(out[kind]).stat().st_size > 0
    assert not any(w.startswith("LandXML") for w in out["warnings"])


def test_spiral_last_ends_on_the_state_of_its_end_curvature(tmp_path):
    d = _design(tmp_path, SPIRAL_LAST)
    sp = d.segments[-1]
    assert isinstance(sp, ClothoidSegment)
    c = d.cfg.typical_section.crown_slope
    assert devers_at_pk(d, sp.start_pk) == pytest.approx((c, c))
    assert devers_at_pk(d, sp.end_pk) == pytest.approx(arc_devers(R, d.cfg))
    mid = devers_at_pk(d, sp.start_pk + LS / 2)
    assert mid == pytest.approx(tuple((a + b) / 2 for a, b in zip((c, c), arc_devers(R, d.cfg))))


def test_spiral_first_starts_on_the_state_of_its_start_curvature(tmp_path):
    d = _design(tmp_path, SPIRAL_FIRST)
    sp = d.segments[0]
    assert isinstance(sp, ClothoidSegment)
    c = d.cfg.typical_section.crown_slope
    assert devers_at_pk(d, sp.start_pk) == pytest.approx(arc_devers(-R, d.cfg))
    assert devers_at_pk(d, sp.end_pk) == pytest.approx((c, c))


def test_two_adjacent_spirals_are_continuous_at_their_station(tmp_path):
    d = _design(tmp_path, REVERSE_S)
    segs = d.segments
    i = next(k for k in range(len(segs) - 1)
             if isinstance(segs[k], ClothoidSegment) and isinstance(segs[k + 1], ClothoidSegment))
    pk = segs[i].end_pk
    c = d.cfg.typical_section.crown_slope
    before, after = devers_at_pk(d, pk - 1e-6), devers_at_pk(d, pk + 1e-6)
    assert before == pytest.approx(after, abs=1e-6)
    assert devers_at_pk(d, pk) == pytest.approx((c, c))
    # Each half still runs to its arc's state on the arc side.
    assert devers_at_pk(d, segs[i - 1].end_pk) == pytest.approx(arc_devers(R, d.cfg))
    assert devers_at_pk(d, segs[i + 2].start_pk) == pytest.approx(arc_devers(-R, d.cfg))


def test_two_adjacent_spirals_meet_on_their_common_nonzero_curvature(tmp_path):
    # An egg: the Spirals share k = 1/R, so neither reads the other as a straight.
    d = _design(tmp_path, [("L", 150.0), ("S", 0.0, 1 / R, LS), ("S", 1 / R, 1 / 300.0, LS),
                           ("C", 300.0, 100.0), ("S", 1 / 300.0, 0.0, LS), ("L", 150.0)])
    pk = d.segments[1].end_pk
    assert devers_at_pk(d, pk - 1e-6) == pytest.approx(arc_devers(R, d.cfg), abs=1e-6)
    assert devers_at_pk(d, pk + 1e-6) == pytest.approx(arc_devers(R, d.cfg), abs=1e-6)


def test_file_mode_warning_reads_the_open_end_curvature(tmp_path):
    # A 90 m spiral last, ending at R = 1000: its L is max(68, 1000/9) = 111 m.
    d = _design(tmp_path, PAD + [("S", 0.0, 1 / 1000.0, 90.0)])
    assert clothoid_warnings(d.segments, d.cfg) == [
        "Clothoïde trop courte : PK 1+400, L=90 m, R=1000 m (Lmin 111.1 m)"]
    # Spiral first: its predecessor is not the last element (a Curve here).
    d = _design(tmp_path, [("S", 1 / 1000.0, 0.0, 90.0), ("L", 100.0), ("C", 300.0, 50.0)])
    assert any(w.startswith("Clothoïde trop courte : PK 1+000, L=90 m, R=1000 m")
               for w in clothoid_warnings(d.segments, d.cfg))
    assert not any("R=300" in w for w in clothoid_warnings(d.segments, d.cfg)
                   if w.startswith("Clothoïde trop courte"))


def test_compute_mode_keeps_the_spirals(tmp_path):
    d = _design(tmp_path, [("S", -1 / R, 0.0, LS), ("L", 200.0), ("C", R, 200.0), ("L", 200.0)], mode="compute")
    assert [type(s) for s in d.segments] == [ClothoidSegment, LineSegment, ClothoidSegment,
                                            ArcSegment, ClothoidSegment, LineSegment]
