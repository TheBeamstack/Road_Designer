# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Stopping sight distance on the ligne rouge (INVARIANTS § 19.2, § 19.3)."""
from __future__ import annotations

import math
import re
from copy import deepcopy
from types import SimpleNamespace

import numpy as np
from openpyxl import load_workbook

from road_designer.config import REFT_CAT_1
from road_designer.design_logic import VerticalAlignment
from road_designer.road_design import build_design
from road_designer.visibility import sight_distance_at_pk, sight_distance_warnings

WARNING = re.compile(r"Distance de visibilité insuffisante : PK (\d+\+\d{3}) à (\d+\+\d{3}), "
                     r"sens (croissant|décroissant), [\d.]+ m < 130 m \(REFT CAT_1\)")


def _design(pvis, end_pk):
    """A stub design: CAT_1, a 1 m grid, the ligne rouge through ``pvis`` with R = 1500 m."""
    v = VerticalAlignment(pvis, min_summit=750.0, min_sag=500.0, max_radius=1500.0)
    return SimpleNamespace(cfg=deepcopy(REFT_CAT_1), v_align=v,
                           dense_pks=np.arange(0.0, end_pk + 0.5, 1.0))


def _summit():
    # Grades +4 % / −4 %, R = 1500 m: the curve spans PK 440–560 (L = 120 m).
    return _design([(0.0, 100.0), (500.0, 120.0), (1000.0, 100.0)], 1000.0)


def test_straight_grade_sees_d_arret_both_ways():
    d = _design([(0.0, 100.0), (1000.0, 130.0)], 1000.0)
    assert sight_distance_at_pk(d, 500.0, 1) == 130.0
    assert sight_distance_at_pk(d, 500.0, -1) == 130.0


def test_summit_curve_matches_the_parabola_within_one_grid_step():
    d = _summit()
    cfg = d.cfg
    # Both ends on the parabola: S = (√h_oeil + √h_obstacle) · √(2R) ≈ 76 m < L.
    s_theory = (math.sqrt(cfg.h_oeil) + math.sqrt(cfg.h_obstacle)) * math.sqrt(2 * 1500.0)
    assert abs(sight_distance_at_pk(d, 462.0, 1) - s_theory) <= cfg.profile_sampling
    assert abs(sight_distance_at_pk(d, 538.0, -1) - s_theory) <= cfg.profile_sampling


def test_direction_minus_one_looks_down_pk():
    d = _summit()
    # From the PVC the curve is ahead (up-PK) and the rising tangent behind.
    assert sight_distance_at_pk(d, 440.0, 1) < 100.0
    assert sight_distance_at_pk(d, 440.0, -1) == 130.0
    assert sight_distance_at_pk(d, 560.0, -1) < 100.0
    assert sight_distance_at_pk(d, 560.0, 1) == 130.0


def test_one_warning_per_run_and_direction():
    d = _summit()
    warns = sight_distance_warnings(d)
    assert [WARNING.fullmatch(w).group(3) for w in warns] == ["croissant", "décroissant"]
    pks = d.dense_pks
    for w, direction in zip(warns, (1, -1)):
        short = [pk for pk in pks if 0 <= pk + direction * 130 <= 1000
                 and sight_distance_at_pk(d, pk, direction) < 130]
        lo, hi = WARNING.fullmatch(w).group(1, 2)
        assert (lo, hi) == (f"0+{int(short[0]):03d}", f"0+{int(short[-1]):03d}")
        assert np.all(np.diff(short) == 1.0)  # one run
        smallest = min(sight_distance_at_pk(d, pk, direction) for pk in short)
        assert f", {smallest:g} m < 130 m" in w


def test_no_warning_where_d_arret_leaves_the_alignment():
    # A summit (R ≈ 1187 m, PK 252.5–347.5) 100 m before the end of a 400 m alignment:
    # up-PK shortfalls run past PK 270, where PK + 130 leaves the alignment.
    d = _design([(0.0, 100.0), (300.0, 112.0), (400.0, 108.0)], 400.0)
    assert sight_distance_at_pk(d, 275.0, 1) < 130.0
    up = [WARNING.fullmatch(w).group(1, 2, 3) for w in sight_distance_warnings(d)]
    assert [u for u in up if u[2] == "croissant"][0][1] == "0+270"
    # Its mirror image 100 m after the start: down-PK shortfalls before PK 130.
    d = _design([(0.0, 108.0), (100.0, 112.0), (400.0, 100.0)], 400.0)
    assert sight_distance_at_pk(d, 125.0, -1) < 130.0
    down = [WARNING.fullmatch(w).group(1, 2, 3) for w in sight_distance_warnings(d)]
    assert [u for u in down if u[2] == "décroissant"][0][0] == "0+130"


def test_shortfalls_join_tangent_warnings_and_the_xlsx(axe_path, terrain_path, tmp_path):
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "Test"
    cfg.d_arret = 400.0  # the samples' summits hide 400 m
    out = build_design(cfg, axe_path, terrain_path, tmp_path, return_design=True)
    ssd = sight_distance_warnings(out["design"])
    assert ssd and all(w.startswith("Distance de visibilité insuffisante") for w in ssd)
    assert [w for w in out["design"].tangent_warnings if w.startswith("Distance de visib")] == ssd
    ws = load_workbook(out["xlsx"])["Avertissements REFT"]
    cells = [c.value for c in ws["A"] if c.value]
    assert all(w in cells for w in ssd)
