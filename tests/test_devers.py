# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Every cross-section carries its dévers (INVARIANTS § 18.3)."""
from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest

from road_designer.config import REFT_CAT_1
from road_designer.cross_section import all_sections, section_at_pk
from road_designer.cubature import compute_cubatures
from road_designer.road_design import RoadDesign, arc_devers, devers_at_pk
from tests.test_clothoid_warnings import _write_dkc
from tests.test_plan_radius import _design, _write_terrain

C = 0.025          # CAT_1 crown_slope
CFG = deepcopy(REFT_CAT_1)   # r_non_deverse 1300, r_devers_min 900, r_plan_min 425, devers_max 0.07


def _between(r):   # d linear in 1/R from C at r_devers_min to devers_max at r_plan_min
    return C + (0.07 - C) * (1 / r - 1 / 900) / (1 / 425 - 1 / 900)


@pytest.mark.parametrize("r, d", [
    (1300.0, None), (5000.0, None),        # R ≥ r_non_deverse: crown
    (1299.0, C), (900.0, C),               # one plane falling crown_slope inwards
    (600.0, _between(600.0)), (425.0, 0.07),
    (200.0, 0.07),                         # capped at devers_max
])
def test_arc_devers_both_turn_signs(r, d):
    if d is None:
        assert arc_devers(r, CFG) == arc_devers(-r, CFG) == (C, C)
        return
    # Left turn (+R): the inside is the left; right turn (−R): the right.
    np.testing.assert_allclose(arc_devers(r, CFG), (d, -d), rtol=0, atol=1e-12)
    np.testing.assert_allclose(arc_devers(-r, CFG), (-d, d), rtol=0, atol=1e-12)


def test_devers_at_pk_on_arcs_and_straights(tmp_path):
    d = _design(tmp_path, [("D", 300.0), ("C", 600.0, 150.0), ("D", 300.0),
                           ("C", -1000.0, 150.0), ("D", 300.0)])
    assert devers_at_pk(d, 1100.0) == (C, C)
    assert devers_at_pk(d, 1375.0) == arc_devers(600.0, CFG)
    assert devers_at_pk(d, 1825.0) == (-C, C)


def test_junction_without_clothoid_runs_over_l_on_the_straight(tmp_path):
    # L = max(68, 600 / 9) = 68 m on each straight, ending at the arc.
    d = _design(tmp_path, [("D", 300.0), ("C", 600.0, 150.0), ("D", 300.0)])
    s = np.array(arc_devers(600.0, CFG))
    crown = np.array((C, C))
    for pk, f in [(1200.0, 0.0), (1232.0, 0.0), (1266.0, 0.5), (1300.0, 1.0),
                  (1450.0, 1.0), (1484.0, 0.5), (1518.0, 0.0), (1600.0, 0.0)]:
        np.testing.assert_allclose(devers_at_pk(d, pk), crown + f * (s - crown), atol=1e-12)
    assert not [w for w in d.tangent_warnings if w.startswith("Transition de dévers")]


def test_change_halved_on_a_straight_changing_at_both_ends_and_warned(tmp_path):
    # The middle straight (100 m) changes at both ends: each change gets 50 m < L 68 m.
    d = _design(tmp_path, [("D", 300.0), ("C", 600.0, 150.0), ("D", 100.0),
                           ("C", -600.0, 150.0), ("D", 300.0)])
    s1, s2 = np.array(arc_devers(600.0, CFG)), np.array(arc_devers(-600.0, CFG))
    crown = np.array((C, C))
    np.testing.assert_allclose(devers_at_pk(d, 1475.0), (s1 + crown) / 2, atol=1e-12)
    np.testing.assert_allclose(devers_at_pk(d, 1500.0), crown, atol=1e-12)
    np.testing.assert_allclose(devers_at_pk(d, 1525.0), (s2 + crown) / 2, atol=1e-12)
    np.testing.assert_allclose(devers_at_pk(d, 1249.0), (s1 + 3 * crown) / 4, atol=1e-12)
    assert [w for w in d.tangent_warnings if w.startswith("Transition de dévers")] == [
        "Transition de dévers trop courte : PK 1+450, R=600 m, L=50 m (Lmin 68 m)",
        "Transition de dévers trop courte : PK 1+550, R=600 m, L=50 m (Lmin 68 m)",
    ]


def test_change_along_a_clothoid_is_linear_in_pk(tmp_path):
    # D (0–100) → K (100–170) → C (R 250, 170–230): the change runs on the K alone.
    axe = _write_dkc(tmp_path / "axe.txt", 250.0, 70.0)
    d = RoadDesign(_write_terrain(tmp_path / "tn.csv", axe), axe, deepcopy(REFT_CAT_1))
    s = np.array(arc_devers(250.0, CFG))
    crown = np.array((C, C))
    for pk, f in [(50.0, 0.0), (99.0, 0.0), (100.0, 0.0), (117.5, 0.25), (135.0, 0.5),
                  (170.0, 1.0), (200.0, 1.0)]:
        np.testing.assert_allclose(devers_at_pk(d, pk), crown + f * (s - crown), atol=1e-12)


def test_section_rotates_about_the_axis(tmp_path):
    d = _design(tmp_path, [("D", 300.0), ("C", 300.0, 150.0), ("D", 300.0)])
    pk = 1375.0
    d_left, d_right = devers_at_pk(d, pk)
    assert (d_left, d_right) == (0.07, -0.07)       # left turn, R 300 < r_plan_min
    sec = section_at_pk(d, pk)
    z = sec.z_axis_proj
    assert z == float(d.v_align.get_z(pk))
    pts = {round(t, 6): zz for t, zz, _ in sec.projet_break_points}
    assert pts[0.0] == z
    np.testing.assert_allclose(pts[-3.5], z - d_left * 3.5, atol=1e-12)
    np.testing.assert_allclose(pts[3.5], z - d_right * 3.5, atol=1e-12)
    np.testing.assert_allclose(pts[-5.0], pts[-3.5] - max(0.04, d_left) * 1.5, atol=1e-12)
    np.testing.assert_allclose(pts[5.0], pts[3.5] - max(0.04, d_right) * 1.5, atol=1e-12)


def test_negative_t_is_the_left_of_the_axis(tmp_path):
    # Heading east, the left is north (+Y).
    d = _design(tmp_path, [("D", 75.0)] * 4)
    sec = section_at_pk(d, 1150.0)
    t, z = sec.tn_polyline[0]
    assert t < 0
    np.testing.assert_allclose(z, d.terrain.query_z(150.0, -t), atol=1e-9)


# Measured on main at da3b3d9 (before dévers), aarch64 (box): the same alignment's crown sections.
STRAIGHT_DEB, STRAIGHT_REM = 530.8897412698651, 0.0
STRAIGHT_CUT, STRAIGHT_FILL = 1.973000992383, 0.498307266634


def test_straight_only_alignment_keeps_its_sections_and_cubatures(tmp_path):
    d = _design(tmp_path, [("D", 60.0)] * 6)
    sections = all_sections(d)
    d.section_areas = {s.pk: (s.cut_area, s.fill_area) for s in sections}
    d.cubatures = compute_cubatures(d)
    assert all(devers_at_pk(d, s.pk) == (C, C) for s in sections)
    for s in sections:
        np.testing.assert_allclose((s.cut_area, s.fill_area), (STRAIGHT_CUT, STRAIGHT_FILL),
                                   rtol=1e-9)
    np.testing.assert_allclose(d.cubatures.total_deb, STRAIGHT_DEB, rtol=1e-9)
    assert d.cubatures.total_rem == STRAIGHT_REM
