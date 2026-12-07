# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""File-mode clothoïde shortfalls warn (INVARIANTS § 18.2, § 18.4)."""
from __future__ import annotations

import math
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
from scipy.special import fresnel

from road_designer.axe_parser import AlignmentParser
from road_designer.config import REFT_CAT_1, get_preset
from road_designer.road_design import RoadDesign, clothoid_warnings
from tests.test_plan_radius import _design, _write_terrain

SAMPLE_K = Path(__file__).resolve().parent.parent / "samples" / "sample_axe_clothoide.txt"
LD, LC = 100.0, 60.0


def _write_dkc(path, r, lk):
    """D (east, LD) → K (κ 0 → 1/r, length lk, exact) → C (r, LC), left turn."""
    a = math.sqrt(lk * r)
    scale = a * math.sqrt(math.pi)
    s, c = fresnel(lk / scale)
    p2 = np.array([LD + scale * c, scale * s])
    th2 = lk * lk / (2 * a * a)
    centre = p2 + r * np.array([-math.sin(th2), math.cos(th2)])
    th3 = th2 + LC / r
    p3 = centre - r * np.array([-math.sin(th3), math.cos(th3)])
    path.write_text("\n".join([
        "0.000 0.000 0.000",
        f"D1 GIS = 100g {LD}",
        f"{LD:.6f} {LD:.6f} 0.000000",
        f"K1 A = {a:.6f} {lk}",
        f"{LD + lk:.6f} {p2[0]:.6f} {p2[1]:.6f}",
        f"C1 XC = {centre[0]:.6f}",
        f"YC = {centre[1]:.6f}",
        f"R = {r:.6f} {LC}",
        f"{LD + lk + LC:.6f} {p3[0]:.6f} {p3[1]:.6f}",
    ]) + "\n")
    return path


def _warn(tmp_path, r, lk, cfg=None):
    segs = AlignmentParser(_write_dkc(tmp_path / "axe.txt", r, lk)).parse()
    return clothoid_warnings(segs, cfg or deepcopy(REFT_CAT_1))


@pytest.mark.parametrize("r, lk, expected", [
    (250.0, 60.0, "Clothoïde trop courte : PK 0+100, L=60 m, R=250 m (Lmin 68 m)"),
    (250.0, 70.0, None),          # clothoid_l_min governs: 68 > 250 / 9
    (900.0, 90.0, "Clothoïde trop courte : PK 0+100, L=90 m, R=900 m (Lmin 100 m)"),
    (900.0, 100.0, None),         # R / 9 governs: 100 > 68
])
def test_one_warning_per_clothoid_shorter_than_its_l(tmp_path, r, lk, expected):
    assert _warn(tmp_path, r, lk) == ([expected] if expected else [])


def test_shortfall_follows_the_category(tmp_path):
    # CAT_3: clothoid_l_min = 41 and 250 / 9 = 27.8, so 60 m is enough.
    assert _warn(tmp_path, 250.0, 60.0, get_preset("CAT_3")) == []


@pytest.mark.parametrize("r, n", [(1200.0, 2), (-1200.0, 2), (1300.0, 0), (-5000.0, 0)])
def test_d_c_and_c_d_junctions_without_k_below_r_non_deverse_warn(tmp_path, r, n):
    d = _design(tmp_path, [("D", 300.0), ("C", r, 150.0), ("D", 300.0)])
    got = [w for w in d.tangent_warnings if w.startswith("Raccordement sans clothoïde")]
    if n:
        assert got == [
            f"Raccordement sans clothoïde : PK 1+300, R={abs(r):g} m (Lmin 133.3 m)",
            f"Raccordement sans clothoïde : PK 1+450, R={abs(r):g} m (Lmin 133.3 m)",
        ]
    else:
        assert got == []


def test_k_sample_warns_its_two_short_clothoids_and_no_junction(tmp_path):
    terrain = _write_terrain(tmp_path / "tn.csv", SAMPLE_K)
    d = RoadDesign(terrain, SAMPLE_K, deepcopy(REFT_CAT_1))
    got = [w for w in d.tangent_warnings
           if w.startswith(("Clothoïde trop courte", "Raccordement sans clothoïde"))]
    assert got == [
        "Clothoïde trop courte : PK 0+580, L=60 m, R=400 m (Lmin 68 m)",
        "Clothoïde trop courte : PK 0+740, L=60 m, R=400 m (Lmin 68 m)",
    ]
