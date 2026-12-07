# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Compute mode inserts symmetric clothoïdes into each D–C–D (INVARIANTS § 18.2)."""
from __future__ import annotations

import math
from copy import deepcopy

import numpy as np
import pytest
from scipy.special import fresnel

from road_designer.axe_parser import (AlignmentParser, ArcSegment, ClothoidSegment, LineSegment,
                                      format_pk)
from road_designer.config import REFT_CAT_1
from road_designer.road_design import RoadDesign, compute_clothoids
from tests.test_plan_radius import _write_axe, _write_terrain


def _cfg():
    cfg = deepcopy(REFT_CAT_1)
    cfg.clothoid_mode = "compute"
    return cfg


def _parse(tmp_path, blocks):
    p = AlignmentParser(_write_axe(tmp_path / "axe.txt", blocks))
    p.parse()
    return p


def _shift(r, length):
    """Exact (Fresnel) shift p and abscissa k of a clothoïde 0 → 1/r of the given length."""
    a = math.sqrt(r * length)
    scale = a * math.sqrt(math.pi)
    s, c = fresnel(length / scale)
    x, y, tau = scale * c, scale * s, length / (2 * r)
    return y - r * (1 - math.cos(tau)), x - r * math.sin(tau)


def _heading(v):
    return math.atan2(v[1], v[0])


def _on_line(pt, line):
    w = pt - line.start
    return abs(w[0] * line.direction[1] - w[1] * line.direction[0])


@pytest.mark.parametrize("r, arc_len, l_expected", [
    (500.0, 300.0, 68.0),      # clothoid_l_min governs
    (-500.0, 300.0, 68.0),     # right turn
    (900.0, 400.0, 100.0),     # R / 9 governs
])
def test_d_c_d_becomes_d_k_c_k_d(tmp_path, r, arc_len, l_expected):
    p = _parse(tmp_path, [("D", 300.0), ("C", r, arc_len), ("D", 300.0)])
    d1, c0, d2 = p.segments
    assert compute_clothoids(p, _cfg()) == []
    segs = p.segments
    assert [type(s) for s in segs] == [LineSegment, ClothoidSegment, ArcSegment,
                                       ClothoidSegment, LineSegment]
    # Both straights keep their lines; R is kept.
    for new, old in ((segs[0], d1), (segs[4], d2)):
        assert np.allclose(new.direction, old.direction, atol=1e-12)
        assert _on_line(new.start, old) < 1e-9 and _on_line(new.end, old) < 1e-9
    assert segs[2].radius == r
    # Each clothoïde has length max(clothoid_l_min, R / 9).
    assert segs[1].length == pytest.approx(l_expected) == segs[3].length
    # The centre moves inward along the bisector by p / cos(Δ/2); the file's
    # coordinates carry 1e-4 m, so the checks hold to 1 mm.
    shift, _ = _shift(abs(r), l_expected)
    u1, u2 = d1.direction, d2.direction
    w, cr = d2.start - d1.end, u1[0] * u2[1] - u1[1] * u2[0]
    delta = abs(math.atan2(cr, float(np.dot(u1, u2))))
    assert delta == pytest.approx(arc_len / abs(r), abs=1e-5)
    vertex = d1.end + (w[0] * u2[1] - w[1] * u2[0]) / cr * u1
    inward = (u2 - u1) / np.hypot(*(u2 - u1))
    old_centre = vertex + abs(r) / math.cos(delta / 2) * inward
    assert np.hypot(*(old_centre - c0.center)) < 1e-3
    moved = segs[2].center - old_centre
    assert np.hypot(*(moved - shift / math.cos(delta / 2) * inward)) < 1e-6
    # Position and tangent are continuous at every station.
    for a, b in zip(segs, segs[1:]):
        assert np.hypot(*(a.point_at_distance(a.length) - b.point_at_distance(0.0))) < 1e-3
        assert abs(_heading(a.direction_at_distance(a.length))
                   - _heading(b.direction_at_distance(0.0))) < 1e-4
        assert a.end_pk == pytest.approx(b.start_pk)
    assert np.allclose(segs[0].start, d1.start) and np.allclose(segs[4].end, d2.end)


def test_every_later_station_pk_is_rechained(tmp_path):
    blocks = [("D", 300.0), ("C", 500.0, 300.0), ("D", 400.0), ("C", -900.0, 400.0),
              ("D", 300.0), ("C", 50.0, 1.0), ("D", 200.0)]  # last arc: skipped, kept
    p = _parse(tmp_path, blocks)
    old_end = p.station_points[-1][0]
    compute_clothoids(p, _cfg())
    st, segs = p.station_points, p.segments
    assert len(st) == len(segs) + 1 == 12
    for k, s in enumerate(segs):
        assert (st[k][0], st[k + 1][0]) == pytest.approx((s.start_pk, s.end_pk))
        assert np.allclose(st[k + 1][1:], s.end)
        geom = np.hypot(*(s.end - s.start)) if isinstance(s, LineSegment) else s.length
        assert s.end_pk - s.start_pk == pytest.approx(geom, abs=1e-3)
    # Each insertion changes the length by 2L + R(Δ − 2τ) − RΔ − 2(T − R tan(Δ/2)).
    gain = 0.0
    for r, arc_len, length in ((500.0, 300.0, 68.0), (900.0, 400.0, 100.0)):
        delta, tau = arc_len / r, length / (2 * r)
        shift, k = _shift(r, length)
        t = (r + shift) * math.tan(delta / 2) + k
        gain += 2 * length + r * (delta - 2 * tau) - arc_len - 2 * (t - r * math.tan(delta / 2))
    assert st[-1][0] == pytest.approx(old_end + gain, abs=1e-3)  # file coordinates: 1e-4 m


def test_skip_warning_names_the_rechained_pk(tmp_path):
    # Four insertions move the skipped last arc from PK 4+300 to 4+299.
    blocks = [("D", 300.0)] + [("C", 500.0, 300.0), ("D", 400.0),
                               ("C", -900.0, 400.0), ("D", 400.0)] * 2 + [("C", 50.0, 1.0), ("D", 200.0)]
    p = _parse(tmp_path, blocks)
    file_pk = p.segments[-2].start_pk
    warns = compute_clothoids(p, _cfg())
    arc = p.segments[-2]
    assert isinstance(arc, ArcSegment) and format_pk(arc.start_pk) != format_pk(file_pk)
    assert warns == [f"Clothoïdes non insérées : PK {format_pk(arc.start_pk)}, R=50 m (L 68 m) "
                     "— déviation ou alignement droit trop court"]


@pytest.mark.parametrize("blocks, why", [
    ([("D", 300.0), ("C", 500.0, 60.0), ("D", 300.0)], "deflection"),  # Δ = 0.12 < 2τ = 0.136
    ([("D", 30.0), ("C", 500.0, 300.0), ("D", 300.0)], "straight"),    # T ≈ 189 > 30 + 155
    ([("D", 300.0), ("C", 500.0, 300.0), ("D", 30.0)], "straight"),
])
def test_insertion_that_cannot_fit_is_skipped_with_its_warning(tmp_path, blocks, why):
    p = _parse(tmp_path, blocks)
    before = [(type(s), s.start_pk, s.end_pk) for s in p.segments]
    pk = p.segments[1].start_pk
    assert compute_clothoids(p, _cfg()) == [
        f"Clothoïdes non insérées : PK 1+{int(pk) - 1000:03d}, R=500 m (L 68 m) "
        f"— déviation ou alignement droit trop court"]
    assert [(type(s), s.start_pk, s.end_pk) for s in p.segments] == before


def test_skipped_junctions_keep_file_mode_warnings_others_none(tmp_path):
    blocks = [("D", 30.0), ("C", 500.0, 300.0), ("D", 300.0), ("C", -600.0, 300.0), ("D", 300.0)]
    axe = _write_axe(tmp_path / "axe.txt", blocks)
    d = RoadDesign(_write_terrain(tmp_path / "tn.csv", axe), axe, _cfg())
    got = [w for w in d.tangent_warnings
           if w.startswith(("Clothoïde", "Raccordement sans clothoïde"))]
    assert got == [
        "Clothoïdes non insérées : PK 1+030, R=500 m (L 68 m) "
        "— déviation ou alignement droit trop court",
        "Raccordement sans clothoïde : PK 1+030, R=500 m (Lmin 68 m)",
        "Raccordement sans clothoïde : PK 1+330, R=500 m (Lmin 68 m)",
    ]
    assert [type(s) for s in d.segments][2:] == [LineSegment, ClothoidSegment, ArcSegment,
                                                 ClothoidSegment, LineSegment]
    assert d.station_vertices is d.parser.station_points and len(d.vert_pks) == 8


def test_samples_build_in_compute_mode(axe_path, terrain_path):
    d = RoadDesign(terrain_path, axe_path, _cfg())
    assert np.all(np.diff(d.dense_pks) > 0)
    assert len(d.vert_pks) == len(d.segments) + 1
